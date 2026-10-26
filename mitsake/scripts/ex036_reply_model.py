"""EX-036: reply_eval max_equity vs champion max_score on held-out panel.

Control and treatment both play search vs heuristic on identical seeds.
Paired Δspread = treatment spread_a − control spread_a (agent A is always search).
"""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

import argparse
import json
import math
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.benchmark import _standard_error
from scrabble_engine.lexicon import default_lexicon_path
from scrabble_engine.match_eval import play_series_recorded

EX_ID = "EX-036"
PREFIX_BASE_SEED = 20261641
PREFIX_GAMES = 10
MAIN_GAMES = 40
PREFIX_GATE_DELTA = 5.0

CHAMPION_KWARGS = {
    "candidates": 6,
    "trials": 4,
    "search_exact_endgame": True,
    "search_rollout_utility": "legacy",
    "search_rollout_depth": 1,
    "search_pair_trial_samples": False,
    "search_isolated_trial_sampling": False,
}


def game_seeds(base_seed: int, games: int) -> list[int]:
    return [base_seed + i for i in range(games)]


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


def _run_arm(base_seed: int, games: int, reply_eval: str, lexicon_path: str) -> dict:
    return play_series_recorded(
        lexicon_path,
        "search",
        "heuristic",
        games,
        base_seed,
        search_reply_eval=reply_eval,
        **CHAMPION_KWARGS,
    )


def run_stage(
    stage: str,
    *,
    base_seed: int,
    games: int,
    lexicon_path: str,
    json_out: Path | None,
) -> dict:
    started = time.perf_counter()
    control = _run_arm(base_seed, games, "max_score", lexicon_path)
    treatment = _run_arm(base_seed, games, "max_equity", lexicon_path)
    paired = paired_delta_summary(control, treatment)
    wall = time.perf_counter() - started
    prefix_pass = None
    if stage == "prefix":
        prefix_pass = paired["mean_delta_spread"] >= PREFIX_GATE_DELTA
    artifact = {
        "experiment_id": EX_ID,
        "stage": stage,
        "base_seed": base_seed,
        "games": games,
        "game_seeds": game_seeds(base_seed, games),
        "control": {
            "search_reply_eval": "max_score",
            "summary": {k: control[k] for k in ("mean_spread", "spread_ci95", "wins", "draws", "losses", "score_rate")},
            "total_wall_seconds": control["total_wall_seconds"],
        },
        "treatment": {
            "search_reply_eval": "max_equity",
            "summary": {k: treatment[k] for k in ("mean_spread", "spread_ci95", "wins", "draws", "losses", "score_rate")},
            "total_wall_seconds": treatment["total_wall_seconds"],
        },
        "paired": paired,
        "prefix_gate_delta_min": PREFIX_GATE_DELTA if stage == "prefix" else None,
        "prefix_pass": prefix_pass,
        "combined_wall_seconds": wall,
        "movegen_backend": control.get("movegen_backend"),
        "git_revision": control.get("git_revision"),
    }
    if json_out:
        json_out.parent.mkdir(parents=True, exist_ok=True)
        json_out.write_text(json.dumps(artifact, indent=2), encoding="utf-8")
    return artifact


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="EX-036 reply model: max_equity vs max_score (search vs heuristic).")
    parser.add_argument(
        "--stage",
        choices=("prefix", "main"),
        default="prefix",
        help="prefix: 10 games; main: 40 games (only after prefix gate)",
    )
    parser.add_argument("--base-seed", type=int, default=None)
    parser.add_argument("--games", type=int, default=None)
    parser.add_argument("--json-out", type=Path, default=None)
    parser.add_argument("--lexicon", type=str, default="")
    args = parser.parse_args(argv)

    if args.stage == "prefix":
        base_seed = args.base_seed if args.base_seed is not None else PREFIX_BASE_SEED
        games = args.games if args.games is not None else PREFIX_GAMES
    else:
        base_seed = args.base_seed if args.base_seed is not None else PREFIX_BASE_SEED
        games = args.games if args.games is not None else MAIN_GAMES

    lexicon_path = args.lexicon or default_lexicon_path()
    default_out = AI_VAULT_ROOT / "experiments" / f"EX-036_reply_model_{args.stage}_{base_seed}_{games}games.json"
    json_out = args.json_out or default_out

    artifact = run_stage(args.stage, base_seed=base_seed, games=games, lexicon_path=lexicon_path, json_out=json_out)
    paired = artifact["paired"]
    mean = paired["mean_delta_spread"]
    ci = paired.get("delta_ci95")
    ci_str = f"{ci[0]:.2f} to {ci[1]:.2f}" if ci else "na"
    print(f"{EX_ID} {args.stage}: paired mean delta_spread={mean:.2f} (95% CI {ci_str})")
    print(f"treatment vs heuristic mean spread: {artifact['treatment']['summary']['mean_spread']:.2f}")
    print(f"control vs heuristic mean spread: {artifact['control']['summary']['mean_spread']:.2f}")
    print(f"wall={artifact['combined_wall_seconds']:.1f}s backend={artifact.get('movegen_backend')}")
    print(f"artifact={json_out}")
    if args.stage == "prefix":
        if artifact["prefix_pass"]:
            print(f"PREFIX GATE PASS (≥ {PREFIX_GATE_DELTA})")
        else:
            print(f"PREFIX GATE FAIL (< {PREFIX_GATE_DELTA}); do not run main per prereg")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
