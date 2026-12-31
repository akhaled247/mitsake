"""M-1 panel post-mortem extractor.

Reads raw early-rack-board panel summary.json artifacts (gated Tier-2
panels preserved in the repo under docs/research/discovery and dev panels
in the local temp panel dirs) and emits one JSON record per panel with
MP/spread deltas, CIs, cluster SDs, observed MDEs (2.80*SD/sqrt(n_pairs),
whitepaper Sec. 7.2 formula), control/candidate means, activation and
clock fields when present, chunk counts, and missing-key notes.
No network, no engine execution.
"""
from __future__ import annotations

import glob
import json
import math
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
import os
TEMP = Path(os.environ.get("M1_PANEL_TEMP_ROOT", "")) if os.environ.get("M1_PANEL_TEMP_ROOT") else None
OUT = ROOT / "docs" / "research" / "architecture" / "M1_PANEL_POSTMORTEM.json"

# The 18-failure set: exactly the tree tier==2 fail nodes at HEAD -
# 11 gated 160-cluster Tier-2 panels + E01/E02/E03/O02/E04/S02/G01.
# (An earlier partial G01 summary at g01_geometry_160, 20 pairs, is the
# same G01 effort and is NOT counted separately; see report missingness.)
# Provenance dirs are the temp panel dirs; repo copies exist for gated panels.
GATED = [
    "a101_panel_full", "a102_panel_full", "a104_panel_full",
    "a105_panel_full", "a106_panel_full", "a107_panel_full",
    "a133_panel_full", "a141_panel_full", "value104_panel",
    "recovery111_panel", "value109_panel",
]
DEV = [
    "early_rack_board_panel_40", "early_same_rack_panel_64",
    "learned_guard_panel_40", "o02_counter_exposure_160",
    "e04_bingo_access_160", "s02_mlmc_160", "g01_panel_1009000001",
]
NODE_OF = {
    "a101_panel_full": "A101", "a102_panel_full": "A102",
    "a104_panel_full": "A104", "a105_panel_full": "A105",
    "a106_panel_full": "A106", "a107_panel_full": "A107",
    "a133_panel_full": "A133", "a141_panel_full": "A141",
    "value104_panel": "VALUE-104", "recovery111_panel": "RECOVERY-111",
    "value109_panel": "VALUE-109",
    "e04_bingo_access_160": "E04",
    "g01_panel_1009000001": "G01",
    "o02_counter_exposure_160": "O02",
    "s02_mlmc_160": "S02",
    "early_same_rack_panel_64": "E02",
    "learned_guard_panel_40": "E03",
    "early_rack_board_panel_40": "E01",
}
REPO_COPIES = {
    "E01": "docs/research/discovery/EARLY_RACK_BOARD_TRAJECTORY_40_2026-12-28.json",
    "E02": "docs/research/discovery/EARLY_SAME_RACK_CORRECTION_64_2026-12-28.json",
    "E03": "docs/research/discovery/E03_LEARNED_GUARD_PANEL_40_2026-12-28.json",
    "O02": "docs/research/discovery/O02_COUNTER_EXPOSURE_PARTIAL_60_2026-12-28.json",
    "E04": "docs/research/discovery/E04_BINGO_ACCESS_PANEL_160_2026-12-28.json",
    "S02": "docs/research/discovery/S02_MLMC_TURN_PAIR_PANEL_160_2026-12-28.json",
    "G01": "docs/research/discovery/G01_PANEL_SUMMARY_2026-12-28.json",
    "A101": "docs/research/discovery/A101_FULL_PANEL_RESULTS_2026-12-28.json",
    "A102": "docs/research/discovery/A102_FULL_PANEL_RESULTS_2026-12-29.json",
    "A104": "docs/research/discovery/A104_FULL_PANEL_RESULTS_2026-12-29.json",
    "A105": "docs/research/discovery/A105_FULL_PANEL_RESULTS_2026-12-29.json",
    "A106": "docs/research/discovery/A106_FULL_PANEL_RESULTS_2026-12-29.json",
    "A107": "docs/research/discovery/A107_FULL_PANEL_RESULTS_2026-12-29.json",
    "A133": "docs/research/discovery/A133_TIER2_RESULTS_2026-12-29.json",
    "A141": "docs/research/discovery/A141_TIER2_RESULTS_2026-12-29.json",
    "VALUE-104": "docs/research/discovery/VALUE104_TIER2_RESULTS_2026-12-29.json",
    "RECOVERY-111": "docs/research/discovery/RECOVERY111_TIER2_RESULTS_2026-12-29.json",
    "VALUE-109": "docs/research/discovery/VALUE109_TIER2_RESULTS_2026-12-29.json",
}


def _sd(vals):
    vals = [float(v) for v in vals]
    return float(statistics.stdev(vals)) if len(vals) > 1 else None


def record(dirname: str, kind: str) -> dict:
    # Repo-first: committed discovery copies are the source of truth so the
    # post-mortem regenerates from the repo alone. The local temp panel dir
    # (via M1_PANEL_TEMP_ROOT env) is used only for chunk-file counts when set.
    repo_rel = REPO_COPIES.get(NODE_OF.get(dirname, ""))
    if repo_rel:
        spath = ROOT / repo_rel
    else:
        spath = TEMP / dirname / "summary.json"
    h = json.loads(spath.read_text(encoding="utf-8"))
    s = h.get("summary", h)
    rows = h.get("rows", [])
    pairs = s.get("pairs")
    dsp = [r["dsp"] for r in rows if isinstance(r, dict) and "dsp" in r]
    dmp = [r["dmp"] for r in rows if isinstance(r, dict) and "dmp" in r]
    sd_spread = _sd(dsp)
    sd_mp = s.get("delta_mp_cluster_sd") or _sd(dmp)
    n = int(pairs) if pairs else len(rows)
    def mde(sd):
        return float(2.80 * sd / math.sqrt(n)) if sd and n else None
    chunk_jsons = len(glob.glob(str(TEMP / dirname / "*_panel.json"))) if TEMP else None
    activation = {}
    for k, v in s.items():
        if "switch_rate_eligible" in k or k.endswith("_active_total") or k.endswith("_fallbacks_total"):
            activation[k] = v
    missing = [
        k for k in ("delta_mp_mean", "delta_mp_ci95", "delta_mp_cluster_sd",
                    "delta_spread_mean", "delta_spread_ci95")
        if k not in s
    ]
    return {
        "panel_dir": dirname,
        "node": NODE_OF.get(dirname, dirname),
        "kind": kind,
        "repo_copy": REPO_COPIES.get(NODE_OF.get(dirname, "")),
        "pairs": n,
        "rows": len(rows),
        "chunk_jsons_present": chunk_jsons,
        "base_seed": s.get("base_seed"),
        "deadline_ms": s.get("deadline_ms"),
        "reserve_ms": s.get("reserve_ms"),
        "official_seeds_used": s.get("official_seeds_used"),
        "delta_mp_mean": s.get("delta_mp_mean"),
        "delta_mp_ci95": s.get("delta_mp_ci95"),
        "delta_mp_sd": sd_mp,
        "mde_mp_observed": mde(sd_mp),
        "delta_spread_mean": s.get("delta_spread_mean"),
        "delta_spread_ci95": s.get("delta_spread_ci95"),
        "delta_spread_sd_from_rows": sd_spread,
        "mde_spread_observed": mde(sd_spread),
        "cand_mp_mean": s.get("cand_mp_mean"),
        "ctrl_mp_mean": s.get("ctrl_mp_mean"),
        "cand_spread_mean": s.get("cand_spread_mean"),
        "ctrl_spread_mean": s.get("ctrl_spread_mean"),
        "max_overrun_ms": s.get("max_overrun_ms"),
        "activation_fields": activation,
        "missing_keys": missing,
        "summary_keys_total": len(s),
    }


def main() -> None:
    panels = [record(d, "gated_tier2_160") for d in GATED]
    panels += [record(d, "dev_ge40") for d in DEV]
    aborted = {
        "panel_dir": "recovery112_panel",
        "node": "RECOVERY-112",
        "kind": "aborted_mid_panel_owner_redirect",
        "chunk_jsons_present": len(glob.glob(str(TEMP / "recovery112_panel" / "*_panel.json"))) if TEMP else None,
        "note": "Owner redirect 2026-12-30 stopped the old program during the Tier 2 panel; no summary.json produced; excluded from the 18 (47 of 80 chunk files existed at redirect/extraction; count in chunk_jsons_present).",
    }
    out = {
        "schema": "mitsake-m1-panel-postmortem/v1",
        "formula_mde": "MDE = 2.80 * cluster_SD / sqrt(pairs) (whitepaper Sec. 7.2)",
        "panels": panels,
        "aborted": aborted,
    }
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    for p in panels:
        print(p["node"], p["kind"], "pairs", p["pairs"],
              "dmp", p["delta_mp_mean"], "dsp", p["delta_spread_mean"],
              "sd_mp", None if p["delta_mp_sd"] is None else round(p["delta_mp_sd"], 3),
              "sd_sp", None if p["delta_spread_sd_from_rows"] is None else round(p["delta_spread_sd_from_rows"], 1),
              "missing", p["missing_keys"])
    print("aborted chunks:", aborted["chunk_jsons_present"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
