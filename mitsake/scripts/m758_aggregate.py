"""Build the fixed descriptive M758 summary; no strength inference is valid."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT.parent / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-758_data"
CELLS = (
    ("uniform8_parallel", 20297196),
    ("paired8_parallel", 20297196),
    ("paired8_parallel", 20297197),
    ("uniform8_parallel", 20297197),
)


def read_cell(arm: str, seed: int) -> dict[str, object]:
    folder = DATA / arm / str(seed)
    panel = json.loads((folder / "panel.json").read_text(encoding="utf-8"))
    process = json.loads((folder / "process_record.json").read_text(encoding="utf-8"))
    diagnostics = panel["search_diagnostics"]
    spreads = [int(game["spread_search"]) for game in panel["games_detail"]]
    return {
        "arm": arm,
        "seed": seed,
        "game_spreads": spreads,
        "mean_spread": sum(spreads) / len(spreads),
        "wins": int(panel["wins"]),
        "draws": int(panel["draws"]),
        "losses": int(panel["losses"]),
        "search_decisions": int(diagnostics["search_decisions_total"]),
        "depth2_full_evaluations": int(diagnostics["depth2_trials_full_total"]),
        "depth2_fallback_evaluations": int(diagnostics["depth2_trials_fallback_depth1_total"]),
        "cap_hits": int(diagnostics["depth2_cap_hits_total"]),
        "decision_wall_ms": float(diagnostics["full_decision_wall_ms_total"]),
        "mitsake_cpu_seconds": float(process["collector_process_cpu_seconds"]),
        "macondo_cpu_seconds": float(process["macondo_helper_process_cpu_seconds"]),
        "cluster_wall_seconds": float(process["cluster_wall_seconds"]),
    }


def main() -> None:
    cells = [read_cell(*cell) for cell in CELLS]
    by_key = {(row["arm"], row["seed"]): row for row in cells}
    paired = []
    for seed in (20297196, 20297197):
        control = by_key[("uniform8_parallel", seed)]
        treatment = by_key[("paired8_parallel", seed)]
        paired.append({
            "seed": seed,
            "control_mean_spread": control["mean_spread"],
            "treatment_mean_spread": treatment["mean_spread"],
            "descriptive_treatment_minus_control": treatment["mean_spread"] - control["mean_spread"],
            "control_full_evaluations": control["depth2_full_evaluations"],
            "treatment_full_evaluations": treatment["depth2_full_evaluations"],
            "treatment_evaluation_fraction": treatment["depth2_full_evaluations"] / control["depth2_full_evaluations"],
        })
    result = {
        "experiment_id": "M-758",
        "status": "INVALID_COMPUTE_MATCH; DESCRIPTIVE_ONLY",
        "strength_inference_valid": False,
        "invalidity": "Control evaluated the dynamic equity_score_union root set, which exceeded 12 roots on many decisions. Treatment ran only when exactly 12 roots were present and otherwise failed closed. Thus root support and total evaluations differed.",
        "cells": cells,
        "paired_seed_descriptives": paired,
        "pooled_descriptive_spread_delta": sum(row["descriptive_treatment_minus_control"] for row in paired) / len(paired),
        "confidence_interval": None,
        "promotion_authorized": False,
    }
    out = DATA.parent / "M-758_aggregate.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"path": str(out), "status": result["status"], "paired_seed_descriptives": paired}, indent=2))


if __name__ == "__main__":
    main()
