"""One-shot equal-call M722 all-legal screening evaluation."""
from __future__ import annotations

import hashlib
import json
import math
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-722_implementation_freeze.json"
RESERVATION = EXP / "M-722_seed_reservation.json"
COHORT = EXP / "M-722_target_cohort.json"
OUT = EXP / "M-722_target_results.json"
ROWS = EXP / "M-722_target_rows.jsonl"
ROOT_CAP, SPLIT_CAP = 180.0, 14_400.0
sys.path.insert(0, str(ROOT / "mitsake")); sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))

from m310_candidate_audit import _board, _placements_key, _public_unseen, _rack
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m722_equal_call_screen import (
    DISCOVERY_CALLS, TOTAL_CALLS, VALIDATION_WORLDS, discovery_world_counts,
    make_result_shell, screen_actions,
)
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import (
    native_diagnostic_depth2_trial_value, native_list_plays, native_rank_search_candidates,
)


def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def checked(path: Path, status: str, field: str) -> dict:
    doc = json.loads(path.read_text(encoding="utf-8")); body = dict(doc)
    claimed = body.pop(field, None)
    if doc.get("status") != status or claimed != canonical_sha(body):
        raise RuntimeError(f"M722 {path.name} status/checksum failure")
    return doc


def stream_id(root: dict, phase: str, index: int) -> int:
    key = f"M722:{phase}:{root['source_seed']}:{root['turn_index']}:{index}".encode("ascii")
    return int.from_bytes(hashlib.sha256(key).digest()[:8], "little")


def build_public_root(root: dict, lexicon):
    forbidden = {"opponent_rack", "hidden_rack", "bag_order", "ordered_bag", "private_state"}
    if forbidden.intersection(root):
        raise ValueError("M722 cohort includes hidden/private state")
    board_rows = ["".join("." if cell is None else cell for cell in row) for row in root["board"]]
    board, rack = _board(board_rows), _rack("".join(root["rack"]))
    unseen = {str(token): int(count) for token, count in root["unseen"].items() if int(count)}
    if dict(_public_unseen(board_rows, rack)) != unseen:
        raise ValueError("M722 public unseen multiset does not match board and rack")
    if sum(unseen.values()) != int(root["bag_count"]) + int(root["opponent_rack_size"]):
        raise ValueError("M722 unseen tile inventory does not match bag plus opponent rack")
    view = PublicView(
        board=board, rack=rack, unseen=unseen,
        opponent_rack_size=int(root["opponent_rack_size"]), bag_count=int(root["bag_count"]),
        scores=tuple(map(int, root["scores"])), player=int(root["player"]), lexicon=lexicon,
        endgame_mode="wespa_double", consecutive_zeros=int(root["consecutive_zeros"]))
    legal = generate_plays(board, rack, lexicon)
    if len(legal) != int(root["legal_count"]) or not 12 <= len(legal) <= 300:
        raise ValueError("M722 root legal-count eligibility mismatch")
    python_order = __import__("scrabble_engine.agents", fromlist=["_rank_search_candidates"])._rank_search_candidates(
        legal, view, candidates=len(legal), candidate_pool="equity_score_union")
    native_order = native_rank_search_candidates(
        view, candidates=len(legal), candidate_pool="equity_score_union")
    native_prefix = native_rank_search_candidates(
        view, candidates=12, candidate_pool="equity_score_union")
    native_legal = native_list_plays(board, rack, lexicon)
    py_keys = [_placements_key(move) for move in python_order]
    ordered_keys = [_placements_key(move) for move in native_order]
    prefix_keys = [_placements_key(move) for move in native_prefix]
    legal_keys = [_placements_key(move) for move in legal]
    native_legal_keys = [_placements_key(move) for move in native_legal]
    if (len(set(legal_keys)) != len(legal_keys) or len(ordered_keys) != len(legal)
            or ordered_keys != py_keys or ordered_keys[:12] != prefix_keys
            or len(native_legal_keys) != len(legal_keys) or set(native_legal_keys) != set(legal_keys)):
        raise ValueError("M722 Python/native legal list, order, or top-12 parity failed")
    if any(key not in set(legal_keys) for key in ordered_keys):
        raise ValueError("M722 ordered candidate list contains an illegal move")
    return view, native_order, native_order[:12]


def evaluate_root(root: dict, lexicon) -> dict:
    started = time.perf_counter(); deadline = started + ROOT_CAP
    view, broad_actions, shortlist_actions = build_public_root(root, lexicon)
    broad_counts = discovery_world_counts(len(broad_actions))
    control_counts = [DISCOVERY_CALLS // 12] * 12
    encode = lambda actions: [[list(p) for p in _placements_key(move)] for move in actions]
    row = make_result_shell(root, encode(broad_actions), broad_counts,
                             encode(shortlist_actions), control_counts)
    before = view.board.fingerprint()
    tile_pool = [tile for tile, count in sorted(view.unseen.items()) for _ in range(count)]
    discovery_worlds, validation_worlds = [], []
    for index in range(400):
        wid = stream_id(root, "discovery-rack", index)
        eid = stream_id(root, "discovery-evaluator", index)
        hand = random.Random(wid).sample(tile_pool, view.opponent_rack_size)
        discovery_worlds.append((hand, eid, wid))
    for index in range(VALIDATION_WORLDS):
        wid = stream_id(root, "validation-rack", index)
        eid = stream_id(root, "validation-evaluator", index)
        hand = random.Random(wid).sample(tile_pool, view.opponent_rack_size)
        validation_worlds.append((hand, eid, wid))
    all_world_ids = [world[2] for world in (*discovery_worlds, *validation_worlds)]
    all_eval_ids = [world[1] for world in (*discovery_worlds, *validation_worlds)]
    if len(set(all_world_ids)) != len(all_world_ids) or len(set(all_eval_ids)) != len(all_eval_ids):
        raise RuntimeError("M722 world or evaluator stream collision")
    calls = 0

    def evaluate(action, world):
        nonlocal calls
        if time.perf_counter() > deadline:
            raise TimeoutError("M722 root exceeded 180-second cap")
        hand, evaluator_seed, _world_id = world
        value = float(native_diagnostic_depth2_trial_value(
            view, action, hand, seed=evaluator_seed,
            consecutive_zeros=view.consecutive_zeros,
            transition="legal_state", reply_model="max_score"))
        calls += 1
        if not math.isfinite(value):
            raise ValueError("M722 native evaluator returned a nonfinite value")
        return value

    result = screen_actions(broad_actions, shortlist_actions, discovery_worlds,
                            validation_worlds, evaluate)
    elapsed = time.perf_counter() - started
    if elapsed > ROOT_CAP or calls != TOTAL_CALLS or result["calls"] != TOTAL_CALLS:
        raise TimeoutError("M722 complete 9,856-call root failed its cap or exact call count")
    if view.board.fingerprint() != before:
        raise RuntimeError("M722 native evaluation mutated root board")
    row.update({
        "broad_discovery_values": result["broad_discovery_values"],
        "shortlist_discovery_values": result["shortlist_discovery_values"],
        "broad_choice": result["broad_choice"], "shortlist_choice": result["shortlist_choice"],
        "broad_validation_values": result["broad_validation_values"],
        "shortlist_validation_values": result["shortlist_validation_values"],
        "paired_validation_differences": result["paired_validation_differences"],
        "broad_validation_mean": result["broad_validation_mean"],
        "shortlist_validation_mean": result["shortlist_validation_mean"],
        "broad_minus_shortlist_validation_mean": result["broad_minus_shortlist_validation_mean"],
        "discovery_world_ids": [world[2] for world in discovery_worlds],
        "validation_world_ids": [world[2] for world in validation_worlds],
        "discovery_evaluator_ids": [world[1] for world in discovery_worlds],
        "validation_evaluator_ids": [world[1] for world in validation_worlds],
        "calls": calls, "elapsed_seconds": elapsed,
    })
    json.dumps(row, allow_nan=False)
    return row


def main() -> None:
    if OUT.exists() or ROWS.exists():
        raise FileExistsError("refusing to overwrite M722 target outputs")
    freeze = checked(FREEZE, "FROZEN_PRE_COLLECTION", "freeze_sha256")
    reservation = checked(RESERVATION, "RESERVED_PRE_COLLECTION", "reservation_sha256")
    cohort = checked(COHORT, "COHORT_FROZEN", "cohort_sha256")
    if (cohort.get("root_count") != 20 or len(cohort.get("roots", [])) != 20
            or cohort.get("implementation_freeze_sha256") != file_sha(FREEZE)
            or cohort.get("seed_reservation_sha256") != file_sha(RESERVATION)
            or cohort.get("search_agent_config") != freeze.get("search_agent_config")
            or reservation.get("seed_frame") != cohort.get("seed_frame")):
        raise RuntimeError("M722 freeze/reservation/cohort linkage failed")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    roots, started = [], time.perf_counter()
    with ROWS.open("x", encoding="utf-8", newline="\n") as stream:
        for index, root in enumerate(cohort["roots"], 1):
            if time.perf_counter() - started > SPLIT_CAP:
                raise TimeoutError("M722 target split exceeded 14,400-second cap")
            row = evaluate_root(root, lexicon)
            stream.write(json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n")
            stream.flush(); roots.append(row)
            print(f"M722 target root {index}/20 elapsed={time.perf_counter()-started:.1f}s", flush=True)
    payload = {
        "experiment": "M722", "status": "COMPLETE", "implementation_freeze_sha256": file_sha(FREEZE),
        "seed_reservation_sha256": file_sha(RESERVATION), "cohort_sha256": cohort["cohort_sha256"],
        "root_count": len(roots), "calls_per_root": TOTAL_CALLS,
        "elapsed_seconds": time.perf_counter() - started, "roots": roots,
    }
    payload["results_sha256"] = canonical_sha(payload)
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": payload["status"], "roots": len(roots),
                      "elapsed_seconds": payload["elapsed_seconds"],
                      "results_sha256": payload["results_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
