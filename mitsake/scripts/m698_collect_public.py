"""Collect one public-only M698 NWL23 RandomAgent cohort split."""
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

FRAMES = {
    "development": (6980201, 6980500, 6),
    "heldout": (6981001, 6981300, 8),
}
MAX_PLIES = 120


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _public_row(view, seed: int, turn_index: int, history: list[dict]) -> dict | None:
    if not 1 <= view.bag_count <= 3 or len(view.rack) != 7:
        return None
    plays = generate_plays(view.board, view.rack, view.lexicon)
    if len(plays) < 2:
        return None
    worlds = enumerate_hidden_worlds(
        {str(k): int(v) for k, v in view.unseen.items() if v},
        opponent_rack_size=view.opponent_rack_size,
        bag_count=view.bag_count,
    )
    if len(worlds) < 2:
        return None
    return {
        "source_seed": seed,
        "turn_index": turn_index,
        "player": view.player,
        "scores": list(view.scores),
        "consecutive_zeros": view.consecutive_zeros,
        "board": [
            [None if cell is None else cell.token() for cell in line]
            for line in view.board.grid
        ],
        "rack": sorted(tile.token() for tile in view.rack),
        "unseen": {str(k): int(v) for k, v in sorted(view.unseen.items()) if v},
        "opponent_rack_size": view.opponent_rack_size,
        "bag_count": view.bag_count,
        "legal_play_count": len(plays),
        "public_history": [
            {"player": event["player"], "notation": event["notation"],
             "score": event["score"], "scores": list(event["scores"])}
            for event in history
        ],
    }


def collect_game(seed: int, lexicon) -> tuple[dict, list[dict]]:
    game = Game.new(lexicon, seed=seed)
    agents = [RandomAgent(seed=seed * 2 + player) for player in (0, 1)]
    rows: list[dict] = []
    plies = 0
    while not game.over and plies < MAX_PLIES:
        view = game.public_view(game.turn)
        row = _public_row(view, seed, plies, game.history)
        if row is not None:
            rows.append(row)
        move = agents[game.turn].choose(view)
        game.apply(move)
        plies += 1
    game.assert_tile_invariant()
    return ({"source_seed": seed, "plies": plies, "completed": game.over,
             "eligible_public_states": len(rows)}, rows)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=tuple(FRAMES), required=True)
    args = parser.parse_args()
    start, stop, minimum_games = FRAMES[args.split]
    experiment_dir = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
    out = experiment_dir / f"M-698_{args.split}_public_cohort.json"
    if out.exists():
        raise FileExistsError(f"refusing to overwrite one-shot cohort: {out}")

    lexicon_path = Path(default_lexicon_path()).resolve()
    lexicon = get_cached_lexicon(str(lexicon_path))
    rows: list[dict] = []
    games: list[dict] = []
    eligible_games = 0
    started = time.monotonic()
    for seed in range(start, stop + 1):
        game_record, game_rows = collect_game(seed, lexicon)
        games.append(game_record)
        rows.extend(game_rows)
        eligible_games += bool(game_rows)
        if len(games) % 10 == 0:
            print(f"M698 {args.split}: games={len(games)} eligible={eligible_games} "
                  f"public_rows={len(rows)} elapsed={time.monotonic()-started:.1f}s", flush=True)
        if eligible_games >= minimum_games:
            break

    payload = {
        "experiment": "M698",
        "split": args.split,
        "seed_frame": [start, stop],
        "seeds_attempted": [record["source_seed"] for record in games],
        "games_attempted": len(games),
        "eligible_source_games": eligible_games,
        "public_rows": len(rows),
        "complete": all(record["completed"] for record in games),
        "generator_policy": "independent deterministic RandomAgent seats",
        "hidden_racks_bag_order_and_outcomes_serialized": False,
        "lexicon_path": str(lexicon_path),
        "lexicon_sha256": _sha(lexicon_path),
        "elapsed_seconds": time.monotonic() - started,
        "game_records": games,
        "rows": rows,
    }
    payload["cohort_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in payload.items()
                      if key not in {"game_records", "rows"}}, indent=2))
    if not payload["complete"] or eligible_games < minimum_games:
        raise SystemExit("M698 public cohort infeasible; retire the entire split frame")


if __name__ == "__main__":
    main()
