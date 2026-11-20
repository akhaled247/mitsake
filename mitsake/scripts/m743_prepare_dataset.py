"""Split M743 turn data into public-feature train/validation/sealed-test files."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from scrabble_engine.m743_calibration_data import prepare_dataset


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--panel", type=Path, required=True)
    parser.add_argument("--turns", type=Path, required=True)
    parser.add_argument("--split", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    report = prepare_dataset(args.panel, args.turns, args.split, args.output_dir)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
