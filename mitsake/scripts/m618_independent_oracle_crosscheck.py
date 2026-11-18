"""Cross-check M618's fixed legal endgame against the test-only full minimax oracle."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "mitsake" / "tests"))
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))

from scrabble_engine.endgame import game_from_public_view, public_view_exact_eligible, solve_exact
from scrabble_engine.game import Game, play_match
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from test_endgame_oracle import oracle_choice
from m618_public_endgame_information_fixture import CaptureExactEligible, SEED


def main():
    lex = get_cached_lexicon(str(Path(default_lexicon_path()).resolve()))
    game = Game.new(lex, seed=SEED)
    started = time.perf_counter()
    agents = [CaptureExactEligible(game, started), CaptureExactEligible(game, started)]
    play_match(game, lambda player: agents[player], max_turns=120)
    captured = next((agent.captured for agent in agents if agent.captured), None)
    if captured is None:
        raise RuntimeError("fixed M618 seed did not reproduce its exact-eligible state")
    actual = Game.from_dict(captured["state"], lex)
    view = actual.public_view(actual.turn)
    if not public_view_exact_eligible(view):
        raise AssertionError("reconstructed fixture is no longer exact-eligible")
    from_view = game_from_public_view(view)
    production = solve_exact(from_view)
    oracle_value, oracle_move = oracle_choice(from_view, root_player=from_view.turn)
    production_move = (
        None
        if production.move is None
        else production.move.kind
        if production.move.kind != "play"
        else production.move.main_word
    )
    result = {
        "experiment_id": "M-618",
        "seed": SEED,
        "turn_index": captured["turn_index"],
        "production_value": production.score_diff,
        "production_move": production_move,
        "independent_unpruned_oracle_value": oracle_value,
        "independent_unpruned_oracle_move": oracle_move,
        "value_match": production.score_diff == oracle_value,
        "move_match": production_move == oracle_move,
        "status": "PASS" if production.score_diff == oracle_value and production_move == oracle_move else "FAIL",
    }
    print(json.dumps(result, sort_keys=True, indent=2))
    if result["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
