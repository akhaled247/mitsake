"""One-shot equal-call B3 and uniform comparison on frozen M717 roots."""
from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake")); sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-717_implementation_freeze.json"
COHORT = EXP / "M-717_target_cohort.json"
OUT = EXP / "M-717_target_results.json"
ROWS = EXP / "M-717_target_rows.jsonl"
ARMS, BUDGET, REFERENCE_WORLDS = 64, 32, 32
ROOT_CAP, SPLIT_CAP = 180.0, 14_400.0

from m310_candidate_audit import _board, _placements_key, _public_unseen, _rack, _rank_search_candidates
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m717_box_thirding import select_box_thirding
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value, native_rank_search_candidates


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def verify_freeze() -> dict:
    doc = json.loads(FREEZE.read_text(encoding="utf-8")); body = dict(doc)
    claimed = body.pop("freeze_sha256", None)
    if doc.get("status") != "FROZEN_PRE_COLLECTION" or claimed != canonical_sha(body):
        raise RuntimeError("M717 source freeze invalid")
    for item in doc["frozen_files"]:
        path = Path(item["path"]) if Path(item["path"]).is_absolute() else ROOT / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or sha(path) != item["sha256"]:
            raise RuntimeError(f"M717 frozen input changed: {item['path']}")
    return doc


def seed64(label: str, row: dict, *parts: int) -> int:
    raw = ":".join(("M717", label, str(row["source_seed"]), str(row["turn_index"]),
                    *(str(int(x)) for x in parts))).encode("ascii")
    return int.from_bytes(hashlib.sha256(raw).digest()[:8], "little")


def draw_world(tokens: list[str], rack_size: int, seed: int) -> list[str]:
    return random.Random(seed).sample(tokens, rack_size)


def build_root(row: dict, lexicon):
    required = ("source_seed", "turn_index", "generator_profile", "player", "scores",
                "consecutive_zeros", "board", "rack", "unseen", "opponent_rack_size", "bag_count")
    if any(key not in row for key in required):
        raise ValueError("M717 root schema incomplete")
    board_rows = ["".join("." if cell is None else cell for cell in line) for line in row["board"]]
    board, rack = _board(board_rows), _rack("".join(row["rack"]))
    unseen = {str(k): int(v) for k, v in row["unseen"].items() if int(v)}
    if dict(_public_unseen(board_rows, rack)) != unseen:
        raise ValueError("M717 unseen multiset differs from public root")
    if sum(unseen.values()) != int(row["opponent_rack_size"]) + int(row["bag_count"]):
        raise ValueError("M717 public tile conservation failed")
    view = PublicView(board=board, rack=rack, unseen=unseen,
                      opponent_rack_size=int(row["opponent_rack_size"]), bag_count=int(row["bag_count"]),
                      scores=tuple(map(int, row["scores"])), player=int(row["player"]),
                      lexicon=lexicon, endgame_mode="wespa_double",
                      consecutive_zeros=int(row["consecutive_zeros"]))
    legal = generate_plays(board, rack, lexicon)
    if len(legal) < ARMS:
        raise ValueError("M717 frozen root no longer meets legal-action floor")
    py = _rank_search_candidates(legal, view, candidates=ARMS,
                                 candidate_pool="equity_score_union")[:ARMS]
    native = native_rank_search_candidates(view, candidates=ARMS,
                                           candidate_pool="equity_score_union")[:ARMS]
    keys = [_placements_key(move) for move in native]
    if len(keys) != ARMS or len(set(keys)) != ARMS or keys != [_placements_key(move) for move in py]:
        raise ValueError("M717 Python/Rust top-64 order parity/uniqueness failed")
    legal_keys = {_placements_key(move) for move in legal}
    if any(key not in legal_keys for key in keys):
        raise ValueError("M717 support contains illegal action")
    tokens = [tile for tile, count in sorted(unseen.items()) for _ in range(count)]
    return view, native, keys, tokens


def action_value(view, move, tokens: list[str], seed: int, deadline: float | None = None) -> float:
    if deadline is not None and time.perf_counter() > deadline:
        raise TimeoutError("M717 root exceeded 180-second cap")
    hand = draw_world(tokens, view.opponent_rack_size, seed)
    value = float(native_diagnostic_depth2_trial_value(view, move, hand, seed=seed ^ 0xA0761D6478BD642F))
    if deadline is not None and time.perf_counter() > deadline:
        raise TimeoutError("M717 root exceeded 180-second cap")
    if not math.isfinite(value):
        raise ValueError("M717 native reference returned nonfinite value")
    return value


def evaluate_root(row: dict, lexicon) -> dict:
    started = time.perf_counter(); deadline = started + ROOT_CAP
    view, actions, action_keys, tokens = build_root(row, lexicon)
    before = view.board.fingerprint()

    def sample_b3(arm: int, pull: int) -> float:
        if time.perf_counter() > deadline:
            raise TimeoutError("M717 root exceeded 180-second cap")
        return action_value(view, actions[arm], tokens, seed64("b3", row, arm, pull), deadline)

    b3 = select_box_thirding(ARMS, BUDGET, sample_b3,
                             seed=seed64("b3_order", row))
    if b3.evaluations != BUDGET:
        raise ValueError("M717 B3 did not consume exact discovery budget")

    control_values = [action_value(view, actions[i], tokens, seed64("uniform_independent", row, i), deadline)
                      for i in range(BUDGET)]
    control_choice = max(range(BUDGET), key=lambda i: (control_values[i], -i))
    shared_world = draw_world(tokens, view.opponent_rack_size, seed64("uniform_paired_world", row))
    paired_eval_seed = seed64("uniform_paired_eval", row) & ((1 << 64) - 1)
    paired_values = []
    for i in range(BUDGET):
        if time.perf_counter() > deadline:
            raise TimeoutError("M717 root exceeded 180-second cap")
        paired_values.append(float(native_diagnostic_depth2_trial_value(
            view, actions[i], shared_world, seed=paired_eval_seed)))
    paired_choice = max(range(BUDGET), key=lambda i: (paired_values[i], -i))
    if len(control_values) + len(paired_values) != 2 * BUDGET:
        raise ValueError("M717 baseline call budget mismatch")

    reference_means, world_digests, world_ids, evaluator_ids = [], [], [], []
    ref_values = [[] for _ in actions]
    for wi in range(REFERENCE_WORLDS):
        if time.perf_counter() > deadline:
            raise TimeoutError("M717 root exceeded 180-second cap")
        ws = seed64("reference_world", row, wi)
        hand = draw_world(tokens, view.opponent_rack_size, ws)
        ev = seed64("reference_eval", row, wi) & ((1 << 64) - 1)
        world_ids.append(ws); evaluator_ids.append(ev)
        world_digests.append(hashlib.sha256("".join(hand).encode("ascii")).hexdigest())
        for arm, move in enumerate(actions):
            val = float(native_diagnostic_depth2_trial_value(view, move, hand, seed=ev))
            if not math.isfinite(val):
                raise ValueError("M717 reference returned nonfinite value")
            ref_values[arm].append(val)
    reference_means = [statistics.fmean(values) for values in ref_values]
    oracle = max(range(ARMS), key=lambda i: (reference_means[i], -i))
    choices = {"b3": b3.choice, "equity_top32_independent_uniform": control_choice,
               "top32_paired_uniform": paired_choice, "static_equity_top1": 0}
    regrets = {name: reference_means[oracle] - reference_means[choice]
               for name, choice in choices.items()}
    if view.board.fingerprint() != before:
        raise ValueError("M717 native evaluation mutated root board")
    if time.perf_counter() > deadline:
        raise TimeoutError("M717 root exceeded 180-second cap")
    return {
        "source_seed": int(row["source_seed"]), "turn_index": int(row["turn_index"]),
        "player": int(row["player"]), "generator_profile": str(row["generator_profile"]),
        "legal_count": int(row["legal_count"]), "candidate_keys": [[list(p) for p in key] for key in action_keys],
        "b3_choice": b3.choice, "b3_counts": list(b3.levels),
        "b3_introductions": list(b3.introductions), "b3_boxes": [list(x) for x in b3.boxes],
        "b3_discarded": list(b3.discarded), "b3_evaluations": b3.evaluations,
        "b3_discovery_means": [statistics.fmean(x) if x else None for x in b3.values],
        "independent_uniform_choice": control_choice, "independent_uniform_means": control_values,
        "paired_uniform_choice": paired_choice, "paired_uniform_means": paired_values,
        "reference_candidate_means": reference_means, "oracle_choice": oracle,
        "choices": choices, "regrets": regrets, "reference_world_ids": world_ids,
        "reference_evaluator_ids": evaluator_ids, "reference_world_digests": world_digests,
        "reference_calls": ARMS * REFERENCE_WORLDS, "elapsed_seconds": time.perf_counter() - started,
    }


def main() -> None:
    if OUT.exists() or ROWS.exists():
        raise FileExistsError("refusing to overwrite M717 scoring artifacts")
    freeze = verify_freeze()
    cohort = json.loads(COHORT.read_text(encoding="utf-8")); cb = dict(cohort)
    cohort_hash = cb.pop("cohort_sha256", None)
    if (cohort.get("status") != "COHORT_FROZEN" or cohort.get("root_count") != 20
            or cohort_hash != canonical_sha(cb)
            or cohort.get("implementation_freeze_sha256") != sha(FREEZE)):
        raise RuntimeError("M717 target cohort integrity/freeze linkage failed")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    started, rows = time.perf_counter(), []
    with ROWS.open("x", encoding="utf-8", newline="\n") as stream:
        for index, root in enumerate(cohort["roots"], 1):
            if time.perf_counter() - started > SPLIT_CAP:
                raise TimeoutError("M717 target split exceeded 14,400-second cap")
            scored = evaluate_root(root, lexicon)
            stream.write(json.dumps(scored, sort_keys=True, separators=(",", ":")) + "\n")
            stream.flush(); rows.append(scored)
            print(f"M717 target: root {index}/20; elapsed={time.perf_counter()-started:.1f}s", flush=True)
    payload = {"experiment": "M717", "stage": "target", "status": "COMPLETE",
               "implementation_freeze_sha256": sha(FREEZE), "cohort_sha256": cohort_hash,
               "roots_complete": len(rows), "elapsed_seconds": time.perf_counter() - started,
               "root_rows_sha256": sha(ROWS), "roots": rows}
    payload["results_sha256"] = canonical_sha(payload)
    tmp = OUT.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8"); tmp.replace(OUT)
    print(json.dumps({"status": payload["status"], "roots": len(rows),
                      "elapsed_seconds": payload["elapsed_seconds"],
                      "results_sha256": payload["results_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
