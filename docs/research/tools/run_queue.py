#!/usr/bin/env python3
"""Run a batch queue of prepared experiment plans (see experiment_lifecycle.py queue)."""
from __future__ import annotations

import sys

from experiment_lifecycle import main

if __name__ == "__main__":
    raise SystemExit(main(["queue", *sys.argv[1:]]))
