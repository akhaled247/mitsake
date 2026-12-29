#!/usr/bin/env python3
"""Prepare a node run workspace (see experiment_lifecycle.py prepare)."""
from __future__ import annotations

import sys

from experiment_lifecycle import main

if __name__ == "__main__":
    raise SystemExit(main(["prepare", *sys.argv[1:]]))
