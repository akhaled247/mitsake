"""Outcome-excluding legal-replay audit for either M1258 arm."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT.parent / "ai-vault-scrabble" / "AI_Vault" / "experiments"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from scripts import m1247_view_generation_audit as audit


def run(arm: str) -> int:
    experiment = f"M1258_{arm}"
    audit.EXPERIMENT_ID = experiment
    audit.BASE_SEED = 20302747
    audit.CLUSTERS = 40
    audit.GAMES = 80
    audit.EXPECTED_WORKERS = 4
    audit.EXPECTED_SIU_MODEL = "macondo-tf"
    return audit.main([
        "--panel", str(EXP / f"{experiment}_panel.json"),
        "--progress", str(EXP / f"{experiment}_progress.jsonl"),
        "--turns", str(EXP / f"{experiment}_turns.jsonl"),
        "--out", str(EXP / f"{experiment}_audit.json"),
    ])


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("arm", choices=("control", "candidate"))
    return run(parser.parse_args().arm)


if __name__ == "__main__":
    raise SystemExit(main())
