"""Validate one generated M1373 smoke game before partition generation."""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

import m1243_spatial_value as base


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    args = parser.parse_args()
    rows = base.load_partition(args.input, "smoke")
    if {row["seed"] for row in rows} != {args.seed}:
        raise ValueError("smoke seed mismatch")
    for row in rows:
        for key in ("tile", "owner", "premium", "tile_counts", "globals", "next_opp", "next_self"):
            if not np.isfinite(row[key]).all():
                raise ValueError(f"non-finite smoke feature {key}")
    for row in rows:
        row["opp_win_mask"] = float(row["wdl"] == 0 and row["opp_mask"] > 0)
        row["self_win_mask"] = float(row["wdl"] == 2 and row["self_mask"] > 0)
    if not rows or not any(row["opp_win_mask"] or row["self_win_mask"] for row in rows):
        raise ValueError("smoke game does not exercise a conditional square target")
    print(f"M1373 smoke valid: seed={args.seed} positions={len(rows)}")


if __name__ == "__main__":
    main()
