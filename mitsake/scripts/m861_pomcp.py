"""M861 runner and independent exact Bayesian finite-tree oracle."""
from __future__ import annotations

import json
import statistics
import sys
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MITSake = ROOT / "mitsake"
if str(MITSake) not in sys.path:
    sys.path.insert(0, str(MITSake))

from scrabble_engine.m861_pomcp import HistoryTreePlanner, SAFE, SAMPLE, channel

SEEDS = tuple(range(8612001, 8612017))
SCENARIOS = ("noisy", "perfect", "null")
TRAJECTORIES = 20_000


def exact_channel(scenario: str) -> dict[int, dict[str, F]]:
    """Frozen rational observation law, specified without treatment imports."""
    if scenario == "noisy":
        symbols = ("A", "B", "C")
        return {state: {obs: F(4, 5) if symbols[state] == obs else F(1, 10)
                        for obs in symbols} for state in range(3)}
    elif scenario == "perfect":
        return {state: {str(state): F(1)} for state in range(3)}
    elif scenario == "null":
        return {state: {obs: F(1, 3) for obs in ("A", "B", "C")}
                for state in range(3)}
    raise ValueError(scenario)


def exact_values(scenario: str) -> dict:
    """Enumerate physical hidden states and observations, independent of planner code."""
    prior = F(1, 3)
    likelihoods = exact_channel(scenario)
    if any(sum(row.values(), F()) != 1 for row in likelihoods.values()):
        raise AssertionError("independent oracle channel row failed normalization")
    observations = sorted({observation for row in likelihoods.values() for observation in row})
    sample_gross = F()
    for observation in observations:
        guess_values = [sum(
            prior * likelihoods[state].get(observation, F()) * int(guess == state)
            for state in range(3)
        ) for guess in range(3)]
        sample_gross += max(guess_values)
    sample_value = sample_gross - F(1, 10)
    safe_value = F(18, 25)
    return {
        "safe_value": safe_value,
        "sample_value": sample_value,
        "optimal_action": SAFE if safe_value >= sample_value else SAMPLE,
        "observation_count": len(observations),
    }


def run() -> dict:
    exact = {scenario: exact_values(scenario) for scenario in SCENARIOS}
    channel_agreement = all(
        all(set(channel(scenario)[state]) == set(exact_channel(scenario)[state])
            and all(abs(channel(scenario)[state][obs]
                        - float(exact_channel(scenario)[state][obs])) <= 1e-15
                    for obs in exact_channel(scenario)[state])
            for state in range(3))
        for scenario in SCENARIOS
    )
    results = []
    for scenario in SCENARIOS:
        arms = {"pomcp_history": [], "determinization_hidden_key": []}
        for seed in SEEDS:
            for label, leak in (("pomcp_history", False), ("determinization_hidden_key", True)):
                planner = HistoryTreePlanner(seed, leaks_hidden_state=leak)
                planner.run(channel(scenario), TRAJECTORIES)
                arms[label].append({
                    "seed": seed,
                    "selected_action": planner.selected_action(),
                    "root_means": {action: planner.root[action].mean for action in (SAFE, SAMPLE)},
                    "root_visits": {action: planner.root[action].visits for action in (SAFE, SAMPLE)},
                    "child_visits": {repr(key): sum(a.visits for a in node.values())
                                     for key, node in planner.child.items()},
                    "hidden_state_key_count": len(planner.hidden_state_keys),
                    "history_key_count": len(planner.history_keys()),
                })
        expected = exact[scenario]["optimal_action"]
        treatment_correct = sum(row["selected_action"] == expected for row in arms["pomcp_history"])
        control_expected = SAMPLE
        control_correct = sum(row["selected_action"] == control_expected
                              for row in arms["determinization_hidden_key"])
        results.append({
            "scenario": scenario,
            "exact_oracle": {k: str(v) if isinstance(v, F) else v for k, v in exact[scenario].items()},
            "treatment_correct_actions": treatment_correct,
            "control_expected_action": control_expected,
            "control_expected_action_count": control_correct,
            "treatment_mean_safe": statistics.fmean(row["root_means"][SAFE] for row in arms["pomcp_history"]),
            "treatment_mean_sample": statistics.fmean(row["root_means"][SAMPLE] for row in arms["pomcp_history"]),
            "treatment": arms["pomcp_history"],
            "control": arms["determinization_hidden_key"],
        })
    gates = {
        "exact_oracle_noisy_safe_072_vs_070": exact["noisy"]["optimal_action"] == SAFE
            and exact["noisy"]["safe_value"] == F(18, 25)
            and exact["noisy"]["sample_value"] == F(7, 10),
        "exact_oracle_perfect_sample_090": exact["perfect"]["optimal_action"] == SAMPLE
            and exact["perfect"]["sample_value"] == F(9, 10),
        "exact_oracle_null_safe_072_vs_7_30": exact["null"]["optimal_action"] == SAFE
            and exact["null"]["sample_value"] == F(7, 30),
        "treatment_channels_match_independent_rational_spec": channel_agreement,
        "pomcp_correct_at_least_14_of_16_each_scenario": all(
            row["treatment_correct_actions"] >= 14 for row in results
        ),
        "noisy_leaked_hidden_control_selects_sample_at_least_14":
            next(row for row in results if row["scenario"] == "noisy")["control_expected_action_count"] >= 14,
        "treatment_never_keys_hidden_state": all(
            trial["hidden_state_key_count"] == 0
            for row in results for trial in row["treatment"]
        ),
    }
    return {
        "experiment_id": "M-861",
        "status": "PASS" if all(gates.values()) else "FAIL",
        "classification": "TIER1_SYNTHETIC_BELIEF_PLANNING_ONLY",
        "trajectories_per_arm_scenario_seed": TRAJECTORIES,
        "seed_count": len(SEEDS),
        "gates": gates,
        "scenarios": results,
        "scrabble_strength_evidence": False,
        "production_change": False,
    }


if __name__ == "__main__":
    result = run()
    print(json.dumps(result, indent=2))
    if result["status"] != "PASS":
        raise SystemExit(2)
