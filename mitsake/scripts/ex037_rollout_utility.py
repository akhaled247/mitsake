"""EX-037: paired champion legacy vs equity_minus_reply_score rollout."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.lexicon import default_lexicon_path
from scrabble_engine.match_eval import play_series_recorded
from scripts.ex036_reply_model import PREFIX_GATE_DELTA, paired_delta_summary, game_seeds

EX_ID = "EX-037"
PREFIX_BASE_SEED = 20261651
PREFIX_GAMES = 10

CHAMPION_KWARGS = {
    "candidates": 6,
    "trials": 4,
    "search_exact_endgame": True,
    "search_reply_eval": "max_score",
    "search_rollout_depth": 1,
    "search_pair_trial_samples": False,
    "search_isolated_trial_sampling": False,
}


def _run_arm(base_seed: int, games: int, lexicon_path: str, rollout_utility: str) -> dict:
    return play_series_recorded(
        lexicon_path,
        "search",
        "heuristic",
        games,
        base_seed,
        search_rollout_utility=rollout_utility,
        **CHAMPION_KWARGS,
    )


def run_stage(stage: str, base_seed: int, games: int, lexicon_path: str, json_out: Path | None) -> dict:
    started = time.perf_counter()
    control = _run_arm(base_seed, games, lexicon_path, "legacy")
    treatment = _run_arm(base_seed, games, lexicon_path, "equity_minus_reply_score")
    paired = paired_delta_summary(control, treatment)
    wall = time.perf_counter() - started
    prefix_pass = paired["mean_delta_spread"] >= PREFIX_GATE_DELTA if stage == "prefix" else None
    artifact = {
        "experiment_id": EX_ID,
        "stage": stage,
        "base_seed": base_seed,
        "games": games,
        "game_seeds": game_seeds(base_seed, games),
        "control": {"rollout_utility": "legacy", "summary": _summary(control), "total_wall_seconds": control["total_wall_seconds"]},
        "treatment": {
            "rollout_utility": "equity_minus_reply_score",
            "summary": _summary(treatment),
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


def _summary(report: dict) -> dict:
    keys = ("mean_spread", "spread_ci95", "wins", "draws", "losses", "score_rate")
    return {k: report[k] for k in keys}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="EX-037 rollout utility paired experiment")
    parser.add_argument("--stage", choices=("prefix", "main"), default="prefix")
    parser.add_argument("--base-seed", type=int, default=PREFIX_BASE_SEED)
    parser.add_argument("--games", type=int, default=None)
    parser.add_argument("--json-out", type=Path, default=None)
    parser.add_argument("--lexicon", type=str, default="")
    args = parser.parse_args(argv)
    games = args.games or (PREFIX_GAMES if args.stage == "prefix" else 40)
    lexicon_path = args.lexicon or default_lexicon_path()
    json_out = args.json_out or AI_VAULT_ROOT / "experiments" / f"EX-037_rollout_{args.stage}_{args.base_seed}_{games}games.json"
    artifact = run_stage(args.stage, args.base_seed, games, lexicon_path, json_out)
    print(
        f"{EX_ID} {args.stage}: paired mean delta_spread={artifact['paired']['mean_delta_spread']:.2f} "
        f"prefix_pass={artifact['prefix_pass']}"
    )
    print(f"artifact={json_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
