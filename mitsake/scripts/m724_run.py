"""One-shot equal-call M724 all-legal screening evaluation."""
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
FREEZE = EXP / "M-724_implementation_freeze.json"
RESERVATION = EXP / "M-724_seed_reservation.json"
COHORT = EXP / "M-724_target_cohort.json"
OUT = EXP / "M-724_target_results.json"
ROWS = EXP / "M-724_target_rows.jsonl"
ROOT_CAP, SPLIT_CAP = 180.0, 14_400.0
sys.path.insert(0, str(ROOT / "mitsake")); sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))

from m310_candidate_audit import _board, _placements_key, _public_unseen, _rack
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m724_successive_halving import TOTAL_CALLS, VALIDATION_WORLDS, run_paired_race
from scrabble_engine.m724_candidate_support import validate_top12_support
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
        raise RuntimeError(f"M724 {path.name} status/checksum failure")
    return doc


def stream_id(root: dict, phase: str, index: int) -> int:
    key = f"M724:{phase}:{root['source_seed']}:{root['turn_index']}:{index}".encode("ascii")
    return int.from_bytes(hashlib.sha256(key).digest()[:8], "little")


def build_public_root(root: dict, lexicon):
    forbidden = {"opponent_rack", "hidden_rack", "bag_order", "ordered_bag", "private_state"}
    if forbidden.intersection(root):
        raise ValueError("M724 cohort includes hidden/private state")
    board_rows = ["".join("." if cell is None else cell for cell in row) for row in root["board"]]
    board, rack = _board(board_rows), _rack("".join(root["rack"]))
    unseen = {str(token): int(count) for token, count in root["unseen"].items() if int(count)}
    if dict(_public_unseen(board_rows, rack)) != unseen:
        raise ValueError("M724 public unseen multiset does not match board and rack")
    if sum(unseen.values()) != int(root["bag_count"]) + int(root["opponent_rack_size"]):
        raise ValueError("M724 unseen tile inventory does not match bag plus opponent rack")
    view = PublicView(
        board=board, rack=rack, unseen=unseen,
        opponent_rack_size=int(root["opponent_rack_size"]), bag_count=int(root["bag_count"]),
        scores=tuple(map(int, root["scores"])), player=int(root["player"]), lexicon=lexicon,
        endgame_mode="wespa_double", consecutive_zeros=int(root["consecutive_zeros"]))
    legal = generate_plays(board, rack, lexicon)
    if len(legal) != int(root["legal_count"]) or not 12 <= len(legal) <= 300:
        raise ValueError("M724 root legal-count eligibility mismatch")
    native_prefix = native_rank_search_candidates(
        view, candidates=12, candidate_pool="equity_score_union")
    native_legal = native_list_plays(board, rack, lexicon)
    prefix_keys = [_placements_key(move) for move in native_prefix]
    legal_keys = [_placements_key(move) for move in legal]
    native_legal_keys = [_placements_key(move) for move in native_legal]
    parity = validate_top12_support(legal_keys, native_legal_keys, prefix_keys)
    return view, legal, native_prefix, parity


def evaluate_root(root: dict, lexicon) -> dict:
    started = time.perf_counter(); deadline = started + ROOT_CAP
    view, _all_legal_actions, actions, parity = build_public_root(root, lexicon)
    encode = lambda items: [[list(p) for p in _placements_key(move)] for move in items]
    row = {
        "source_seed": int(root["source_seed"]), "turn_index": int(root["turn_index"]),
        "search_seat": int(root["search_seat"]), "opponent_profile": str(root["opponent_profile"]),
        "legal_count": int(root["legal_count"]), "candidate_keys": encode(actions),
        "parity_checks": parity, "treatment_choice": None, "control_choice": None,
        "stage_survivors": None, "treatment_world_counts": None,
        "treatment_discovery_means": None, "control_discovery_means": None,
        "treatment_validation_values": None, "control_validation_values": None,
        "paired_validation_differences": None,
        "treatment_minus_control_validation_mean": None,
        "treatment_calls": 192, "control_calls": 192, "validation_calls": 256,
        "calls": TOTAL_CALLS, "elapsed_seconds": None,
    }
    json.dumps(row, allow_nan=False)
    row["parity_checks"] = parity
    before = view.board.fingerprint()
    tile_pool = [tile for tile, count in sorted(view.unseen.items()) for _ in range(count)]
    treatment_stages, control_worlds, validation_worlds = [], [], []
    for stage, count in enumerate((4, 8, 16, 24)):
        stage_worlds = []
        for index in range(count):
            wid = stream_id(root, f"treatment-{stage}-rack", index)
            eid = stream_id(root, f"treatment-{stage}-evaluator", index)
            hand = random.Random(wid).sample(tile_pool, view.opponent_rack_size)
            stage_worlds.append((hand, eid, wid))
        treatment_stages.append(stage_worlds)
    for index in range(16):
        wid = stream_id(root, "control-rack", index)
        eid = stream_id(root, "control-evaluator", index)
        hand = random.Random(wid).sample(tile_pool, view.opponent_rack_size)
        control_worlds.append((hand, eid, wid))
    for index in range(VALIDATION_WORLDS):
        wid = stream_id(root, "validation-rack", index)
        eid = stream_id(root, "validation-evaluator", index)
        hand = random.Random(wid).sample(tile_pool, view.opponent_rack_size)
        validation_worlds.append((hand, eid, wid))
    discovery_worlds = [world for stage in treatment_stages for world in stage] + control_worlds
    all_world_ids = [world[2] for world in (*discovery_worlds, *validation_worlds)]
    all_eval_ids = [world[1] for world in (*discovery_worlds, *validation_worlds)]
    if len(set(all_world_ids)) != len(all_world_ids) or len(set(all_eval_ids)) != len(all_eval_ids):
        raise RuntimeError("M724 world or evaluator stream collision")
    calls = 0

    def evaluate(action, world):
        nonlocal calls
        if time.perf_counter() > deadline:
            raise TimeoutError("M724 root exceeded 180-second cap")
        hand, evaluator_seed, _world_id = world
        value = float(native_diagnostic_depth2_trial_value(
            view, action, hand, seed=evaluator_seed,
            consecutive_zeros=view.consecutive_zeros,
            transition="legal_state", reply_model="max_score"))
        calls += 1
        if not math.isfinite(value):
            raise ValueError("M724 native evaluator returned a nonfinite value")
        return value

    result = run_paired_race(actions, treatment_stages, control_worlds, validation_worlds, evaluate)
    elapsed = time.perf_counter() - started
    if elapsed > ROOT_CAP or calls != TOTAL_CALLS or result["calls"] != TOTAL_CALLS:
        raise TimeoutError("M724 complete 640-call root failed its cap or exact call count")
    if view.board.fingerprint() != before:
        raise RuntimeError("M724 native evaluation mutated root board")
    row.update({
        "treatment_world_counts": result["treatment_world_counts"],
        "treatment_discovery_means": result["treatment_discovery_means"],
        "control_discovery_means": result["control_discovery_means"],
        "treatment_choice": result["treatment_choice"], "control_choice": result["control_choice"],
        "stage_survivors": result["stage_survivors"],
        "treatment_validation_values": result["treatment_validation_values"],
        "control_validation_values": result["control_validation_values"],
        "paired_validation_differences": result["paired_validation_differences"],
        "treatment_minus_control_validation_mean": result["treatment_minus_control_validation_mean"],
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
        raise FileExistsError("refusing to overwrite M724 target outputs")
    freeze = checked(FREEZE, "FROZEN_PRE_COLLECTION", "freeze_sha256")
    reservation = checked(RESERVATION, "RESERVED_PRE_COLLECTION", "reservation_sha256")
    cohort = checked(COHORT, "COHORT_FROZEN", "cohort_sha256")
    if (cohort.get("root_count") != 20 or len(cohort.get("roots", [])) != 20
            or cohort.get("implementation_freeze_sha256") != file_sha(FREEZE)
            or cohort.get("seed_reservation_sha256") != file_sha(RESERVATION)
            or cohort.get("search_agent_config") != freeze.get("search_agent_config")
            or reservation.get("seed_frame") != cohort.get("seed_frame")):
        raise RuntimeError("M724 freeze/reservation/cohort linkage failed")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    roots, started = [], time.perf_counter()
    with ROWS.open("x", encoding="utf-8", newline="\n") as stream:
        for index, root in enumerate(cohort["roots"], 1):
            if time.perf_counter() - started > SPLIT_CAP:
                raise TimeoutError("M724 target split exceeded 14,400-second cap")
            row = evaluate_root(root, lexicon)
            stream.write(json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n")
            stream.flush(); roots.append(row)
            print(f"M724 target root {index}/20 elapsed={time.perf_counter()-started:.1f}s", flush=True)
    payload = {
        "experiment": "M724", "status": "COMPLETE", "implementation_freeze_sha256": file_sha(FREEZE),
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
