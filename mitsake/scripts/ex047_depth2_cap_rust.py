"""EX-047: depth-2 with lowered per-decision ms cap (treatment only) vs champion depth-1.

Control and treatment both play search vs heuristic on identical seeds.
Paired Δspread = treatment spread_a − control spread_a (agent A is always search).
Requires SCRABBLE_ENGINE=rust for preregistered gates (see EX-047 prereg).
"""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

import argparse
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.benchmark import _standard_error
from scrabble_engine.benchmark_seeds import validate_panel_seeds
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.match_eval import play_series_recorded

from scripts.profile_search_three_positions import (
    _empty_bag_above_exact_cap,
    profile_one,
)
from scrabble_engine.game import Game
from scrabble_engine.search_benchmark import build_after_one_greedy_opening

EX_ID = "EX-047"
BASE_SEED = 20261801
PROBE_GAMES = 4
PREFIX_GAMES = 10
MAIN_GAMES = 40
PREFIX_GATE_DELTA = 5.0
WALL_CEILING = 1200.0
CV_THRESHOLD = 0.15
PROFILE_RATIO_MAX = 2.05
TREATMENT_DEPTH2_MS_CAP = 1200.0

CHAMPION_KWARGS = {
    "candidates": 6,
    "trials": 4,
    "search_exact_endgame": True,
    "search_reply_eval": "max_score",
    "search_rollout_utility": "legacy",
    "search_rollout_depth": 1,
    "search_rollout_depth_ms_cap": 2500.0,
    "search_pair_trial_samples": False,
    "search_isolated_trial_sampling": False,
    "search_reject_score_sacrifice_override": True,
}

TREATMENT_KWARGS = {
    **CHAMPION_KWARGS,
    "search_rollout_depth": 2,
    "search_rollout_depth_ms_cap": TREATMENT_DEPTH2_MS_CAP,
}


def game_seeds(base_seed: int, games: int) -> list[int]:
    return [base_seed + i for i in range(games)]


def search_engine_label() -> str:
    return os.environ.get("SCRABBLE_ENGINE", "rust").strip().lower()


def require_rust_engine() -> None:
    if search_engine_label() != "rust":
        raise SystemExit(
            f"{EX_ID}: SCRABBLE_ENGINE=rust required per prereg (got {search_engine_label()!r})"
        )


def paired_delta_summary(control: dict, treatment: dict) -> dict:
    control_by_seed = {row["seed"]: row for row in control["games_detail"]}
    treatment_by_seed = {row["seed"]: row for row in treatment["games_detail"]}
    seeds = sorted(control_by_seed.keys())
    if seeds != sorted(treatment_by_seed.keys()):
        raise ValueError("control and treatment game seeds do not match")
    deltas: list[float] = []
    rows: list[dict] = []
    for seed in seeds:
        c_spread = float(control_by_seed[seed]["spread_a"])
        t_spread = float(treatment_by_seed[seed]["spread_a"])
        delta = t_spread - c_spread
        deltas.append(delta)
        rows.append(
            {
                "seed": seed,
                "control_spread_a": c_spread,
                "treatment_spread_a": t_spread,
                "delta_spread": delta,
            }
        )
    mean = sum(deltas) / len(deltas)
    se = _standard_error(deltas, mean)
    ci = None
    if se is not None:
        ci = [mean - 1.96 * se, mean + 1.96 * se]
    return {
        "paired_games": len(deltas),
        "mean_delta_spread": mean,
        "delta_se": se,
        "delta_ci95": ci,
        "per_game": rows,
    }


def profile_wall_ratio(control_positions: list[dict], treatment_positions: list[dict]) -> dict:
    control_wall = sum(float(p["wall_seconds"]) for p in control_positions)
    treatment_wall = sum(float(p["wall_seconds"]) for p in treatment_positions)
    ratio = treatment_wall / control_wall if control_wall > 0 else float("inf")
    return {
        "control_wall_seconds": control_wall,
        "treatment_wall_seconds": treatment_wall,
        "wall_ratio": ratio,
        "profile_ratio_max": PROFILE_RATIO_MAX,
        "profile_gate_pass": ratio <= PROFILE_RATIO_MAX,
    }


def run_profile_three_fixtures(lexicon_path: str) -> dict:
    require_rust_engine()
    lexicon = get_cached_lexicon(lexicon_path)
    opening_path = AI_VAULT_ROOT / "experiments" / "sample_opening.json"
    games = {
        "opening_seed7": Game.load(str(opening_path), lexicon),
        "after_one_greedy_opening": build_after_one_greedy_opening(opening_path, lexicon),
        "empty_bag_8_rack_tiles": _empty_bag_above_exact_cap(lexicon),
    }
    seed, candidates, trials = 0, 6, 4
    control_cap = CHAMPION_KWARGS["search_rollout_depth_ms_cap"]
    treatment_cap = TREATMENT_KWARGS["search_rollout_depth_ms_cap"]
    control_positions = [
        profile_one(
            name,
            game,
            seed=seed,
            candidates=candidates,
            trials=trials,
            rollout_depth=1,
            rollout_depth_ms_cap=control_cap,
        )
        for name, game in games.items()
    ]
    treatment_positions = [
        profile_one(
            name,
            game,
            seed=seed,
            candidates=candidates,
            trials=trials,
            rollout_depth=2,
            rollout_depth_ms_cap=treatment_cap,
        )
        for name, game in games.items()
    ]
    gate = profile_wall_ratio(control_positions, treatment_positions)
    return {
        "control_positions": control_positions,
        "treatment_positions": treatment_positions,
        "profile_gate": gate,
    }


def _run_arm(base_seed: int, games: int, arm: str, lexicon_path: str) -> dict:
    kwargs = CHAMPION_KWARGS if arm == "control" else TREATMENT_KWARGS
    return play_series_recorded(
        lexicon_path,
        "search",
        "heuristic",
        games,
        base_seed,
        **kwargs,
    )


def runtime_projection(control: dict, treatment: dict) -> dict:
    walls: list[float] = []
    for row in control["games_detail"]:
        walls.append(float(row["wall_seconds"]))
    for row in treatment["games_detail"]:
        walls.append(float(row["wall_seconds"]))
    n = len(walls)
    mean_wall = sum(walls) / n
    if n > 1:
        var = sum((w - mean_wall) ** 2 for w in walls) / (n - 1)
        std = math.sqrt(var)
        cv = std / mean_wall if mean_wall > 0 else 0.0
    else:
        cv = 0.0
    point = 10.0 * (float(control["total_wall_seconds"]) + float(treatment["total_wall_seconds"]))
    conservative = point * (1.0 + cv) if cv > CV_THRESHOLD else point
    return {
        "probe_game_walls": walls,
        "probe_wall_cv": cv,
        "point_estimate_40game_seconds": point,
        "conservative_estimate_40game_seconds": conservative,
        "wall_ceiling_seconds": WALL_CEILING,
        "runtime_gate_pass": conservative <= WALL_CEILING,
    }


def _git_head() -> str | None:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=False,
            cwd=ROOT,
        )
        if out.returncode == 0:
            return out.stdout.strip()
    except OSError:
        return None
    return None


def run_stage(
    stage: str,
    *,
    base_seed: int,
    games: int,
    lexicon_path: str,
    json_out: Path | None,
) -> dict:
    if stage == "profile":
        require_rust_engine()
        started = time.perf_counter()
        profile_body = run_profile_three_fixtures(lexicon_path)
        wall = time.perf_counter() - started
        gate = profile_body["profile_gate"]
        artifact = {
            "experiment_id": EX_ID,
            "stage": stage,
            "search_engine": search_engine_label(),
            "git_revision": _git_head(),
            "control": {"rollout_depth": 1, "kwargs": CHAMPION_KWARGS},
            "treatment": {"rollout_depth": 2, "kwargs": TREATMENT_KWARGS},
            "profile": profile_body,
            "combined_wall_seconds": wall,
        }
        if json_out:
            json_out.parent.mkdir(parents=True, exist_ok=True)
            json_out.write_text(json.dumps(artifact, indent=2), encoding="utf-8")
        return artifact

    err = validate_panel_seeds(base_seed, games)
    if err:
        raise ValueError(err)

    require_rust_engine()
    started = time.perf_counter()
    control = _run_arm(base_seed, games, "control", lexicon_path)
    treatment = _run_arm(base_seed, games, "treatment", lexicon_path)
    paired = paired_delta_summary(control, treatment)
    wall = time.perf_counter() - started
    runtime = None
    if stage == "probe":
        runtime = runtime_projection(control, treatment)
    prefix_pass = None
    sc_int_reject = None
    if stage == "prefix":
        prefix_pass = paired["mean_delta_spread"] >= PREFIX_GATE_DELTA
        sc_int_reject = paired["mean_delta_spread"] <= 0
    artifact = {
        "experiment_id": EX_ID,
        "stage": stage,
        "base_seed": base_seed,
        "games": games,
        "game_seeds": game_seeds(base_seed, games),
        "search_engine": search_engine_label(),
        "control": {
            "arm": "depth1_champion",
            "summary": {
                k: control[k]
                for k in ("mean_spread", "spread_ci95", "wins", "draws", "losses", "score_rate")
            },
            "total_wall_seconds": control["total_wall_seconds"],
            "kwargs": CHAMPION_KWARGS,
        },
        "treatment": {
            "arm": "depth2_cap1200",
            "summary": {
                k: treatment[k]
                for k in ("mean_spread", "spread_ci95", "wins", "draws", "losses", "score_rate")
            },
            "total_wall_seconds": treatment["total_wall_seconds"],
            "kwargs": TREATMENT_KWARGS,
        },
        "paired": paired,
        "runtime_projection": runtime,
        "prefix_gate_delta_min": PREFIX_GATE_DELTA if stage == "prefix" else None,
        "prefix_pass": prefix_pass,
        "sc_int_reject": sc_int_reject,
        "combined_wall_seconds": wall,
        "movegen_backend": control.get("movegen_backend"),
        "git_revision": control.get("git_revision") or _git_head(),
    }
    if json_out:
        json_out.parent.mkdir(parents=True, exist_ok=True)
        json_out.write_text(json.dumps(artifact, indent=2), encoding="utf-8")
    return artifact


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "EX-047 depth-2 cap rust: treatment depth-2 @ 1200ms cap vs champion depth-1 @ 2500ms "
            "(search vs heuristic). Set SCRABBLE_ENGINE=rust."
        )
    )
    parser.add_argument(
        "--stage",
        choices=("profile", "probe", "prefix", "main"),
        default="probe",
        help="profile: 3-fixture wall ratio; probe: 4-game runtime; prefix: 10; main: 40",
    )
    parser.add_argument("--base-seed", type=int, default=None)
    parser.add_argument("--games", type=int, default=None)
    parser.add_argument("--json-out", type=Path, default=None)
    parser.add_argument("--lexicon", type=str, default="")
    args = parser.parse_args(argv)

    defaults = {
        "profile": 0,
        "probe": PROBE_GAMES,
        "prefix": PREFIX_GAMES,
        "main": MAIN_GAMES,
    }
    base_seed = args.base_seed if args.base_seed is not None else BASE_SEED
    if args.stage == "profile":
        games = 0
    else:
        games = args.games if args.games is not None else defaults[args.stage]

    lexicon_path = args.lexicon or default_lexicon_path()
    default_out = (
        AI_VAULT_ROOT
        / "experiments"
        / f"EX-047_depth2_cap_rust_{args.stage}_{base_seed}_{games or 'profile'}games.json"
    )
    json_out = args.json_out or default_out

    artifact = run_stage(args.stage, base_seed=base_seed, games=games, lexicon_path=lexicon_path, json_out=json_out)

    if args.stage == "profile":
        gate = artifact["profile"]["profile_gate"]
        print(
            f"{EX_ID} profile: ratio={gate['wall_ratio']:.4f} "
            f"pass={gate['profile_gate_pass']} engine={artifact['search_engine']}"
        )
        print(f"artifact={json_out}")
        if not gate["profile_gate_pass"]:
            print("STOP_AT_PROFILE_GATE per prereg; do not run probe for strength")
            return 2
        return 0

    paired = artifact["paired"]
    mean = paired["mean_delta_spread"]
    ci = paired.get("delta_ci95")
    ci_str = f"{ci[0]:.2f} to {ci[1]:.2f}" if ci else "na"
    print(f"{EX_ID} {args.stage}: paired mean delta_spread={mean:.2f} (95% CI {ci_str})")
    print(f"treatment vs heuristic mean spread: {artifact['treatment']['summary']['mean_spread']:.2f}")
    print(f"control vs heuristic mean spread: {artifact['control']['summary']['mean_spread']:.2f}")
    print(f"wall={artifact['combined_wall_seconds']:.1f}s engine={artifact.get('search_engine')}")
    print(f"artifact={json_out}")
    if args.stage == "probe" and artifact["runtime_projection"]:
        rt = artifact["runtime_projection"]
        print(
            f"runtime: point={rt['point_estimate_40game_seconds']:.1f}s "
            f"conservative={rt['conservative_estimate_40game_seconds']:.1f}s "
            f"cv={rt['probe_wall_cv']:.3f} pass={rt['runtime_gate_pass']}"
        )
        if not rt["runtime_gate_pass"]:
            print("STOP_AT_RUNTIME_GATE per prereg; do not run prefix for strength")
            return 3
    if args.stage == "prefix":
        if artifact["sc_int_reject"]:
            print("SC-INT REJECT (mean delta <= 0)")
        if artifact["prefix_pass"]:
            print(f"PREFIX GATE PASS (>= {PREFIX_GATE_DELTA})")
        else:
            print(f"PREFIX GATE FAIL (< {PREFIX_GATE_DELTA}); do not run main per prereg")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
