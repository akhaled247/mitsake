"""Compare paired sampling and sequential elimination on fresh Scrabble roots.

This is an opt-in diagnostic. It does not participate in production move choice.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import statistics
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
VAULT = REPO / "ai-vault-scrabble" / "AI_Vault"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

try:
    from m310_candidate_audit import (  # noqa: E402
        _board, _placements_key, _public_unseen, _rack, _rank_search_candidates,
        _with_zero_streaks,
    )
except ModuleNotFoundError:
    from scripts.m310_candidate_audit import (  # noqa: E402
        _board, _placements_key, _public_unseen, _rack, _rank_search_candidates,
        _with_zero_streaks,
    )
from scrabble_engine.game import PublicView  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.moves import generate_plays  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    native_diagnostic_depth2_trial_value, native_rank_search_candidates,
)


BASE_SEED = 20266679
GAME_COUNT = 40
DISCOVERY_EVALUATIONS = 384
HOLDOUT_WORLDS = 256
MIN_COMPLETE_ROOTS = 30
ROOT_CAP_SECONDS = 240.0
ANALYSIS_CAP_SECONDS = 3 * 60 * 60
STAGE_ACTIVE_COUNTS = (12, 6, 3, 2)
STAGE_ROUNDS = (8, 16, 32, 48)
assert sum(n * r for n, r in zip(STAGE_ACTIVE_COUNTS, STAGE_ROUNDS)) == DISCOVERY_EVALUATIONS


def _seed(label: str, row: dict) -> int:
    payload = f"M377:{label}:{row['seed']}:{row['game_index']}:{row['turn_index']}".encode("ascii")
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "little")


def _eligible_roots(rows: list[dict]) -> list[dict]:
    by_game: dict[tuple[int, int], list[dict]] = {}
    for row in rows:
        if row.get("agent_id") == "search" and "acting_rack_before" in row:
            by_game.setdefault((int(row["seed"]), int(row["game_index"])), []).append(row)
    candidates = []
    for game_rows in by_game.values():
        for row in _with_zero_streaks(game_rows):
            sizes = row.get("rack_sizes_before", [])
            bag = int(row.get("bag_count_before", -1))
            if 1 <= bag <= 20 and len(sizes) == 2 and sum(map(int, sizes)) == 14:
                candidates.append(row)
    candidates.sort(key=lambda r: (int(r["seed"]), int(r["game_index"]), int(r["turn_index"])))
    earliest = {}
    for row in candidates:
        earliest.setdefault((int(row["seed"]), int(row["game_index"])), row)
    return list(earliest.values())


def _root_context(row: dict, lexicon):
    board = _board(row["board_before"])
    rack = _rack(row["acting_rack_before"])
    player = int(row["player"])
    opponent_size = int(row["rack_sizes_before"][1 - player])
    unseen = _public_unseen(row["board_before"], rack)
    bag_count = int(row["bag_count_before"])
    if bag_count <= 0 or sum(unseen.values()) != opponent_size + bag_count:
        raise ValueError("eligible root violates public unseen-tile accounting")
    view = PublicView(
        board=board, rack=rack, unseen=unseen, opponent_rack_size=opponent_size,
        bag_count=bag_count, scores=tuple(row["scores_before"]), player=player,
        lexicon=lexicon, endgame_mode="wespa_double",
        consecutive_zeros=int(row["consecutive_zeros_before"]),
    )
    python_plays = generate_plays(board, rack, lexicon)
    native_candidates = native_rank_search_candidates(
        view, candidates=12, candidate_pool="equity_score_union"
    )[:12]
    python_candidates = _rank_search_candidates(
        python_plays, view, candidates=12, candidate_pool="equity_score_union"
    )[:12]
    native_keys = [_placements_key(move) for move in native_candidates]
    python_keys = [_placements_key(move) for move in python_candidates]
    legal_keys = {_placements_key(move) for move in python_plays}
    if native_keys != python_keys:
        raise ValueError("Rust/Python candidate-order parity failed")
    if len(native_keys) < 2 or len(set(native_keys)) != len(native_keys):
        raise ValueError("root has fewer than two unique legal candidates")
    if any(key not in legal_keys for key in native_keys):
        raise ValueError("candidate legality check failed")
    unseen_tokens = [token for token, count in sorted(unseen.items()) for _ in range(count)]
    return view, native_candidates, unseen_tokens, opponent_size


def _draw_world(rng: random.Random, unseen_tokens: list[str], opponent_size: int) -> list[str]:
    return rng.sample(unseen_tokens, opponent_size)


def _value(view, move, world: list[str], world_seed: int, deadline: float | None = None) -> float:
    if deadline is not None and time.perf_counter() > deadline:
        raise TimeoutError("root exceeded frozen 240-second analysis cap")
    value = float(native_diagnostic_depth2_trial_value(view, move, world, seed=world_seed))
    if not math.isfinite(value):
        raise ValueError("fixed-world evaluator returned a nonfinite value")
    return value


def _uniform(candidates, view, unseen, opponent_size, seed: int, paired: bool,
             deadline: float | None = None):
    rng = random.Random(seed)
    samples = [[] for _ in candidates]
    started = time.perf_counter()
    for world_index in range(32):
        shared_world = _draw_world(rng, unseen, opponent_size) if paired else None
        for arm, move in enumerate(candidates):
            world = shared_world if paired else _draw_world(rng, unseen, opponent_size)
            arm_seed = seed + world_index if paired else seed + world_index * len(candidates) + arm
            samples[arm].append(_value(view, move, world, arm_seed, deadline))
    elapsed = time.perf_counter() - started
    means = [statistics.fmean(values) for values in samples]
    choice = max(range(len(candidates)), key=lambda i: (means[i], -i))
    return {"choice": choice, "means": means, "counts": [len(v) for v in samples],
            "evaluations": sum(map(len, samples)), "elapsed_seconds": elapsed}


def _sequential_halving(candidates, view, unseen, opponent_size, seed: int, paired: bool,
                        deadline: float | None = None):
    rng = random.Random(seed)
    samples = [[] for _ in candidates]
    active = list(range(len(candidates)))
    started = time.perf_counter()
    for stage, rounds in enumerate(STAGE_ROUNDS):
        if len(active) == 1:
            break
        expected_active = STAGE_ACTIVE_COUNTS[stage]
        if len(active) != expected_active:
            raise AssertionError("sequential-halving stage schedule drift")
        for round_index in range(rounds):
            shared_world = _draw_world(rng, unseen, opponent_size) if paired else None
            for arm in active:
                world = shared_world if paired else _draw_world(rng, unseen, opponent_size)
                world_seed = seed + len(samples[arm]) if paired else seed + arm * 1009 + len(samples[arm])
                samples[arm].append(_value(view, candidates[arm], world, world_seed, deadline))
        means = {arm: statistics.fmean(samples[arm]) for arm in active}
        keep = (len(active) + 1) // 2
        active = sorted(active, key=lambda arm: (-means[arm], arm))[:keep]
    elapsed = time.perf_counter() - started
    all_means = [statistics.fmean(values) if values else None for values in samples]
    choice = max(active, key=lambda arm: (statistics.fmean(samples[arm]), -arm))
    return {"choice": choice, "means": all_means, "counts": [len(v) for v in samples],
            "evaluations": sum(map(len, samples)), "elapsed_seconds": elapsed,
            "finalists": active}


def analyze_root(row: dict, lexicon, holdout_worlds: int = HOLDOUT_WORLDS) -> dict:
    started = time.perf_counter()
    deadline = started + ROOT_CAP_SECONDS
    view, candidates, unseen, opponent_size = _root_context(row, lexicon)
    if time.perf_counter() > deadline:
        raise TimeoutError("root candidate generation exceeded frozen 240-second analysis cap")
    if len(candidates) != 12:
        raise ValueError("M-377 frozen design requires 12 candidates per root")
    root_seed = _seed("root", row)
    methods = {
        "independent_uniform": _uniform(candidates, view, unseen, opponent_size,
                                         _seed("independent_uniform", row), False, deadline),
        "paired_uniform": _uniform(candidates, view, unseen, opponent_size,
                                    _seed("paired_uniform", row), True, deadline),
        "independent_sequential": _sequential_halving(
            candidates, view, unseen, opponent_size, _seed("independent_sequential", row), False, deadline
        ),
        "paired_sequential": _sequential_halving(
            candidates, view, unseen, opponent_size, _seed("paired_sequential", row), True, deadline
        ),
    }
    holdout_rng = random.Random(_seed("holdout", row))
    holdout = [[] for _ in candidates]
    holdout_digests = []
    for world_index in range(holdout_worlds):
        world = _draw_world(holdout_rng, unseen, opponent_size)
        holdout_digests.append(hashlib.sha256("".join(world).encode("ascii")).hexdigest())
        for arm, move in enumerate(candidates):
            holdout[arm].append(_value(view, move, world, root_seed + world_index, deadline))
    holdout_means = [statistics.fmean(values) for values in holdout]
    if any(len(values) != holdout_worlds for values in holdout):
        raise ValueError("holdout evaluation matrix is incomplete")
    oracle = max(range(len(candidates)), key=lambda i: (holdout_means[i], -i))
    for method in methods.values():
        choice = method["choice"]
        method["holdout_regret"] = holdout_means[oracle] - holdout_means[choice]
        method["holdout_oracle_match"] = choice == oracle
    elapsed = time.perf_counter() - started
    if elapsed > 180:
        raise TimeoutError("root exceeded frozen 240-second analysis cap")
    return {
        "seed": int(row["seed"]), "game_index": int(row["game_index"]),
        "turn_index": int(row["turn_index"]), "bag_count": int(row["bag_count_before"]),
        "candidates": [[list(p) for p in _placements_key(move)] for move in candidates],
        "methods": methods, "holdout_worlds": holdout_worlds,
        "holdout_candidate_means": holdout_means, "holdout_oracle_index": oracle,
        "holdout_world_digests": holdout_digests, "elapsed_seconds": elapsed,
    }


def validate_inputs(panel: dict, integrity: dict, rows: list[dict]) -> None:
    expected_seeds = list(range(BASE_SEED, BASE_SEED + GAME_COUNT))
    if panel.get("experiment_id") != "M-377-observation" or panel.get("scheduled_games") != GAME_COUNT:
        raise ValueError("panel identity/game-count mismatch")
    if integrity.get("experiment_id") != "M-377-observation" or not integrity.get("integrity_pass"):
        raise ValueError("M-310 integrity gate failed")
    summary = integrity.get("summary", {})
    if summary.get("scheduled_games") != GAME_COUNT or summary.get("completed_valid_games") != GAME_COUNT:
        raise ValueError("M-310 game coverage mismatch")
    if summary.get("privacy_violations") or summary.get("unseen_multiset_checks_passed") != summary.get("valid_search_turns"):
        raise ValueError("M-310 tile/privacy checks failed")
    details = panel.get("games_detail", [])
    if len(details) != GAME_COUNT or [int(g.get("seed", -1)) for g in details] != expected_seeds:
        raise ValueError("panel seed coverage/order mismatch")
    if sum(bool(g.get("agent_a_starts")) for g in details) != 20:
        raise ValueError("panel seat balance mismatch")
    if any(g.get("truncated") or g.get("external_source") != "macondo-simming" for g in details):
        raise ValueError("panel has truncation or wrong opponent")
    if any(row.get("experiment_id") != "M-377-observation" for row in rows):
        raise ValueError("trace experiment-id mismatch")
    trace_keys = {(int(r["seed"]), int(r["game_index"])) for r in rows}
    want = {(seed, index) for index, seed in enumerate(expected_seeds)}
    if trace_keys != want:
        raise ValueError("trace seed/index coverage mismatch")


def run(panel_path: Path, trace_path: Path, integrity_path: Path, output_path: Path,
        lexicon_path: str | None = None) -> dict:
    panel = json.loads(panel_path.read_text(encoding="utf-8"))
    integrity = json.loads(integrity_path.read_text(encoding="utf-8"))
    rows = [json.loads(line) for line in trace_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    validate_inputs(panel, integrity, rows)
    roots = _eligible_roots(rows)
    if len(roots) < MIN_COMPLETE_ROOTS:
        raise ValueError(f"only {len(roots)} eligible roots; require {MIN_COMPLETE_ROOTS}")
    lexicon = get_cached_lexicon(lexicon_path or str(default_lexicon_path()))
    analyses = []
    incomplete = []
    analysis_deadline = time.perf_counter() + ANALYSIS_CAP_SECONDS
    for index, row in enumerate(roots, 1):
        if time.perf_counter() > analysis_deadline:
            raise TimeoutError("M-310 plus M-377 analysis exceeded the frozen three-hour cap")
        try:
            root_analysis = analyze_root(row, lexicon)
        except TimeoutError as exc:
            incomplete.append({"seed": int(row["seed"]), "game_index": int(row["game_index"]),
                               "turn_index": int(row["turn_index"]), "reason": str(exc)})
            print(f"root {index}/{len(roots)} timed out", flush=True)
            continue
        if any(method["evaluations"] != DISCOVERY_EVALUATIONS
               for method in root_analysis["methods"].values()):
            raise ValueError("discovery method violated equal evaluation budget")
        analyses.append(root_analysis)
        print(f"root {index}/{len(roots)} complete", flush=True)
    if len(analyses) < MIN_COMPLETE_ROOTS:
        raise ValueError(f"only {len(analyses)} complete roots; require {MIN_COMPLETE_ROOTS}")
    diffs = [r["methods"]["paired_sequential"]["holdout_regret"]
             - r["methods"]["independent_uniform"]["holdout_regret"] for r in analyses]
    rng = np.random.default_rng(3770001)
    boot = np.array([np.mean(rng.choice(diffs, size=len(diffs), replace=True)) for _ in range(10_000)])
    method_summary = {}
    for name in ("independent_uniform", "paired_uniform", "independent_sequential", "paired_sequential"):
        regrets = [r["methods"][name]["holdout_regret"] for r in analyses]
        method_summary[name] = {
            "mean_holdout_regret": statistics.fmean(regrets),
            "median_holdout_regret": statistics.median(regrets),
            "oracle_match_rate": statistics.fmean(float(r["methods"][name]["holdout_oracle_match"]) for r in analyses),
            "mean_native_evaluations": statistics.fmean(r["methods"][name]["evaluations"] for r in analyses),
            "mean_elapsed_seconds": statistics.fmean(r["methods"][name]["elapsed_seconds"] for r in analyses),
        }
    result = {
        "schema_version": 1, "experiment_id": "M-377",
        "seed_block": [BASE_SEED, BASE_SEED + GAME_COUNT - 1],
        "selected_roots": len(roots), "complete_roots": len(analyses),
        "incomplete_roots": incomplete,
        "candidate_count": 12, "discovery_evaluation_budget_per_method": DISCOVERY_EVALUATIONS,
        "holdout_worlds_per_root": HOLDOUT_WORLDS,
        "paired_sequential_minus_independent_uniform_regret_mean": statistics.fmean(diffs),
        "paired_sequential_minus_independent_uniform_regret_bootstrap_95": [
            float(np.quantile(boot, .025)), float(np.quantile(boot, .975))
        ],
        "bootstrap_seed": 3770001, "methods": method_summary, "roots": analyses,
        "input_sha256": {
            "panel": _sha256(panel_path), "trace": _sha256(trace_path),
            "integrity": _sha256(integrity_path),
        },
        "interpretation_limit": "Diagnostic selection regret under a fixed depth-2 evaluator; not a strength, formal stopping guarantee, or production result.",
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--panel", type=Path, required=True)
    parser.add_argument("--trace", type=Path, required=True)
    parser.add_argument("--integrity", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--lexicon")
    args = parser.parse_args(argv)
    result = run(args.panel, args.trace, args.integrity, args.output, args.lexicon)
    print(json.dumps({key: value for key, value in result.items() if key != "roots"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
