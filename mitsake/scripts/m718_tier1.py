"""Seed-free exact strategy-fusion and information-key gates for M718."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-718_tier1_validation.json"
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.m718_delayed_resolution import (
    delayed_resolution_pure_value,
    game_information_set_key,
    perfect_information_value,
)
from scrabble_engine.tiles import Tile


WORLDS = (
    ((-0.6, -0.6), (1.0, -1.0)),
    ((-0.6, -0.6), (-1.0, 1.0)),
)


def main() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUT.name}")
    value, root_action, opponent_action = delayed_resolution_pure_value(WORLDS)
    pimc_value, pimc_action = perfect_information_value(WORLDS)
    assert (value, root_action, opponent_action) == (0.0, 1, 0)
    assert (pimc_value, pimc_action) == (-0.6, 0)

    first = Game(Lexicon(["ACT"]), seed=1)
    first.racks = [[Tile("A"), Tile("C")], [Tile("D"), Tile("E")]]
    first.bag = [Tile("F"), Tile("G")]
    second = Game(Lexicon(["ACT"]), seed=2)
    second.racks = [[Tile("C"), Tile("A")], [Tile("Q"), Tile("R")]]
    second.bag = [Tile("G"), Tile("F")]
    assert game_information_set_key(first, 0) == game_information_set_key(second, 0)
    assert game_information_set_key(first, 1) != game_information_set_key(second, 1)

    payload = {
        "experiment": "M718", "status": "PASS", "tier": 1,
        "fixture": "two-world shared-opponent-information-set",
        "delayed_resolution": {"value": value, "root_action": root_action,
                               "opponent_action": opponent_action},
        "perfect_information_control": {"value": pimc_value, "root_action": pimc_action},
        "full_game_key_merges_root_hidden_worlds": True,
        "full_game_key_separates_opponent_private_racks": True,
        "seeds_used_for_strength_or_value_evaluation": 0,
    }
    payload["tier1_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
