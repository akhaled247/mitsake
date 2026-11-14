"""Validate and analyze the frozen M517 paired exploratory screen."""

from __future__ import annotations

import json
import statistics
from pathlib import Path

from scipy import stats


def _read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _turns(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def analyze(experiment_dir: Path) -> dict:
    control = _read(experiment_dir / "M-517_control.json")
    treatment = _read(experiment_dir / "M-517_treatment.json")
    supervisor = _read(experiment_dir / "M-517_supervisor.json")
    seeds = list(range(20269633, 20269638))
    assert supervisor["status"] == "COMPLETE"
    assert len(control["games_detail"]) == len(treatment["games_detail"]) == 5
    assert control["opponent_bot"] == treatment["opponent_bot"] == "macondo-simming"
    assert control["macondo_bot_code"] == treatment["macondo_bot_code"] == "SIMMING_BOT"
    assert control["search_depth2_inner_eval"] == "score"
    assert treatment["search_depth2_inner_eval"] == "counter_search_racing"
    for key in (
        "search_rollout_depth_ms_cap", "search_total_decision_deadline_ms",
        "search_decision_deadline_reserve_ms", "search_rollout_depth",
        "search_exact_endgame_tile_threshold", "search_candidate_pool",
        "search_reply_eval", "search_rollout_utility", "search_opponent_rack_model",
    ):
        assert control[key] == treatment[key], (key, control[key], treatment[key])

    def by_seed(panel: dict) -> dict[int, dict]:
        games = {int(row["seed"]): row for row in panel["games_detail"]}
        assert sorted(games) == seeds
        assert all(not row["truncated"] and row["end_reason"] == "playout" for row in games.values())
        return games

    cg, tg = by_seed(control), by_seed(treatment)
    assert all(cg[s]["agent_a_starts"] == tg[s]["agent_a_starts"] for s in seeds)
    differences = [float(tg[s]["spread_search"]) - float(cg[s]["spread_search"]) for s in seeds]
    mean = statistics.mean(differences)
    half = stats.t.ppf(0.975, 4) * stats.sem(differences)
    arms = {}
    overrun_total = 0
    for name, panel in (("control", control), ("treatment", treatment)):
        turns = _turns(experiment_dir / f"M-517_{name}.jsonl")
        search_ms = [float(row["decision_elapsed_ms"]) for row in turns if row["agent_id"] == "search"]
        bot_ms = [float(row["decision_elapsed_ms"]) for row in turns if row["agent_id"] == "macondo-simming"]
        assert sorted({int(row["seed"]) for row in turns}) == seeds
        assert sum(bool(row["game_over"]) for row in turns) == 5
        overrun = int(panel["search_diagnostics"]["decision_deadline_overrun_count"])
        overrun_total += overrun
        spreads = [float(row["spread_search"]) for row in panel["games_detail"]]
        arms[name] = {
            "mean_spread": statistics.mean(spreads),
            "wins_draws_losses": [int(panel["wins"]), int(panel["draws"]), int(panel["losses"])],
            "search_decision_median_ms": statistics.median(search_ms),
            "search_decision_max_ms": max(search_ms),
            "macondo_decision_median_ms": statistics.median(bot_ms),
            "depth2_full_trials": int(panel["search_diagnostics"]["depth2_trials_full_total"]),
            "depth2_cap_hits": int(panel["search_diagnostics"]["depth2_cap_hits_total"]),
            "decision_deadline_overruns": overrun,
            "truncated_games": int(panel["truncated_games"]),
        }
    valid = overrun_total == 0 and all(x["truncated_games"] == 0 for x in arms.values())
    positive_screen = valid and mean > 0
    return {
        "experiment_id": "M-517",
        "status": "VALID_SCREEN_POSITIVE_CONFIRMATION_AUTHORIZED" if positive_screen else (
            "VALID_SCREEN_NOT_POSITIVE" if valid else "INVALID_SCREEN_INTEGRITY_FAILURE"
        ),
        "interpretation": "Exploration screen only; no strength or promotion claim.",
        "seeds": seeds,
        "paired_spread_differences_treatment_minus_control": differences,
        "paired_mean_difference": mean,
        "paired_t95_df4": [mean - half, mean + half],
        "paired_signs": [sum(x > 0 for x in differences), sum(x < 0 for x in differences), sum(x == 0 for x in differences)],
        "integrity_valid": valid,
        "arms": arms,
        "combined_wall_seconds": float(supervisor["elapsed_seconds"]),
    }


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--experiment-dir", type=Path, default=Path(__file__).resolve().parents[2] / "ai-vault-scrabble" / "AI_Vault" / "experiments")
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()
    result = analyze(args.experiment_dir.resolve())
    output = args.output or args.experiment_dir / "M-517_paired_analysis.json"
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
