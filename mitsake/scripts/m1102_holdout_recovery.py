"""Recover M1102-HO1 summaries from frozen completed progress, without new worlds."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M1102_holdout_recovery_freeze.json"
RESULT = EXP / "M1102_holdout_recovered_result.json"
SUMMARY = EXP / "M1102_holdout_recovered_counterfactual.json"
STOP = EXP / "M1102_holdout_recovery_stop.json"
PROGRESS = EXP / "M1102_holdout_counterfactual_progress.jsonl"
DECISIONS = EXP / "M1102_holdout_decisions.jsonl"
LABELS = EXP / "M1102_holdout_labels_sealed.jsonl"
POSITIONS = EXP / "M1102_holdout_positions_frozen.json"
MODEL = EXP / "M1102_outcome_model.pt"
LINEAR = EXP / "M1102_linear_baseline.pt"
ANALYSIS_FREEZE = EXP / "M1102_holdout_analysis_freeze.json"
ANALYSIS_STOP = EXP / "M1102_holdout_analysis_stop.json"
EVALUATOR = ROOT / "scripts" / "m1102_counterfactual_eval.py"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.moves import notation
from scrabble_engine.native_bridge import _ensure_trie
from scripts.m1102_counterfactual_eval import calibration, cluster_interval, score_position, sha, signature


def freeze() -> dict:
    if FREEZE.exists() or RESULT.exists() or SUMMARY.exists() or STOP.exists():
        raise FileExistsError("M1102 holdout recovery already frozen/attempted")
    inputs = {"progress": sha(PROGRESS), "decisions": sha(DECISIONS), "labels": sha(LABELS),
              "positions": sha(POSITIONS), "model": sha(MODEL), "linear": sha(LINEAR),
              "analysis_freeze": sha(ANALYSIS_FREEZE), "analysis_stop": sha(ANALYSIS_STOP),
              "evaluator": sha(EVALUATOR), "recovery_script": sha(Path(__file__))}
    rows = [json.loads(line) for line in PROGRESS.read_text(encoding="utf-8").splitlines()]
    pos = json.loads(POSITIONS.read_text(encoding="utf-8"))["positions"]
    if len(rows) != len(pos) * 16:
        raise RuntimeError(f"expected {len(pos) * 16} complete frozen rows, found {len(rows)}")
    result = {"experiment_id": "M1102-HO1", "status": "RECOVERY_FROZEN",
              "reason": "JSON encoder rejected NumPy bool after all paired world rows were written",
              "inputs": inputs, "positions": len(pos), "paired_worlds_per_position": 16,
              "no_world_replay": True, "no_model_or_gate_change": True}
    FREEZE.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result


def recover() -> dict:
    if RESULT.exists() or SUMMARY.exists() or STOP.exists():
        raise FileExistsError("M1102 recovery result already exists")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    paths = {"progress": PROGRESS, "decisions": DECISIONS, "labels": LABELS,
             "positions": POSITIONS, "model": MODEL, "linear": LINEAR,
             "analysis_freeze": ANALYSIS_FREEZE, "analysis_stop": ANALYSIS_STOP,
             "evaluator": EVALUATOR, "recovery_script": Path(__file__)}
    for name, path in paths.items():
        if sha(path) != frozen["inputs"][name]:
            raise RuntimeError(f"recovery frozen input changed: {name}")
    try:
        positions = json.loads(POSITIONS.read_text(encoding="utf-8"))["positions"]
        rows = [json.loads(line) for line in PROGRESS.read_text(encoding="utf-8").splitlines()]
        by_position = {p["position_id"]: [] for p in positions}
        for row in rows:
            if row["position_id"] not in by_position:
                raise RuntimeError("counterfactual row names an unregistered position")
            by_position[row["position_id"]].append(row)
        for position in positions:
            local = by_position[position["position_id"]]
            if len(local) != 16 or sorted(r["world_index"] for r in local) != list(range(16)):
                raise RuntimeError(f"incomplete paired worlds: {position['position_id']}")
        lexicon = get_cached_lexicon(default_lexicon_path())
        _ensure_trie(lexicon)
        model = torch.load(MODEL, map_location="cpu", weights_only=False)
        position_means, timings = [], []
        for position in positions:
            local = by_position[position["position_id"]]
            view = deserialize_view(position["public_view"], lexicon)
            champion, candidate, latency, _ = score_position(position, model, lexicon)
            timings.append(latency)
            if notation(view.board, champion) != local[0]["champion_action"] or \
                    notation(view.board, candidate) != local[0]["model_action"]:
                raise RuntimeError(f"reconstructed action mismatch: {position['position_id']}")
            position_means.append({"position_id": position["position_id"],
                                   "cluster_seed": position["cluster_seed"],
                                   "phase": position["phase"],
                                   "champion_action": local[0]["champion_action"],
                                   "model_action": local[0]["model_action"],
                                   "mean_wd_delta": float(np.mean([r["wd_delta"] for r in local])),
                                   "mean_spread_delta": float(np.mean([r["spread_delta"] for r in local]))})
        cf = {"positions": position_means,
              "mean_wd_delta": float(np.mean([p["mean_wd_delta"] for p in position_means])),
              "mean_spread_delta": float(np.mean([p["mean_spread_delta"] for p in position_means])),
              "position_cluster_bootstrap_ci95": cluster_interval([p["mean_wd_delta"] for p in position_means], 110212001),
              "phase_mean_wd_delta": {phase: float(np.mean([p["mean_wd_delta"] for p in position_means if p["phase"] == phase]))
                                      for phase in sorted({p["phase"] for p in position_means})},
              "action_change_positions": sum(p["champion_action"] != p["model_action"] for p in position_means),
              "feature_score_latency_ms": {"median": float(np.median(timings)),
                                           "p95": float(np.percentile(timings, 95)), "max": float(max(timings))},
              "paired_rollout_worlds_per_position": 16,
              "total_paired_worlds": len(position_means) * 16,
              "continued_from_frozen_progress_without_world_replay": True}
        calibration_result = calibration(DECISIONS, LABELS, "holdout", lexicon, 110302001)
        ci = calibration_result["nll_delta_cluster_bootstrap_ci95"]
        gates = {
            "mlp_nll_improves_cluster_ci_lower_positive": bool(calibration_result["linear_minus_mlp_nll"] > 0 and ci[0] > 0),
            "mlp_ece_at_most_0_10": bool(calibration_result["mlp_ece_10bin"] <= .10),
            "spread_mae_beats_frozen_linear_baseline": bool(calibration_result["calibrated_spread_mae"] < calibration_result["linear_spread_baseline_mae"]),
            "counterfactual_wd_mean_positive": bool(cf["mean_wd_delta"] > 0),
            "no_negative_phase_mean": bool(all(value >= 0 for value in cf["phase_mean_wd_delta"].values())),
        }
        result = {"experiment_id": "M1102-HO1", "status": "OUTCOME_SCREEN_PASS" if all(gates.values()) else "OUTCOME_SCREEN_FAILED",
                  "recovery_freeze_sha256": sha(FREEZE), "calibration": calibration_result,
                  "counterfactual": cf, "gates": gates,
                  "interpretation_limit": "Fresh development holdout only; not competitive strength or promotion evidence.",
                  "recovery_note": "Recovered deterministic summary from complete frozen rows after serialization-only defect; no additional worlds or tuning."}
        RESULT.write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
        SUMMARY.write_text(json.dumps(cf, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
        return result
    except Exception as exc:
        STOP.write_text(json.dumps({"experiment_id": "M1102-HO1", "status": "RECOVERY_INTEGRITY_STOP",
                                    "error_type": type(exc).__name__, "error": str(exc),
                                    "recovery_freeze_sha256": sha(FREEZE)},
                                   indent=2, sort_keys=True) + "\n", encoding="utf-8")
        raise


def main() -> None:
    fn = freeze if len(sys.argv) > 1 and sys.argv[1] == "--freeze" else recover
    print(json.dumps(fn(), sort_keys=True))


if __name__ == "__main__":
    main()
