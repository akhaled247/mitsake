"""EX-150: level5_mix reply policy is deterministic for fixed sampled rack."""

from __future__ import annotations

from scrabble_engine.agents import SearchAgent, _level5_mix_pick, _rollout_trial_value
from scrabble_engine.board import Board
from scrabble_engine.game import ENDGAME_DOUBLE, PublicView
from scrabble_engine.lexicon import default_lexicon_path, load_wordlist
from scrabble_engine.moves import generate_plays
from scrabble_engine.search_stats import SearchStats
from scrabble_engine.tiles import Tile
from collections import Counter


def _view(board, rack):
    lex = load_wordlist(default_lexicon_path())
    return PublicView(
        board=board,
        rack=tuple(rack),
        unseen=Counter({"E": 5, "A": 3, "T": 2}),
        opponent_rack_size=7,
        bag_count=40,
        scores=(100, 100),
        player=0,
        lexicon=lex,
        endgame_mode=ENDGAME_DOUBLE,
        consecutive_zeros=0,
    )


def test_level5_mix_pick_stable():
    key = (("A", False), ("E", False))
    a = _level5_mix_pick(key, 3, (0.5, 0.3, 0.2))
    b = _level5_mix_pick(key, 3, (0.5, 0.3, 0.2))
    assert a == b == 1
    assert 0 <= a < 3
    # Cross-process golden values: Python's salted hash() must not change replies.
    assert _level5_mix_pick((("?", True), ("S", False), ("T", False), ("R", False)), 3, (0.5, 0.3, 0.2)) == 2


def test_search_agent_accepts_level5_mix():
    agent = SearchAgent(seed=9, candidates=4, trials=2, reply_eval="level5_mix", rollout_depth=1)
    assert agent.reply_eval == "level5_mix"


def test_search_agent_accepts_level5_mix_depth2():
    agent = SearchAgent(
        seed=9,
        candidates=4,
        trials=2,
        reply_eval="level5_mix",
        rollout_depth=2,
        rollout_depth_ms_cap=1200.0,
        candidate_pool="equity_score_union",
    )
    assert agent.reply_eval == "level5_mix"
    assert agent.rollout_depth == 2


def test_rollout_level5_mix_returns_finite():
    lex = load_wordlist(default_lexicon_path())
    board = Board()
    rack = [Tile("Q"), Tile("U"), Tile("I"), Tile("N"), Tile("T"), Tile("A"), Tile("E")]
    view = _view(board, rack)
    plays = generate_plays(board, rack, lex)
    move = plays[0]
    after = board.copy()
    for placement in move.placements:
        after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
    sampled = [Tile("E"), Tile("E"), Tile("S"), Tile("T"), Tile("R"), Tile("A"), Tile("I")]
    stats = SearchStats(candidates=1, trials=1)
    value = _rollout_trial_value(
        view, move, after, sampled, reply_eval="level5_mix", rollout_utility="legacy", stats=stats
    )
    assert value == value  # not nan
