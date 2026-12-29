#!/usr/bin/env python3
"""Record a node verdict (see experiment_lifecycle.py complete)."""
from __future__ import annotations

import sys

from experiment_lifecycle import main

if __name__ == "__main__":
    raise SystemExit(main(["complete", *sys.argv[1:]]))
