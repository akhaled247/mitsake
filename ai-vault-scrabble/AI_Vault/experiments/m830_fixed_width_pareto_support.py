"""One-shot M830 fixed-cardinality support diagnostic on fresh public roots."""
from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
MITSAKE = REPO / "mitsake"
EXP = Path(__file__).resolve().parent
PREFLIGHT = EXP / "M-830_preflight.json"
FREEZE = EXP / "M-830_source_freeze_v05.json"
POSITIONS = EXP / "M-830_positions.json"
PROGRESS = EXP / "M-830_progress.jsonl"
RESULT = EXP / "M-830_results.json"
MANIFEST = EXP / "M-830_manifest.json"
SEEDS = range(8300101, 8300201)
QUOTAS = {"low": 0, "medium": 0, "high": 0}
CAP_TOTAL, CAP_ROOT = 600.0, 120.0

sys.path.insert(0, str(MITSAKE))
sys.path.insert(0, str(MITSAKE / "scripts"))
sys.path.insert(0, str(EXP))
import m828_real_position_crossfit as common  # noqa: E402


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                  ensure_ascii=True).encode("ascii")).hexdigest()


def atomic(path: Path, value) -> None:
    temp = path.with_name(path.name + f".{__import__('os').getpid()}.tmp")
    temp.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temp.replace(path)


def collect(lexicon):
    from scrabble_engine.game import Game, play_match
    quotas, roots, attempted = dict(QUOTAS), [], []
    for seed in SEEDS:
        capture = common.Capture(Game.new(lexicon, seed=seed), seed)
        game = capture.game
        play_match(game, lambda _player: capture, max_turns=120)
        if not game.over:
            raise RuntimeError(f"capture game {seed} did not terminate")
        game.assert_tile_invariant()
        row = capture.row
        accepted = bool(row is not None and quotas[row["branch_band"]] < 2)
        if accepted:
            roots.append(row)
            quotas[row["branch_band"]] += 1
        attempted.append({"seed": seed, "terminal": True, "plies": len(game.history),
                          "eligible": row is not None, "accepted": accepted})
        if all(n == 2 for n in quotas.values()):
            break
    return {"status": "CAPTURED" if all(n == 2 for n in quotas.values()) else "CAPTURE_SHORTFALL",
            "seed_frame": [SEEDS.start, SEEDS.stop - 1], "games_attempted": attempted,
            "branch_quotas": quotas, "roots": roots}


def verify_freeze():
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    body = dict(frozen)
    digest = body.pop("freeze_sha256", None)
    if frozen.get("status") != "FROZEN_PRE_CAPTURE" or digest != canonical(body):
        raise RuntimeError("M830 source freeze v05 invalid")
    for item in frozen["files"]:
        path = REPO / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or sha(path) != item["sha256"]:
            raise RuntimeError(f"frozen source changed: {item['path']}")


def seedless_preflight(lexicon):
    from collections import Counter
    from scrabble_engine.agents import _rank_search_candidates
    from scrabble_engine.board import Board
    from scrabble_engine.game import PublicView
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.native_bridge import native_rank_search_candidates
    from scrabble_engine.tiles import DISTRIBUTION, Tile
    from scrabble_engine.lexicon import Lexicon
    from m377_paired_sequential_move_identification import _placements_key

    lexicon = Lexicon(["AA", "AB", "AC", "AD", "AE", "AF", "BA", "CA"], name="enable1")
    rack = tuple(Tile(x) for x in "AABCDEF")
    unseen = Counter(DISTRIBUTION)
    for tile in rack:
        unseen.subtract({"?" if tile.is_blank else tile.letter: 1})
    unseen += Counter()
    view = PublicView(Board(), rack, unseen, 7, sum(unseen.values()) - 7,
                      (0, 0), 0, lexicon, "wespa_double", 0)
    plays = generate_plays(view.board, view.rack, lexicon)
    py_control = _rank_search_candidates(plays, view, candidates=12,
                                         candidate_pool="equity_score_union")
    native_control = native_rank_search_candidates(view, candidates=12,
                                                   candidate_pool="equity_score_union")
    treatment = _rank_search_candidates(plays, view, candidates=12,
                                        candidate_pool="pareto_score_leave_exposure")
    pkeys = [_placements_key(m) for m in py_control]
    nkeys = [_placements_key(m) for m in native_control]
    tkeys = [_placements_key(m) for m in treatment]
    legal = {_placements_key(m) for m in plays}
    if pkeys != nkeys or len(set(pkeys)) != len(pkeys):
        raise RuntimeError("seedless full-support native/Python control parity failed")
    if len(tkeys) != len(pkeys) or len(set(tkeys)) != len(tkeys):
        raise RuntimeError("seedless Pareto cardinality/uniqueness failed")
    if any(k not in legal for k in pkeys + tkeys):
        raise RuntimeError("seedless support contains an illegal action")
    repeated = _rank_search_candidates(plays, view, candidates=12,
                                       candidate_pool="pareto_score_leave_exposure")
    if tkeys != [_placements_key(m) for m in repeated]:
        raise RuntimeError("seedless Pareto support is nondeterministic")
    payload = {"experiment": "M830", "status": "PASS_SEEDLESS_SUPPORT_PREFLIGHT",
               "fixture": "empty board, rack AABCDEF, eight-word deterministic lexicon",
               "legal_move_count": len(plays), "control_count": len(pkeys),
               "treatment_count": len(tkeys), "native_python_full_order_parity": True,
               "treatment_cardinality_equal": True, "legal_unique_deterministic": True}
    atomic(PREFLIGHT, payload)
    return payload


def run():
    if any(p.exists() for p in (POSITIONS, PROGRESS, RESULT, MANIFEST)):
        raise FileExistsError("M830 output exists; refusing rerun or overwrite")
    verify_freeze()
    from scrabble_engine.lexicon import get_cached_lexicon
    lexicon = get_cached_lexicon(str(MITSAKE / "lexicons" / "nwl23.txt"))
    if PREFLIGHT.exists():
        preflight = json.loads(PREFLIGHT.read_text(encoding="utf-8"))
        if preflight.get("status") != "PASS_SEEDLESS_SUPPORT_PREFLIGHT":
            raise RuntimeError("existing M830 preflight is not a PASS")
    else:
        seedless_preflight(lexicon)
    started = time.monotonic()
    cohort = collect(lexicon)
    atomic(POSITIONS, cohort)
    if cohort["status"] != "CAPTURED":
        result = {"experiment": "M829", "status": cohort["status"],
                  "branch_quotas": cohort["branch_quotas"],
                  "games_attempted": len(cohort["games_attempted"]),
                  "elapsed_seconds": time.monotonic() - started,
                  "interpretation": "capture feasibility only; no rollout/strength inference"}
        atomic(RESULT, result)
        write_manifest()
        return result

    from scrabble_engine.agents import _rank_search_candidates
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.native_bridge import (native_diagnostic_depth2_trial_values,
                                               native_rank_search_candidates)
    from scrabble_engine.m692_public_data import serialize_view
    from scrabble_engine.tiles import Tile
    from m377_paired_sequential_move_identification import _placements_key

    results = []
    for root_index, row in enumerate(cohort["roots"]):
        root_started = time.monotonic()
        if time.monotonic() - started >= CAP_TOTAL:
            raise TimeoutError("M830 aggregate time cap")
        view, _truncated_control, unseen, opp_size = common.root_context(row, lexicon)
        plays = generate_plays(view.board, view.rack, view.lexicon)
        tick = time.perf_counter()
        control_timed = _rank_search_candidates(plays, view, candidates=12,
                                                candidate_pool="equity_score_union")
        control_seconds = time.perf_counter() - tick
        native_full = native_rank_search_candidates(view, candidates=12,
                                                    candidate_pool="equity_score_union")
        if [_placements_key(m) for m in control_timed] != [_placements_key(m) for m in native_full]:
            raise RuntimeError("full untruncated control support parity failed")
        control = control_timed
        tick = time.perf_counter()
        treatment = _rank_search_candidates(plays, view, candidates=12,
                                             candidate_pool="pareto_score_leave_exposure")
        treatment_seconds = time.perf_counter() - tick
        control_keys = [_placements_key(m) for m in control]
        treatment_keys = [_placements_key(m) for m in treatment]
        if len(control_keys) != len(treatment_keys) or len(set(control_keys)) != len(control_keys):
            raise RuntimeError("support cardinality or uniqueness mismatch")
        legal_keys = {_placements_key(m) for m in plays}
        if any(k not in legal_keys for k in control_keys + treatment_keys):
            raise RuntimeError("candidate support contains illegal action")
        key_to_move = {}
        for move in control + treatment:
            key_to_move.setdefault(_placements_key(move), move)
        union_keys = list(dict.fromkeys(control_keys + treatment_keys))
        union_moves = [key_to_move[k] for k in union_keys]
        rng_seed = int.from_bytes(hashlib.sha256(
            f"M830:{row['seed']}:{row['turn_index']}:{row['player']}".encode()).digest()[:8], "little")
        rng, worlds = random.Random(rng_seed), []
        for i in range(256):
            rack = rng.sample(unseen, opp_size)
            eval_seed = int.from_bytes(hashlib.sha256(
                f"M830:evaluator:{rng_seed}:{i}".encode()).digest()[:8], "little")
            worlds.append({"rack": [Tile("?", True) if t == "?" else Tile(t) for t in rack],
                           "evaluator_seed": eval_seed})
        if len({w["evaluator_seed"] for w in worlds}) != 256:
            raise RuntimeError("world evaluator seeds are not unique")
        before = serialize_view(view)
        matrix = native_diagnostic_depth2_trial_values(view, union_moves, worlds,
                                                       transition="legal_state")
        if serialize_view(view) != before:
            raise RuntimeError("native evaluation mutated public view")
        if len(matrix) != len(union_keys) or any(len(r) != 256 for r in matrix):
            raise RuntimeError("action/world matrix shape mismatch")
        if any(not math.isfinite(v) for r in matrix for v in r):
            raise RuntimeError("nonfinite evaluator value")
        value_by_key = {k: vals for k, vals in zip(union_keys, matrix)}
        discovery_n = 64
        control_pick = max(control_keys, key=lambda k: (statistics.fmean(value_by_key[k][:discovery_n]), -union_keys.index(k)))
        treatment_pick = max(treatment_keys, key=lambda k: (statistics.fmean(value_by_key[k][:discovery_n]), -union_keys.index(k)))
        control_validation = statistics.fmean(value_by_key[control_pick][discovery_n:])
        treatment_validation = statistics.fmean(value_by_key[treatment_pick][discovery_n:])
        result = {
            "root_index": root_index, "seed": row["seed"], "turn_index": row["turn_index"],
            "branch_band": row["branch_band"], "legal_move_count": row["legal_move_count"],
            "control_support_count": len(control_keys), "treatment_support_count": len(treatment_keys),
            "support_overlap": len(set(control_keys) & set(treatment_keys)),
            "support_union_count": len(union_keys), "discovery_worlds": discovery_n,
            "validation_worlds": 256-discovery_n,
            "control_selected_index": control_keys.index(control_pick),
            "treatment_selected_index": treatment_keys.index(treatment_pick),
            "control_validation_value": control_validation,
            "treatment_validation_value": treatment_validation,
            "treatment_minus_control": treatment_validation-control_validation,
            "control_selection_seconds": control_seconds,
            "treatment_selection_seconds": treatment_seconds,
            "elapsed_seconds": time.monotonic()-root_started,
        }
        if result["elapsed_seconds"] > CAP_ROOT:
            raise TimeoutError(f"M830 root {root_index} exceeded {CAP_ROOT}s")
        results.append(result)
        with PROGRESS.open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(result, sort_keys=True) + "\n")
        if time.monotonic()-started >= CAP_TOTAL:
            raise TimeoutError("M830 aggregate cap reached")

    deltas = [r["treatment_minus_control"] for r in results]
    mean_delta = statistics.fmean(deltas)
    wins = sum(d > 0 for d in deltas)
    ratios = [r["treatment_selection_seconds"] / max(r["control_selection_seconds"], 1e-12)
              for r in results]
    treatment_times = sorted(r["treatment_selection_seconds"] for r in results)
    p95_treatment_ms = treatment_times[min(len(treatment_times)-1, math.ceil(.95*len(treatment_times))-1)]*1000
    payload = {"experiment": "M830", "status": "COMPLETE_FIXED_WIDTH_PARETO_SUPPORT_DIAGNOSTIC",
               "root_count": len(results), "mean_treatment_minus_control_validation": mean_delta,
               "treatment_wins": wins, "root_deltas": deltas,
               "median_selection_time_ratio": statistics.median(ratios),
               "p95_treatment_selection_ms": p95_treatment_ms,
               "registered_gate_pass": mean_delta >= 1.0 and wins >= 4 and p95_treatment_ms < 100
                 and sorted(ratios)[min(len(ratios)-1, math.ceil(.95*len(ratios))-1)] <= 1.25,
               "reference_limit": "independent 192-world held-out mean; Monte Carlo, not exact",
               "strength_inference": "none; local mechanism diagnostic only",
               "elapsed_seconds": time.monotonic()-started, "roots": results}
    atomic(RESULT, payload)
    write_manifest()
    return payload


def write_manifest():
    files = [EXP / name for name in ("M-830_fixed_width_pareto_support_preregistration.md",
             "m830_fixed_width_pareto_support.py", "M-830_amendment01.md",
             "M-830_amendment02.md", "M-830_amendment03.md",
             "M-830_source_freeze_v05.json",
             "M-830_preflight.json", "M-830_positions.json", "M-830_progress.jsonl", "M-830_results.json")]
    atomic(MANIFEST, {"experiment": "M830", "files": [
        {"path": str(p.relative_to(REPO)), "bytes": p.stat().st_size, "sha256": sha(p)} for p in files],
        "generated_after_run": True})


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
