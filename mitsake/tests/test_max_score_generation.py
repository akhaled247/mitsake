from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT
from pathlib import Path

from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, load_wordlist
from scrabble_engine.moves import generate_plays, generate_plays_max_score
from scrabble_engine.search_benchmark import build_after_one_greedy_opening

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_LEX = default_lexicon_path()
OPENING = AI_VAULT_ROOT / "experiments" / "sample_opening.json"


def test_max_score_matches_full_list_on_opening():
    lexicon = load_wordlist(DEFAULT_LEX)
    game = Game.load(str(OPENING), lexicon)
    view = game.public_view()
    plays = generate_plays(view.board, view.rack, lexicon)
    summary = generate_plays_max_score(view.board, view.rack, lexicon)
    assert summary.count == len(plays)
    assert summary.max_score == max(move.score for move in plays)


def test_max_score_matches_after_one_greedy_ply():
    lexicon = load_wordlist(DEFAULT_LEX)
    game = build_after_one_greedy_opening(OPENING, lexicon)
    view = game.public_view()
    plays = generate_plays(view.board, view.rack, lexicon)
    summary = generate_plays_max_score(view.board, view.rack, lexicon)
    assert summary.count == len(plays)
    assert summary.max_score == max(move.score for move in plays)
