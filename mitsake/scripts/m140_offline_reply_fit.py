"""M-140: exploratory fit stats on M-99 trace JSONL (calibration block only)."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT

import argparse
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_rows(path: Path) -> list[dict]:
    rows: list[dict] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def fit_summary(rows: list[dict]) -> dict:
    if not rows:
        raise ValueError("no trace rows")

    cap_hits = [
        bool(r.get("search_diagnostics", {}).get("depth2_cap_hit"))
        for r in rows
    ]
    cap_frac = sum(cap_hits) / len(cap_hits)
    ms_cap = [
        float(r.get("search_diagnostics", {}).get("rollout_elapsed_ms", 0.0))
        for r in rows
    ]
    bag = [int(r.get("public_view", {}).get("bag_count", 0)) for r in rows]

    # One-knob proposal: tighten M-95 gap below EX-191's 10.0 when cap-hit mass is high.
    if cap_frac >= 0.88:
        proposed_gap = 8.0
    elif cap_frac <= 0.65:
        proposed_gap = 12.0
    else:
        proposed_gap = 10.0

    return {
        "n_positions": len(rows),
        "cap_hit_fraction": round(cap_frac, 4),
        "mean_rollout_ms": round(statistics.mean(ms_cap), 2),
        "median_bag_count": int(statistics.median(bag)),
        "proposed_search_depth2_equity_gap_max": proposed_gap,
        "rationale": (
            f"cap_hit_fraction={cap_frac:.3f} on EX-184 loss harvest; "
            f"propose gap={proposed_gap} vs EX-191 gap=10.0 for held-out EX-197"
        ),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--jsonl",
        type=Path,
        default=AI_VAULT_ROOT / "experiments/traces/M-139-batch.jsonl",
    )
    args = parser.parse_args(argv)
    if not args.jsonl.is_file():
        print(f"missing {args.jsonl}", file=sys.stderr)
        return 2
    summary = fit_summary(load_rows(args.jsonl))
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
