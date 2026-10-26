"""M-146: per-seed spread swing summary from game timeline JSONL."""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jsonl", type=Path)
    args = parser.parse_args(argv)
    by_seed: dict[int, list[dict]] = defaultdict(list)
    for line in args.jsonl.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        by_seed[int(row["seed"])].append(row)

    summaries = []
    for seed in sorted(by_seed):
        turns = sorted(by_seed[seed], key=lambda r: r["turn_index"])
        spreads = [int(t["spread_search"]) for t in turns]
        if not spreads:
            continue
        min_s, max_s = min(spreads), max(spreads)
        swing = max_s - min_s
        max_drop = 0
        max_drop_turn = 0
        for i in range(1, len(spreads)):
            drop = spreads[i - 1] - spreads[i]
            if drop > max_drop:
                max_drop = drop
                max_drop_turn = turns[i]["turn_index"]
        summaries.append(
            {
                "seed": seed,
                "turns": len(turns),
                "final_spread": spreads[-1],
                "spread_swing": swing,
                "max_single_turn_drop": max_drop,
                "max_drop_turn_index": max_drop_turn,
                "opening_spread": spreads[min(7, len(spreads) - 1)],
                "late_phase": turns[-1].get("phase"),
            }
        )
    print(json.dumps(summaries, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
