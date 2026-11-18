"""One-shot game-clustered analysis for the frozen M657 test inference."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np


def analyze(evaluation_path: Path, output_path: Path):
    raw = json.loads(evaluation_path.read_text(encoding="utf-8"))
    if raw.get("status") != "TEST_SCORED_ONCE":
        raise ValueError("refusing to analyze an incomplete or unscored test run")
    arms = raw["per_arm_seed_game_metrics"]
    seeds = ("65701", "65702", "65703")
    game_sets = [set(arms[arm][seed]) for arm in ("value_only", "spatial") for seed in seeds]
    if not game_sets or any(x != game_sets[0] for x in game_sets[1:]):
        raise ValueError("arm/model-seed test game groups do not match")
    games = sorted(game_sets[0])
    if len(games) < 250:
        raise ValueError(f"test game minimum failed: {len(games)} < 250")
    control, treatment, deltas = [], [], []
    for game in games:
        c = float(np.mean([arms["value_only"][seed][game]["brier"] for seed in seeds]))
        t = float(np.mean([arms["spatial"][seed][game]["brier"] for seed in seeds]))
        control.append(c)
        treatment.append(t)
        deltas.append(t - c)
    control = np.asarray(control, dtype=np.float64)
    treatment = np.asarray(treatment, dtype=np.float64)
    deltas = np.asarray(deltas, dtype=np.float64)
    rng = np.random.default_rng(65750001)
    bootstrap = np.empty(20_000, dtype=np.float64)
    for i in range(len(bootstrap)):
        idx = rng.integers(0, len(deltas), size=len(deltas))
        bootstrap[i] = deltas[idx].mean()
    ci = np.percentile(bootstrap, [2.5, 97.5]).tolist()
    mean_delta = float(deltas.mean())
    result = {
        "experiment_id": "M-657",
        "status": "ANALYZED_ONCE",
        "test_games": len(games),
        "test_positions": raw["test_positions"],
        "primary": {
            "control_game_weighted_brier": float(control.mean()),
            "spatial_game_weighted_brier": float(treatment.mean()),
            "spatial_minus_control": mean_delta,
            "game_cluster_bootstrap_95_ci": ci,
            "bootstrap_replicates": len(bootstrap),
            "bootstrap_seed": 65750001,
            "advancement_gate": "mean <= -0.0020 and CI upper < 0",
            "advancement_pass": mean_delta <= -0.0020 and ci[1] < 0,
        },
        "secondary": {
            "control_game_weighted_log_loss": float(np.mean([
                np.mean([arms["value_only"][seed][game]["log_loss"] for seed in seeds]) for game in games
            ])),
            "spatial_game_weighted_log_loss": float(np.mean([
                np.mean([arms["spatial"][seed][game]["log_loss"] for seed in seeds]) for game in games
            ])),
            "paired_game_brier_differences": {game: float(deltas[i]) for i, game in enumerate(games)},
        },
        "interpretation": "Predictive mechanism result only; not playing strength or promotion evidence.",
        "evaluation_sha256": __import__("hashlib").sha256(evaluation_path.read_bytes()).hexdigest(),
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evaluation", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(analyze(args.evaluation.resolve(), args.output.resolve()), sort_keys=True))


if __name__ == "__main__":
    main()
