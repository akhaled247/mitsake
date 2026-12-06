#!/usr/bin/env python3
"""Baseline benchmark stub. Replace with real move-gen and win-rate measurement."""

from __future__ import annotations

import json
import sys


def main() -> int:
    moves_per_sec = 0
    win_rate = 0.0
    report = {
        "Moves/Sec": moves_per_sec,
        "Win Rate": win_rate,
        "Win Rate vs. Baseline/Macondo": f"{win_rate:.1%}",
    }
    print(f"Moves/Sec: {moves_per_sec}")
    print("Win Rate: 0.0%")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
