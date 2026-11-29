"""Single registered M863 confirmation run; run from repository root."""
from __future__ import annotations

import json
from pathlib import Path
import statistics
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.m863_frozen_eval import (  # noqa: E402
    exact_values, paired_bootstrap_lower, run_stream, work_counts,
)

OUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
JSON_PATH = OUT / "M-863_results.json"
MD_PATH = OUT / "M-863_results.md"


def main():
    seeds = range(8630129, 8630641)
    rows = [run_stream(seed) for seed in seeds]
    diffs = [row.control_error - row.treatment_error for row in rows]
    regret_diffs = [row.control_regret - row.treatment_regret for row in rows]
    mean_reduction = statistics.fmean(diffs)
    lower = paired_bootstrap_lower(diffs)
    data = {
        "experiment": "M863",
        "classification": "synthetic evaluation mechanism only",
        "seeds": [8630129, 8630640],
        "stream_count": len(rows),
        "exact_root_values": exact_values(),
        "control_absolute_error_mean": statistics.fmean(x.control_error for x in rows),
        "treatment_absolute_error_mean": statistics.fmean(x.treatment_error for x in rows),
        "absolute_error_reduction_control_minus_treatment": mean_reduction,
        "paired_bootstrap_one_sided_95_lower": lower,
        "control_regret_mean": statistics.fmean(x.control_regret for x in rows),
        "treatment_regret_mean": statistics.fmean(x.treatment_regret for x in rows),
        "paired_regret_reduction_control_minus_treatment": statistics.fmean(regret_diffs),
        "control_root0_count": sum(x.control_root == 0 for x in rows),
        "treatment_root0_count": sum(x.treatment_root == 0 for x in rows),
        "equal_work_per_stream": all(
            work_counts(row)["control_per_root"] == 240
            and work_counts(row)["treatment_per_root"] == [120, 120]
            for row in rows
        ),
        "result_rows": [x.jsonable() for x in rows],
    }
    JSON_PATH.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    gate = mean_reduction >= 0.02 and lower > 0.0
    summary = f"""# M863 results: independent evaluation of frozen continuation policies

**Classification:** synthetic evaluation mechanism only; no Scrabble transfer or strength evidence.

- Streams: {len(rows)} held-out paired streams (8630129-8630640).
- Exact root values: {exact_values()}.
- Mean absolute value error: control {data['control_absolute_error_mean']:.6f}; treatment {data['treatment_absolute_error_mean']:.6f}.
- Paired error reduction (control minus treatment): {mean_reduction:.6f}; bootstrap one-sided 95% lower bound {lower:.6f}.
- Root decision regret: control {data['control_regret_mean']:.6f}; treatment {data['treatment_regret_mean']:.6f}; paired reduction {data['paired_regret_reduction_control_minus_treatment']:.6f}.
- Root 0 selections: control {data['control_root0_count']}/{len(rows)}; treatment {data['treatment_root0_count']}/{len(rows)}.
- Equal registered work: {data['equal_work_per_stream']}.
- Primary mechanism gate: **{'PASS' if gate else 'FAIL'}** (requires reduction >= 0.02 and lower bound > 0).

The primary gate concerns selected-policy value estimation only. Decision regret is reported independently; an estimator pass does not imply a stronger root policy. Full stream records and exact analysis inputs are in `M-863_results.json`.
"""
    MD_PATH.write_text(summary, encoding="utf-8")
    print(json.dumps({k: v for k, v in data.items() if k != "result_rows"}, indent=2))
    return 0 if gate else 2


if __name__ == "__main__":
    raise SystemExit(main())
