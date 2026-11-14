"""Validate and summarize the frozen M515 paired exploratory screen."""

from __future__ import annotations

import json
import statistics
from pathlib import Path

from scipy import stats


def _read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _turns(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def _mean_ci(values: list[float]) -> tuple[float, float, float]:
    mean = statistics.mean(values)
    if len(values) < 2:
        return mean, mean, mean
    half = stats.t.ppf(0.975, len(values) - 1) * stats.sem(values)
    return mean, mean - half, mean + half


def analyze(experiment_dir: Path) -> dict:
    control = _read(experiment_dir / "M-515_control.json")
    treatment = _read(experiment_dir / "M-515_treatment.json")
    supervisor = _read(experiment_dir / "M-515_supervisor.json")
    expected_seeds = list(range(20269613, 20269633))
    assert supervisor["status"] == "COMPLETE"
    assert len(control["games_detail"]) == len(treatment["games_detail"]) == 20
    assert control["opponent_bot"] == treatment["opponent_bot"] == "macondo-simming"
    assert control["macondo_bot_code"] == treatment["macondo_bot_code"] == "SIMMING_BOT"
    assert control["search_depth2_inner_eval"] == "score"
    assert treatment["search_depth2_inner_eval"] == "counter_search_expected4"
    for key in (
        "search_rollout_depth_ms_cap", "search_total_decision_deadline_ms",
        "search_decision_deadline_reserve_ms", "search_rollout_depth",
        "search_exact_endgame_tile_threshold", "search_candidate_pool",
        "search_reply_eval", "search_rollout_utility", "search_opponent_rack_model",
    ):
        assert control[key] == treatment[key], (key, control[key], treatment[key])

    def games_by_seed(panel: dict) -> dict[int, dict]:
        result = {int(row["seed"]): row for row in panel["games_detail"]}
        assert sorted(result) == expected_seeds
        assert all(not row["truncated"] and row["end_reason"] == "playout" for row in result.values())
        return result

    cg, tg = games_by_seed(control), games_by_seed(treatment)
    assert all(cg[s]["agent_a_starts"] == tg[s]["agent_a_starts"] for s in expected_seeds)
    differences = [float(tg[s]["spread_search"]) - float(cg[s]["spread_search"]) for s in expected_seeds]
    paired_mean, paired_lo, paired_hi = _mean_ci(differences)

    arm_data = {}
    for name, panel in (("control", control), ("treatment", treatment)):
        spreads = [float(row["spread_search"]) for row in panel["games_detail"]]
        mean, lo, hi = _mean_ci(spreads)
        turns = _turns(experiment_dir / f"M-515_{name}.jsonl")
        search_ms = [float(row["decision_elapsed_ms"]) for row in turns if row["agent_id"] == "search"]
        bot_ms = [float(row["decision_elapsed_ms"]) for row in turns if row["agent_id"] == "macondo-simming"]
        assert sorted({int(row["seed"]) for row in turns}) == expected_seeds
        assert sum(bool(row["game_over"]) for row in turns) == 20
        arm_data[name] = {
            "spreads_by_seed": {str(s): int(games_by_seed(panel)[s]["spread_search"]) for s in expected_seeds},
            "mean_spread": mean,
            "spread_ci95_t": [lo, hi],
            "wins_draws_losses": [int(panel["wins"]), int(panel["draws"]), int(panel["losses"])],
            "score_rate": float(panel["score_rate"]),
            "completed_games": len(panel["games_detail"]),
            "truncated_games": int(panel["truncated_games"]),
            "search_turns": len(search_ms),
            "search_decision_median_ms": statistics.median(search_ms),
            "search_decision_max_ms": max(search_ms),
            "macondo_decision_median_ms": statistics.median(bot_ms),
            "macondo_decision_max_ms": max(bot_ms),
            "depth2_full_trials": int(panel["search_diagnostics"]["depth2_trials_full_total"]),
            "depth2_fallback_trials": int(panel["search_diagnostics"]["depth2_trials_fallback_depth1_total"]),
            "depth2_cap_hits": int(panel["search_diagnostics"]["depth2_cap_hits_total"]),
            "search_decision_deadline_overruns": int(panel["search_diagnostics"]["decision_deadline_overrun_count"]),
            "total_wall_seconds": float(panel["total_wall_seconds"]),
            "panel_wall_seconds": float(panel["total_wall_seconds"]),
        }

    confirmed = paired_mean > 0 and paired_lo > 0
    return {
        "experiment_id": "M-515",
        "status": "EXPLORATION_CONFIRMATION_SUPPORTED" if confirmed else "EXPLORATION_CONFIRMATION_NOT_CONFIRMED",
        "interpretation": "Fresh independent cohort met the preregistered paired CI confirmation rule." if confirmed else "Fresh independent cohort did not meet the preregistered positive-mean and CI-lower-bound confirmation rule.",
        "seeds": expected_seeds,
        "paired_spread_differences_treatment_minus_control": differences,
        "paired_mean_difference": paired_mean,
        "paired_spread_difference_ci95_t": [paired_lo, paired_hi],
        "paired_positive_count": sum(x > 0 for x in differences),
        "paired_negative_count": sum(x < 0 for x in differences),
        "paired_tie_count": sum(x == 0 for x in differences),
        "arms": arm_data,
        "combined_supervisor_wall_seconds": float(supervisor["elapsed_seconds"]),
        "macondo_context_seconds": float(supervisor["macondo_decision_timeout_seconds"]),
        "macondo_sim_threads": int(supervisor["macondo_sim_threads"]),
    }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--experiment-dir", type=Path, default=Path(__file__).resolve().parents[2] / "ai-vault-scrabble" / "AI_Vault" / "experiments")
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()
    result = analyze(args.experiment_dir.resolve())
    output = args.output or args.experiment_dir / "M-515_paired_analysis.json"
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))




