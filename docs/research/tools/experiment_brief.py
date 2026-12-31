#!/usr/bin/env python3
"""Compact per-node experiment brief wrapper (see experiment_lifecycle.py brief)."""
from __future__ import annotations

import sys

from experiment_lifecycle import main

if __name__ == "__main__":
    raise SystemExit(main(["brief", *sys.argv[1:]]))
