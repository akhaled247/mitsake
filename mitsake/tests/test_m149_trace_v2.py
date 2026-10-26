"""M-149: trace v2 top_candidates snapshot (no Macondo)."""

from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon

from scripts.m99_trace_harvest import _top_candidates_snapshot


def _view():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lex, seed=1)
    return game.public_view(0)


def test_top_candidates_snapshot_nonempty():
    view = _view()
    rows = _top_candidates_snapshot(view, k=4)
    assert len(rows) >= 1
    assert {"notation", "score", "equity"} <= set(rows[0].keys())
