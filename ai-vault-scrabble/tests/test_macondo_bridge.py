"""Macondo CGP / move parsing (no subprocess)."""

from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.game import Game
from scrabble_engine.macondo_cgp import game_to_cgp
from scrabble_engine.macondo_move import macondo_paren_word_to_dots
from scrabble_engine.macondo_client import parse_gen_candidates


def test_paren_hook_to_dots():
    assert macondo_paren_word_to_dots("QUART(E)") == "QUART."


def test_gen_candidate_parse():
    text = "     Move                Leave  Score Equity\n  1:  9G SOX             PQRU      42  42.00\n"
    assert parse_gen_candidates(text) == ["9G SOX"]


def test_gen_candidate_paren_hook():
    text = "  1:  8D QUART(E)       AN        24  23.30\n"
    assert parse_gen_candidates(text) == ["8D QUART."]


def test_cgp_nonempty_for_new_game():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lex, seed=20261681)
    cgp = game_to_cgp(game, on_turn=0)
    assert "lex ENABLE1" in cgp
    assert cgp.startswith("15/")


def test_cgp_hides_opponent_rack_for_bot():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lex, seed=1)
    cgp = game_to_cgp(game, on_turn=1)
    rack_field = cgp.split()[1]
    assert rack_field.endswith("/")
