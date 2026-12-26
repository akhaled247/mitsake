"""Deterministic cluster-level descriptive analysis for M1273."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
INPUT = EXP / "M1273_native_root_error_decomposition.json"
OUTPUT = EXP / "M1273_analysis.json"
BOOTSTRAPS = 20_000
SEED = 127303099


def main() -> int:
    if OUTPUT.exists():
        raise SystemExit(f"refusing to overwrite {OUTPUT}")
    raw = INPUT.read_bytes()
    data = json.loads(raw.decode("utf-8-sig"))
    by_cluster: dict[int, list[dict]] = {}
    rows = []
    for row in data["rows"]:
        prod = set(row["production_equity6_root_ids"])
        baseline = max(
            (i for i, root in enumerate(row["union_root_ids"]) if root in prod),
            key=lambda i: (row["reference_discovery_means"][i], -i),
        )
        reference = row["reference_holdout_means"]
        raw_gain, guarded_gain, paired = [], [], []
        for choices in row["native_choices_guard_off_on"]:
            rv = reference[choices[0]["index"]] - reference[baseline]
            gv = reference[choices[1]["index"]] - reference[baseline]
            raw_gain.append(rv)
            guarded_gain.append(gv)
            paired.append(gv - rv)
        summary = {
            "cluster": row["cluster"],
            "phase": row["phase"],
            "raw_choice_holdout_gain_mean": statistics.mean(raw_gain),
            "guarded_choice_holdout_gain_mean": statistics.mean(guarded_gain),
            "guard_minus_raw_holdout_gain_mean": statistics.mean(paired),
            "raw_modal_share": row["native_modal_share_guard_off_on"][0],
            "guarded_modal_share": row["native_modal_share_guard_off_on"][1],
            "discovery_best_outside_production6": row["discovery_best_outside_production6"],
            "omission_holdout_delta": row["discovery_best_outside_production6_holdout_delta"],
        }
        rows.append(summary)
        by_cluster.setdefault(row["cluster"], []).append(summary)

    cluster_rows = []
    for cluster, values in sorted(by_cluster.items()):
        cluster_rows.append({
            "cluster": cluster,
            "raw_gain": statistics.mean(x["raw_choice_holdout_gain_mean"] for x in values),
            "guarded_gain": statistics.mean(x["guarded_choice_holdout_gain_mean"] for x in values),
            "guard_minus_raw": statistics.mean(x["guard_minus_raw_holdout_gain_mean"] for x in values),
        })
    rng = random.Random(SEED)
    draws = []
    n = len(cluster_rows)
    for _ in range(BOOTSTRAPS):
        sample = [cluster_rows[rng.randrange(n)] for _ in range(n)]
        draws.append(statistics.mean(x["guard_minus_raw"] for x in sample))
    draws.sort()
    omission = [x["omission_holdout_delta"] for x in rows if x["discovery_best_outside_production6"]]
    result = {
        "experiment": "M1273",
        "analysis": "paired repeated-choice held-out values with cluster bootstrap over source game clusters",
        "strength_inference_permitted": False,
        "input_sha256": hashlib.sha256(raw).hexdigest(),
        "clusters": [x["cluster"] for x in cluster_rows],
        "bootstrap_resamples": BOOTSTRAPS,
        "bootstrap_seed": SEED,
        "metrics": {
            "raw_mean_modal_share": statistics.mean(x["raw_modal_share"] for x in rows),
            "guarded_mean_modal_share": statistics.mean(x["guarded_modal_share"] for x in rows),
            "guard_override_rate": data["metrics"]["guard_override_rate"],
            "guard_minus_raw_reference_holdout_gain": statistics.mean(x["guard_minus_raw_holdout_gain_mean"] for x in rows),
            "guard_minus_raw_cluster_bootstrap_ci95": [draws[int(.025 * (BOOTSTRAPS - 1))], draws[int(.975 * (BOOTSTRAPS - 1))]],
            "raw_choice_gain_vs_discovery_best_production6": statistics.mean(x["raw_choice_holdout_gain_mean"] for x in rows),
            "guarded_choice_gain_vs_discovery_best_production6": statistics.mean(x["guarded_choice_holdout_gain_mean"] for x in rows),
            "discovery_best_outside_production6_count": len(omission),
            "omission_holdout_deltas_when_present": omission,
        },
        "view_rows": rows,
    }
    OUTPUT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(OUTPUT), "metrics": result["metrics"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
