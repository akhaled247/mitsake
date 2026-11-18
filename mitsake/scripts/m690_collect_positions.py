"""One-shot M690 public position collector; invokes no allocator or outcomes."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
sys.path.insert(0, str(ENGINE))
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
FRAMES = {
    "pilot": (6901101, 6901300, "M-690_pilot_positions.json"),
    "development": (6900001, 6900200, "M-690_development_positions.json"),
    "heldout": (6900201, 6900400, "M-690_heldout_positions.json"),
}
PHASES = ("opening", "midgame", "low_bag")


def _phase(bag_count: int) -> str | None:
    if bag_count >= 71:
        return "opening"
    if 20 <= bag_count <= 70:
        return "midgame"
    if 1 <= bag_count <= 19:
        return "low_bag"
    return None


def _root_hash(row: dict) -> str:
    payload = {key: row[key] for key in (
        "turn_index", "player", "scores", "consecutive_zeros", "board", "rack",
        "unseen", "opponent_rack_size", "bag_count", "public_history",
    )}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def collect(split: str) -> dict:
    from scrabble_engine.agents import RandomAgent
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.m688_public_search import _public_row
    from scrabble_engine.moves import generate_plays

    if split not in FRAMES:
        raise ValueError(f"split must be one of {tuple(FRAMES)}")
    first_seed, last_seed, filename = FRAMES[split]
    out = EXP / filename
    if out.exists():
        raise FileExistsError(f"refusing to overwrite one-shot M690 collection: {out}")
    lexicon = get_cached_lexicon(default_lexicon_path())
    quotas = {phase: 0 for phase in PHASES}
    rows, rejects = [], []
    for offset, seed in enumerate(range(first_seed, last_seed + 1)):
        if all(value == 4 for value in quotas.values()):
            break
        target_phase = PHASES[offset % len(PHASES)]
        if quotas[target_phase] == 4:
            continue
        game = Game.new(lexicon, seed=seed)
        agents = [RandomAgent(seed=seed * 2 + player) for player in (0, 1)]
        selected = None
        while not game.over and len(game.history) < 120:
            view = game.public_view(game.turn)
            if _phase(view.bag_count) == target_phase and quotas[target_phase] < 4:
                legal_count = len(generate_plays(view.board, view.rack, lexicon))
                if legal_count >= 4:
                    row = _public_row(game, view)
                    row["phase"] = target_phase
                    row["legal_play_count"] = legal_count
                    row["root_sha256"] = _root_hash(row)
                    if {"rack", "board", "unseen", "scores", "bag_count"} - row.keys():
                        raise AssertionError("M690 public root schema incomplete")
                    forbidden = {"opponent_rack", "opponent_tiles", "ordered_bag", "bag_order"}
                    if forbidden.intersection(row):
                        raise AssertionError("M690 collector emitted a hidden-state field")
                    selected = row
                    break
            game.apply(agents[game.turn].choose(game.public_view(game.turn)))
        if selected is None:
            rejects.append({"source_seed": seed, "target_phase": target_phase,
                            "reason": "no eligible public position"})
            continue
        quotas[target_phase] += 1
        rows.append(selected)
    success = all(value == 4 for value in quotas.values())
    payload = {
        "experiment": "M690", "split": split,
        "seed_frame": [first_seed, last_seed], "attempted_seeds": len(rows) + len(rejects),
        "phase_counts": quotas, "eligible_root_count": len(rows),
        "complete": success, "rows": rows, "rejections": rejects,
        "hidden_rack_or_bag_order_serialized": False,
        "outcomes_or_actions_computed": False,
    }
    payload["collection_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in payload.items() if key not in ("rows", "rejections")},
                     indent=2))
    if not success:
        raise SystemExit("M690 public cohort quota failed; retire the full reserved frame")
    return payload


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python scripts/m690_collect_positions.py pilot|development|heldout")
    collect(sys.argv[1])
