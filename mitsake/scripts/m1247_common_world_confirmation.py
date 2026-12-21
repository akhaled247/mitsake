"""M1247 fresh-cohort runner using the M1125 validated evaluation routine."""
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
    screen.EXPERIMENT_ID = "M1247"
    screen.PREREG = EXP / "M1247_common_world_extra_trial_confirmation_preregistration.md"
    screen.FROZEN = EXP / "M1247_frozen_actions.json"
    screen.PROGRESS = EXP / "M1247_fullgame_progress.jsonl"
    screen.RESULTS = EXP / "M1247_fullgame_results.json"
    screen.PREHOLDOUT = EXP / "M1247_preholdout_gate.json"
    screen.MASTER_SEED = 12_470_001
    screen.WORLD_COUNT = 32
    screen.MIN_ACTION_CHANGES = 12
    screen.BOOTSTRAP_SEED = 124_703_001
    turns = EXP / "M1247_turns.jsonl"
    screen.TURN_FILES = {"M1247": turns}
    screen.COHORT = tuple(("M1247", seed) for seed in range(20302611, 20302635))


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
