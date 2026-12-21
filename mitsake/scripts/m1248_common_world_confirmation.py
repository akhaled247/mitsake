"""M1248 fresh-cohort runner with the EX-043 turn telemetry schema."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
sys.path.insert(0, str(ROOT / "scripts"))
import m1125_common_world_extra_trial_screen as screen


def configure() -> None:
    screen.EXPERIMENT_ID = "M1248"
    screen.PREREG = EXP / "M1248_common_world_extra_trial_confirmation_preregistration.md"
    screen.FROZEN = EXP / "M1248_frozen_actions.json"
    screen.PROGRESS = EXP / "M1248_fullgame_progress.jsonl"
    screen.RESULTS = EXP / "M1248_fullgame_results.json"
    screen.PREHOLDOUT = EXP / "M1248_preholdout_gate.json"
    screen.MASTER_SEED = 12_480_001
    screen.WORLD_COUNT = 32
    screen.MIN_ACTION_CHANGES = 12
    screen.BOOTSTRAP_SEED = 124_803_001
    screen.REQUIRED_TURN_ARM = None
    screen.TURN_FILES = {"M1248": EXP / "M1248_turns.jsonl"}
    screen.COHORT = tuple(("M1248", seed) for seed in range(20302635, 20302659))


def main() -> int:
    parser = argparse.ArgumentParser()
    choices = parser.add_mutually_exclusive_group(required=True)
    choices.add_argument("--freeze-actions", action="store_true")
    choices.add_argument("--evaluate-holdout", action="store_true")
    args = parser.parse_args()
    configure()
    if args.freeze_actions:
        screen.freeze_actions()
    else:
        screen.evaluate_holdout()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
