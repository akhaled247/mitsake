"""Create the frozen descriptive M760 summary after integrity passes."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT.parent / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-760_data"
CELLS = (
    *[(arm, seed) for seed in range(20297200, 20297208) for arm in ("uniform_fixed12", "paired_fixed12")],
)


def read_cell(arm: str, seed: int) -> dict[str, object]:
    folder = DATA / arm / str(seed)
    panel = json.loads((folder / "panel.json").read_text(encoding="utf-8"))
    process = json.loads((folder / "process_record.json").read_text(encoding="utf-8"))
    diag = panel["search_diagnostics"]
    spreads = [int(game["spread_search"]) for game in panel["games_detail"]]
    audit = json.loads((ROOT.parent / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-760_integrity_audit.json").read_text(encoding="utf-8"))
    audited = next(cell for cell in audit["cells"] if cell["arm"] == arm and cell["seed"] == seed)
    return {
        "arm": arm,
        "seed": seed,
        "game_spreads": spreads,
        "mean_spread": sum(spreads) / len(spreads),
        "wins": int(panel["wins"]),
        "draws": int(panel["draws"]),
        "losses": int(panel["losses"]),
        "search_decisions": int(diag["search_decisions_total"]),
        "active_allocation_decisions": int(audited["active_decisions"]),
        "inactive_allocation_decisions": int(audited["inactive_decisions"]),
        "depth2_full_evaluations": int(diag["depth2_trials_full_total"]),
        "depth2_fallback_evaluations": int(diag["depth2_trials_fallback_depth1_total"]),
        "cap_hits": int(diag["depth2_cap_hits_total"]),
        "worker_jobs_by_worker": list(diag["parallel_worker_jobs_total"]),
        "decision_wall_ms": float(diag["full_decision_wall_ms_total"]),
        "mitsake_cpu_seconds": float(process["collector_process_cpu_seconds"]),
        "macondo_cpu_seconds": float(process["macondo_helper_process_cpu_seconds"]),
        "cluster_wall_seconds": float(process["cluster_wall_seconds"]),
        "integrity_pass": bool(audited["pass"]),
    }


def main() -> None:
    cells = [read_cell(*cell) for cell in CELLS]
    by_key = {(row["arm"], row["seed"]): row for row in cells}
    paired = []
    for seed in range(20297200, 20297208):
        control = by_key[("uniform_fixed12", seed)]
        treatment = by_key[("paired_fixed12", seed)]
        paired.append({
            "seed": seed,
            "control_mean_spread": control["mean_spread"],
            "treatment_mean_spread": treatment["mean_spread"],
            "descriptive_treatment_minus_control": treatment["mean_spread"] - control["mean_spread"],
            "control_active_decisions": control["active_allocation_decisions"],
            "treatment_active_decisions": treatment["active_allocation_decisions"],
            "control_full_evaluations": control["depth2_full_evaluations"],
            "treatment_full_evaluations": treatment["depth2_full_evaluations"],
        })
    result = {
        "experiment_id": "M-760",
        "status": "INTEGRITY_PASS; EIGHT_CLUSTER_DEVELOPMENT_REPLICATION",
        "strength_inference_valid": False,
        "cells": cells,
        "paired_seed_descriptives": paired,
        "pooled_descriptive_spread_delta": sum(row["descriptive_treatment_minus_control"] for row in paired) / len(paired),
        "cluster_delta_sample_sd": __import__("statistics").stdev(row["descriptive_treatment_minus_control"] for row in paired),
        "cluster_delta_t_interval_95_descriptive": [
            (lambda m, s: [m - 2.364624251 * s / (len(paired) ** 0.5), m + 2.364624251 * s / (len(paired) ** 0.5)])(
                sum(row["descriptive_treatment_minus_control"] for row in paired) / len(paired),
                __import__("statistics").stdev(row["descriptive_treatment_minus_control"] for row in paired)
            )
        ][0],
        "promotion_authorized": False,
        "interpretation": "The two clusters are descriptive and are development evidence only and do not authorize promotion. The interval is descriptive, not a confirmatory gate. Budget is matched per active decision; total evaluation counts can differ after game trajectories diverge.",
    }
    out = DATA.parent / "M-760_aggregate.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"path": str(out), "status": result["status"], "paired_seed_descriptives": paired}, indent=2))


if __name__ == "__main__":
    main()
