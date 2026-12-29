#!/usr/bin/env python3
"""Run prepared experiment stages (see experiment_lifecycle.py run/status/wait)."""
from __future__ import annotations

import sys

from experiment_lifecycle import main


def _entry() -> int:
    args = sys.argv[1:]
    if args and args[0] in ("status", "wait"):
        return main(args)
    return main(["run", *args])


if __name__ == "__main__":
    raise SystemExit(_entry())
