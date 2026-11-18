"""Collect fresh, public-only M699 NWL23 RandomAgent roots."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.agents import RandomAgent  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.m675_information_set import enumerate_hidden_worlds  # noqa: E402
from scrabble_engine.moves import generate_plays  # noqa: E402

FRAMES = {"development": (6990201, 6990500, 6), "heldout": (6991001, 6991300, 8)}
MAX_PLIES = 120


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _capture(view, seed: int, ply: int, history: list[dict]) -> dict | None:
    if not 1 <= view.bag_count <= 3 or len(view.rack) != 7:
        return None
    play_count = len(generate_plays(view.board, view.rack, view.lexicon))
    if play_count < 2:
        return None
    worlds = enumerate_hidden_worlds(
        {str(tile): int(count) for tile, count in view.unseen.items() if count},
        opponent_rack_size=view.opponent_rack_size, bag_count=view.bag_count,
    )
    if len(worlds) < 2:
        return None
    return {
        "source_seed": seed, "turn_index": ply, "player": view.player,
        "scores": list(view.scores), "consecutive_zeros": view.consecutive_zeros,
        "board": [[None if cell is None else cell.token() for cell in row]
                  for row in view.board.grid],
        "rack": sorted(tile.token() for tile in view.rack),
        "unseen": {str(k): int(v) for k, v in sorted(view.unseen.items()) if v},
        "opponent_rack_size": view.opponent_rack_size, "bag_count": view.bag_count,
        "legal_play_count": play_count,
        "public_history": [
            {"player": event["player"], "notation": event["notation"],
             "score": event["score"], "scores": list(event["scores"])}
            for event in history
        ],
    }


def collect_game(seed: int, lexicon):
    game = Game.new(lexicon, seed=seed)
    agents = [RandomAgent(seed=seed * 2 + player) for player in (0, 1)]
    rows = []
    ply = 0
    while not game.over and ply < MAX_PLIES:
        view = game.public_view(game.turn)
        row = _capture(view, seed, ply, game.history)
        if row is not None:
            rows.append(row)
        game.apply(agents[game.turn].choose(view))
        ply += 1
    game.assert_tile_invariant()
    return {"source_seed": seed, "plies": ply, "completed": bool(game.over),
            "public_candidate_rows": len(rows)}, rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=tuple(FRAMES), required=True)
    args = parser.parse_args()
    start, stop, minimum = FRAMES[args.split]
    exp = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
    out = exp / f"M-699_{args.split}_public_cohort.json"
    if out.exists():
        raise FileExistsError(f"refusing to overwrite M699 cohort: {out}")
    lex_path = Path(default_lexicon_path()).resolve()
    lexicon = get_cached_lexicon(str(lex_path))
    rows, games, started = [], [], time.monotonic()
    eligible_games = 0
    for seed in range(start, stop + 1):
        record, game_rows = collect_game(seed, lexicon)
        games.append(record)
        rows.extend(game_rows)
        eligible_games += bool(game_rows)
        if len(games) % 10 == 0:
            print(f"M699 {args.split}: games={len(games)} eligible={eligible_games} "
                  f"rows={len(rows)} elapsed={time.monotonic()-started:.1f}s", flush=True)
        if eligible_games >= minimum:
            break
    payload = {
        "experiment": "M699", "split": args.split, "seed_frame": [start, stop],
        "seeds_attempted": [game["source_seed"] for game in games],
        "eligible_source_games": eligible_games, "games_attempted": len(games),
        "games_complete": all(game["completed"] for game in games),
        "hidden_racks_bag_order_and_outcomes_serialized": False,
        "generator_policy": "independent deterministic RandomAgent seats",
        "lexicon_path": str(lex_path), "lexicon_sha256": _sha(lex_path),
        "elapsed_seconds": time.monotonic() - started,
        "game_records": games, "rows": rows,
    }
    payload["cohort_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in payload.items()
                      if key not in {"game_records", "rows"}}, indent=2))
    if not payload["games_complete"] or eligible_games < minimum:
        raise SystemExit("M699 cohort infeasible; retire this complete source frame")


if __name__ == "__main__":
    main()
