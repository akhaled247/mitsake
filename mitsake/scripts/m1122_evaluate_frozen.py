"""Evaluate the frozen M1122 rack-aligned model on held-out games."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from m1122_leaf_model import features, infer, load_games


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--heldout", type=Path, required=True)
    p.add_argument("--model", type=Path, required=True)
    p.add_argument("--fit-result", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--bootstrap-seed", type=int, default=112220001)
    p.add_argument("--bootstrap-replicates", type=int, default=20000)
    a = p.parse_args()

    fit = json.loads(a.fit_result.read_text(encoding="utf-8"))
    model = json.loads(a.model.read_text(encoding="utf-8"))
    model_sha = hashlib.sha256(
        json.dumps(model, separators=(",", ":"), allow_nan=False).encode()
    ).hexdigest()
    if fit.get("status") != "model_frozen_validation_complete":
        raise ValueError("validation/model freeze record is missing")
    if fit.get("model_sha256") != model_sha:
        raise ValueError("frozen model hash does not match fit record")
    header, game_rows = None, []
    with a.heldout.open(encoding="utf-8") as f:
        header = json.loads(next(f))["header"]
    for h, game, row in load_games(a.heldout, "heldout"):
        if row.get("game_seed") is None or "rack" not in row:
            raise ValueError("heldout row missing seed or post-refill rack")
        row["game_seed"] = int(row["game_seed"])
        game_rows.append(row)
    train_prior = np.asarray(fit["validation_baseline"]["wdl_class_prior"], dtype=np.float64)
    train_mean = float(fit["validation_baseline"]["residual_constant"])
    grouped: dict[int, list[tuple[float, float, float, float]]] = {}
    labels_seen = np.zeros(3, dtype=np.int64)
    for row in game_rows:
        residual = float(row["residual"])
        label = {-1: 0, 0: 1, 1: 2}[int(row["wdl"])]
        pred, probs = infer(model, features(row))
        probs = np.asarray(probs, dtype=np.float64)
        labels_seen[label] += 1
        model_logloss = -np.log(max(float(probs[label]), 1e-8))
        baseline_logloss = -np.log(max(float(train_prior[label]), 1e-8))
        grouped.setdefault(row["game_seed"], []).append((
            abs(train_mean - residual) - abs(pred - residual),
            baseline_logloss - model_logloss,
            abs(train_mean - residual),
            baseline_logloss,
        ))
    seeds = sorted(grouped)
    if not seeds:
        raise ValueError("heldout dataset has no complete labeled rows")
    per_game = np.asarray([[np.mean([x[i] for x in grouped[s]]) for i in range(4)] for s in seeds])
    rng = np.random.default_rng(a.bootstrap_seed)
    samples = rng.integers(0, len(seeds), size=(a.bootstrap_replicates, len(seeds)))
    boot = per_game[samples].mean(axis=1)
    mae_gain, logloss_gain = per_game[:, 0].mean(), per_game[:, 1].mean()
    mae_base, logloss_base = per_game[:, 2].mean(), per_game[:, 3].mean()
    mae_ci = np.quantile(boot[:, 0], [0.025, 0.975]).tolist()
    logloss_ci = np.quantile(boot[:, 1], [0.025, 0.975]).tolist()
    result = {
        "experiment": "M1122", "status": "heldout_evaluated",
        "feature_version": model["feature_version"], "seed_start": min(seeds),
        "seed_end": max(seeds), "games": len(seeds), "rows": len(game_rows),
        "source_header": header, "model_sha256": model_sha,
        "heldout_sha256": sha(a.heldout), "fit_result_sha256": sha(a.fit_result),
        "bootstrap_seed": a.bootstrap_seed, "bootstrap_replicates": a.bootstrap_replicates,
        "residual_mae_model": mae_base - mae_gain,
        "residual_mae_baseline": mae_base,
        "residual_mae_relative_improvement": mae_gain / mae_base if mae_base else None,
        "residual_mae_improvement_ci95": mae_ci,
        "wdl_logloss_model": logloss_base - logloss_gain,
        "wdl_logloss_baseline": logloss_base,
        "wdl_logloss_relative_improvement": logloss_gain / logloss_base if logloss_base else None,
        "wdl_logloss_improvement_ci95": logloss_ci,
        "wdl_class_counts_loss_draw_win": labels_seen.tolist(),
        "gate_pass": bool(
            mae_gain / mae_base >= 0.05 and logloss_gain / logloss_base >= 0.05
            and mae_ci[0] > 0 and logloss_ci[0] > 0
        ) if mae_base and logloss_base else False,
    }
    with a.output.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write("\n")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
