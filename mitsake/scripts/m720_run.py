"""One-shot M720 union-support common-world reference evaluation."""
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
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-720_implementation_freeze.json"
COHORT = EXP / "M-720_target_cohort.json"
OUT = EXP / "M-720_target_results.json"
ROWS = EXP / "M-720_target_rows.jsonl"
WORLDS = 128
ROOT_CAP = 180.0
SPLIT_CAP = 14400.0
sys.path.insert(0, str(ROOT / "mitsake")); sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))

from m310_candidate_audit import _board, _placements_key, _public_unseen, _rack
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m714_value_distillation import action_features
from scrabble_engine.m720_behavior_cell_support import (
    behavior_cell,
    equity_top_support,
    select_behavior_cell_support,
)
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import (
    native_diagnostic_depth2_trial_value,
    native_rank_search_candidates,
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def verify_frozen_file(path: Path, *, expected_status: str) -> dict:
    doc = json.loads(path.read_text(encoding="utf-8")); body = dict(doc)
    hash_field = "freeze_sha256" if "freeze_sha256" in body else "cohort_sha256"
    claimed = body.pop(hash_field, None)
    if doc.get("status") != expected_status or claimed != canonical_sha(body):
        raise RuntimeError(f"M720 invalid {path.name} status/checksum")
    return doc


def world_seed(label: str, root: dict) -> int:
    raw = f"M720:{label}:{root['source_seed']}:{root['turn_index']}".encode("ascii")
    return int.from_bytes(hashlib.sha256(raw).digest()[:8], "little")


def build_root(row: dict, lexicon):
    board_rows = ["".join("." if cell is None else cell for cell in line) for line in row["board"]]
    board, rack = _board(board_rows), _rack("".join(row["rack"]))
    unseen = {str(k): int(v) for k, v in row["unseen"].items() if int(v)}
    if dict(_public_unseen(board_rows, rack)) != unseen:
        raise ValueError("M720 public unseen multiset differs from board/rack")
    if sum(unseen.values()) != int(row["opponent_rack_size"]) + int(row["bag_count"]):
        raise ValueError("M720 public tile conservation failed")
    view = PublicView(board=board, rack=rack, unseen=unseen,
                      opponent_rack_size=int(row["opponent_rack_size"]),
                      bag_count=int(row["bag_count"]), scores=tuple(map(int, row["scores"])),
                      player=int(row["player"]), lexicon=lexicon, endgame_mode="wespa_double",
                      consecutive_zeros=int(row["consecutive_zeros"]))
    all_plays = generate_plays(board, rack, lexicon)
    if not 12 <= len(all_plays) <= 40 or len(all_plays) != int(row["legal_count"]):
        raise ValueError("M720 frozen legal-action eligibility mismatch")
    python_order = __import__("scrabble_engine.agents", fromlist=["_rank_search_candidates"])._rank_search_candidates(
        all_plays, view, candidates=len(all_plays), candidate_pool="equity_score_union")
    native_order = native_rank_search_candidates(view, candidates=len(all_plays),
                                                   candidate_pool="equity_score_union")
    keys = [_placements_key(move) for move in native_order]
    if keys != [_placements_key(move) for move in python_order] or len(set(keys)) != len(all_plays):
        raise ValueError("M720 full legal-order parity/uniqueness failed")
    features = [action_features(view, move, len(all_plays)) for move in native_order]
    treatment = select_behavior_cell_support(native_order, features)
    control = equity_top_support(native_order)
    union, seen = [], set()
    for move in (*treatment, *control):
        key = _placements_key(move)
        if key not in seen:
            seen.add(key); union.append(move)
    before = board.fingerprint()
    feature_by_key = {_placements_key(move): feature
                      for move, feature in zip(native_order, features, strict=True)}
    return view, treatment, control, union, before, feature_by_key


def evaluate_root(row: dict, lexicon) -> dict:
    started = time.perf_counter(); deadline = started + ROOT_CAP
    out = {"source_seed": int(row["source_seed"]), "turn_index": int(row["turn_index"]),
           "player": int(row["player"]), "generator_profile": str(row["generator_profile"])}
    view, treatment, control, union, before, feature_by_key = build_root(row, lexicon)
    token_pool = [token for token, count in sorted(view.unseen.items()) for _ in range(count)]
    world_base, eval_base = world_seed("world", row), world_seed("evaluator", row)
    world_ids, evaluator_ids, digests = [], [], []
    values = [[] for _ in union]
    calls = 0
    for wi in range(WORLDS):
        if time.perf_counter() > deadline:
            raise TimeoutError("M720 target root exceeded 180-second cap")
        hand = random.Random(world_base + wi * 0x9E3779B1).sample(
            token_pool, view.opponent_rack_size)
        ev_seed = eval_base + wi
        world_ids.append(world_base + wi * 0x9E3779B1)
        evaluator_ids.append(ev_seed)
        digests.append(hashlib.sha256("".join(hand).encode("ascii")).hexdigest())
        for index, move in enumerate(union):
            value = float(native_diagnostic_depth2_trial_value(
                view, move, hand, seed=ev_seed,
                consecutive_zeros=view.consecutive_zeros,
                transition="legal_state", reply_model="max_score"))
            if not math.isfinite(value):
                raise ValueError("M720 nonfinite reference value")
            values[index].append(value)
            calls += 1
    if calls != WORLDS * len(union) or any(len(v) != WORLDS for v in values):
        raise AssertionError("M720 union support call counts are incomplete")
    if view.board.fingerprint() != before:
        raise RuntimeError("M720 root board mutated during native evaluation")
    means = [statistics.fmean(action_values) for action_values in values]
    index_by_key = {_placements_key(move): i for i, move in enumerate(union)}
    treatment_indices = [index_by_key[_placements_key(move)] for move in treatment]
    control_indices = [index_by_key[_placements_key(move)] for move in control]
    represented_cells = {behavior_cell(feature_by_key[_placements_key(move)])
                         for move in treatment[:4]}
    cell_elite_count = 0
    for move in treatment[4:]:
        cell = behavior_cell(feature_by_key[_placements_key(move)])
        if cell not in represented_cells:
            represented_cells.add(cell)
            cell_elite_count += 1
    oracle = max(range(len(union)), key=lambda i: (means[i], -i))
    treatment_choice = max(treatment_indices, key=lambda i: (means[i], -treatment_indices.index(i)))
    control_choice = max(control_indices, key=lambda i: (means[i], -control_indices.index(i)))
    treatment_regret = means[oracle] - means[treatment_choice]
    control_regret = means[oracle] - means[control_choice]
    out.update({
        "treatment_keys": [[list(p) for p in _placements_key(move)] for move in treatment],
        "control_keys": [[list(p) for p in _placements_key(move)] for move in control],
        "union_keys": [[list(p) for p in _placements_key(move)] for move in union],
        "union_means": means, "treatment_choice_union_index": treatment_choice,
        "control_choice_union_index": control_choice, "oracle_union_index": oracle,
        "treatment_regret": treatment_regret, "control_regret": control_regret,
        "treatment_minus_control_regret": treatment_regret - control_regret,
        "treatment_cell_elite_count": cell_elite_count,
        "treatment_control_overlap": len(set(map(_placements_key, treatment))
                                          & set(map(_placements_key, control))),
        "calls": calls, "per_action_counts": [len(v) for v in values],
        "world_ids": world_ids, "evaluator_ids": evaluator_ids,
        "world_digests": digests, "elapsed_seconds": time.perf_counter() - started,
    })
    return out


def main() -> None:
    if OUT.exists() or ROWS.exists():
        raise FileExistsError("refusing to overwrite M720 target scoring artifacts")
    freeze = verify_frozen_file(FREEZE, expected_status="FROZEN_PRE_COLLECTION")
    cohort = verify_frozen_file(COHORT, expected_status="COHORT_FROZEN")
    if (cohort.get("root_count") != 20 or cohort.get("quota") != 20
            or cohort.get("implementation_freeze_sha256") != sha(FREEZE)):
        raise RuntimeError("M720 cohort/freeze linkage or quota invalid")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    started = time.perf_counter(); results = []
    with ROWS.open("x", encoding="utf-8", newline="\n") as stream:
        for index, row in enumerate(cohort["roots"], start=1):
            if time.perf_counter() - started > SPLIT_CAP:
                raise TimeoutError("M720 target split exceeded 14,400 seconds")
            result = evaluate_root(row, lexicon)
            stream.write(json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n")
            stream.flush(); results.append(result)
            print(f"M720 target root {index}/20 elapsed={time.perf_counter()-started:.1f}s", flush=True)
    payload = {"experiment": "M720", "status": "COMPLETE",
               "implementation_freeze_sha256": sha(FREEZE),
               "cohort_sha256": cohort["cohort_sha256"],
               "root_count": len(results), "elapsed_seconds": time.perf_counter() - started,
               "results": results}
    payload["results_sha256"] = canonical_sha(payload)
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": payload["status"], "roots": len(results),
                      "elapsed_seconds": payload["elapsed_seconds"],
                      "results_sha256": payload["results_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
