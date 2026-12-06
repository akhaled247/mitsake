"""Count real reachable NWL23 bagless states with a legal immediate outplay."""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import GreedyAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays

SEEDS = tuple(range(9371001, 9371101))
MAX_PLIES = 160
BATCH_CAP_SECONDS = 900.0


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def collect(output: Path) -> dict:
    lexicon_path = default_lexicon_path()
    lexicon = get_cached_lexicon(str(lexicon_path))
    agent = GreedyAgent()
    started = time.perf_counter()
    deadline = started + BATCH_CAP_SECONDS
    games_complete = 0
    turns = 0
    eligible_states = 0
    states_with_outplay = 0
    outplay_candidates = 0
    incomplete_seeds: list[int] = []
    stopped_for_cap = False

    for seed in SEEDS:
        if time.perf_counter() >= deadline:
            incomplete_seeds.extend(SEEDS[len(incomplete_seeds) + games_complete:])
            stopped_for_cap = True
            break
        game = Game.new(lexicon, seed=seed)
        plies = 0
        while not game.over and plies < MAX_PLIES:
            if time.perf_counter() >= deadline:
                incomplete_seeds.append(seed)
                stopped_for_cap = True
                break
            view = game.public_view()
            turns += 1
            if view.bag_count == 0 and len(view.rack) + view.opponent_rack_size > 6:
                eligible_states += 1
                plays = generate_plays(view.board, view.rack, lexicon)
                outplays = [play for play in plays if len(play.placements) == len(view.rack)]
                outplay_candidates += len(outplays)
                states_with_outplay += bool(outplays)
            game.apply(agent.choose(view))
            plies += 1
        if stopped_for_cap:
            break
        if game.over:
            games_complete += 1
        else:
            incomplete_seeds.append(seed)

    result = {
        "experiment_id": "M-937",
        "status": "complete" if not incomplete_seeds else "incomplete",
        "scope": "reachable-position prevalence only; no move values or game outcomes retained",
        "seeds": list(SEEDS),
        "games_complete": games_complete,
        "incomplete_seeds": incomplete_seeds,
        "max_plies_per_game": MAX_PLIES,
        "batch_cap_seconds": BATCH_CAP_SECONDS,
        "stopped_for_cap": stopped_for_cap,
        "turns": turns,
        "bagless_states_with_more_than_six_combined_rack_tiles": eligible_states,
        "eligible_states_with_legal_outplay": states_with_outplay,
        "legal_outplay_candidates": outplay_candidates,
        "outplay_state_rate": states_with_outplay / eligible_states if eligible_states else None,
        "elapsed_seconds": round(time.perf_counter() - started, 3),
        "python": sys.version,
        "platform": platform.platform(),
        "lexicon_path": str(lexicon_path.resolve()),
        "lexicon_sha256": sha256(lexicon_path),
        "collector_sha256": sha256(Path(__file__).resolve()),
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = collect(args.output)
    print(json.dumps({key: result[key] for key in (
        "status", "games_complete", "turns", "bagless_states_with_more_than_six_combined_rack_tiles",
        "eligible_states_with_legal_outplay", "legal_outplay_candidates", "elapsed_seconds",
    )}, sort_keys=True))
    return 0 if result["status"] == "complete" else 2


if __name__ == "__main__":
    raise SystemExit(main())
