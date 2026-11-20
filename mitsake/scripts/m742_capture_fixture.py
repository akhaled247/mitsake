"""Capture the public-only deterministic M742 NWL23 fixture digest."""
from __future__ import annotations

import json
from pathlib import Path

from scrabble_engine.m742_scrabble_adapter import build_public_fixture


OUT = (Path(__file__).resolve().parents[2] / "ai-vault-scrabble" / "AI_Vault"
       / "experiments" / "M-742_fixture_public_digest.json")


def main() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite frozen fixture digest: {OUT}")
    game, _, public = build_public_fixture()
    payload = {
        "experiment_id": "M-742",
        "status": "PUBLIC_FIXTURE_CAPTURED_PRE_TIER2",
        **public,
        "fixture_parameters": {
            "source_seed": 7420001,
            "source_plies": 10,
            "root_candidates": 2,
            "replies_per_information_set": 2,
            "world_rotation": 19,
        },
        "hidden_world_assignments_or_order": "not persisted",
        "moves_scores_and_outcomes": "not persisted",
        "tile_invariant": game.tile_total() == 100 and game.blank_total() == 2,
    }
    OUT.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in payload.items()
                      if k not in {"fixture_public_sha256", "lexicon_sha256"}}, indent=2))


if __name__ == "__main__":
    main()
