"""EX-017 opt-in depth-2 rollout. Defaults stay on the depth-1 path."""

import random
import time
from collections import Counter

import pytest

from scrabble_engine.agents import (
    SearchAgent,
    _depth2_trial_value,
    _draw_tiles,
    _max_score_play,
    _tile_key,
    make_agent,
)
from scrabble_engine.board import Board
from scrabble_engine.game import ENDGAME_DOUBLE, Game, PublicView
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import Move, generate_plays, generate_plays_best
from scrabble_engine.rules import Placement
from scrabble_engine.search_stats import SearchStats
from scrabble_engine.tiles import Tile

WORDS = Lexicon(["AT", "TA", "AA", "ATE", "EAT", "TEA", "HAT", "CAT", "ACT", "THE", "HER", "HI"])


def _playable_game() -> Game:
    for seed in range(40):
        game = Game.new(WORDS, seed=seed)
        if generate_plays(game.board, game.racks[0], WORDS):
            return game
    raise AssertionError("no seed produced a root play")


def _view(board, rack, lexicon, unseen, *, bag_count, opponent_rack_size):
    return PublicView(
        board=board,
        rack=tuple(rack),
        unseen=unseen,
        opponent_rack_size=opponent_rack_size,
        bag_count=bag_count,
        scores=(0, 0),
        player=0,
        lexicon=lexicon,
        endgame_mode=ENDGAME_DOUBLE,
        consecutive_zeros=0,
    )


def test_depth_defaults_and_rejected_combinations():
    agent = SearchAgent()
    assert agent.rollout_depth == 1
    assert agent.rollout_depth_ms_cap == 2500.0
    assert make_agent("search").rollout_depth == 1
    with pytest.raises(ValueError):
        SearchAgent(rollout_depth=3)
    with pytest.raises(ValueError):
        SearchAgent(rollout_depth=2, rollout_utility="equity_minus_reply_score")
    with pytest.raises(ValueError):
        SearchAgent(rollout_depth=2, reply_eval="max_equity")


def test_depth1_matches_explicit_depth1_and_skips_counter_generation():
    game = _playable_game()
    view = game.public_view()
    kwargs = dict(seed=5, candidates=2, trials=2, exact_endgame=False)
    first = SearchAgent(**kwargs)
    second = SearchAgent(**kwargs, rollout_depth=1)
    assert first.choose(view) == second.choose(view)
    stats = first.last_stats
    assert stats is not None
    assert stats.root_generations == 1
    assert stats.simulations >= 2
    assert stats.opponent_reply_max_score_calls == stats.simulations
    assert stats.opponent_reply_generations == stats.simulations
    assert stats.opponent_reply_play_generations == 0
    assert stats.our_counter_generations == 0
    assert stats.depth2_trials_full == 0
    assert stats.depth2_trials_fallback_depth1 == 0
    assert stats.depth2_cap_hit is False


def test_depth2_trial_value_is_score_minus_reply_plus_counter_plus_leave(monkeypatch):
    board = Board()
    board.place(7, 7, Tile("A"))
    lexicon = Lexicon(["AT"])
    unseen = Counter({"S": 1})
    view = _view(
        board,
        [Tile("T"), Tile("E")],
        lexicon,
        unseen,
        bag_count=0,
        opponent_rack_size=1,
    )
    move = Move(
        kind="play",
        placements=(Placement(7, 8, "T", False),),
        score=10,
        main_word="AT",
        direction="H",
        row=7,
        col=7,
    )
    opponent = Move(
        kind="play",
        placements=(Placement(7, 6, "S", False),),
        score=4,
        main_word="SA",
        direction="H",
        row=7,
        col=6,
    )
    weaker = Move(
        kind="play",
        placements=(Placement(8, 7, "S", False),),
        score=3,
        main_word="AS",
        direction="V",
        row=7,
        col=7,
    )
    counter = Move(
        kind="play",
        placements=(Placement(7, 9, "E", False),),
        score=5,
        main_word="ATE",
        direction="H",
        row=7,
        col=7,
    )

    def fake_plays(_board, rack, _lexicon):
        keys = tuple(_tile_key(tile) for tile in rack)
        if keys == ("S",):
            return [weaker, opponent]
        if keys == ("E",):
            return [counter]
        return []

    monkeypatch.setattr("scrabble_engine.agents.generate_plays", fake_plays)
    after = board.copy()
    after.place(7, 8, Tile("T"))
    stats = SearchStats(candidates=1, trials=1)
    before = unseen.copy()
    value, completed = _depth2_trial_value(
        view,
        move,
        after,
        [Tile("S")],
        random.Random(0),
        stats,
        started=time.perf_counter(),
        cap_ms=1e9,
    )
    assert completed is True
    assert value == 10 - 4 + 5 + 0
    assert unseen == before
    assert stats.opponent_reply_play_generations == 1
    assert stats.our_counter_generations == 1
    assert stats.opponent_reply_max_score_calls == 0


def test_no_legal_reply_scores_zero_and_keeps_board(monkeypatch):
    board = Board()
    lexicon = Lexicon(["AT"])
    view = _view(board, [Tile("A")], lexicon, Counter({"Z": 1}), bag_count=0, opponent_rack_size=1)
    move = Move(
        kind="play",
        placements=(Placement(7, 7, "A", False),),
        score=8,
        main_word="A",
        direction="H",
        row=7,
        col=7,
    )
    monkeypatch.setattr("scrabble_engine.agents.generate_plays", lambda *_args: [])
    value, completed = _depth2_trial_value(
        view,
        move,
        board.copy(),
        [Tile("Z")],
        random.Random(0),
        SearchStats(),
        started=time.perf_counter(),
        cap_ms=1e9,
    )
    assert completed is True
    assert value == 8


def test_simulated_reply_prefers_higher_score_then_tie_key():
    low = Move(kind="play", score=4, main_word="AS", direction="H", row=1, col=1)
    high = Move(kind="play", score=4, main_word="SA", direction="H", row=1, col=1)
    weaker = Move(kind="play", score=3, main_word="ZZ", direction="H", row=0, col=0)
    assert _max_score_play([low, weaker, high]).main_word == "SA"


def test_draw_conserves_multiset_including_blanks():
    bag = Counter({"A": 2, "?": 1, "B": 1})
    original = bag.copy()
    drawn = _draw_tiles(bag, 3, random.Random(1))
    got = Counter(_tile_key(tile) for tile in drawn)
    assert sum(got.values()) == 3
    assert bag + got == original


def test_full_depth2_counts_and_does_not_mutate_unseen():
    game = _playable_game()
    view = game.public_view()
    before = view.unseen.copy()
    agent = SearchAgent(
        seed=1,
        candidates=2,
        trials=1,
        exact_endgame=False,
        rollout_depth=2,
        rollout_depth_ms_cap=1e9,
    )
    agent.choose(view)
    stats = agent.last_stats
    assert stats is not None
    assert view.unseen == before
    assert stats.root_generations == 1
    assert stats.simulations >= 1
    assert stats.depth2_trials_full == stats.simulations
    assert stats.depth2_trials_fallback_depth1 == 0
    assert stats.opponent_reply_play_generations == stats.simulations
    assert stats.our_counter_generations == stats.simulations
    assert stats.opponent_reply_max_score_calls == 0
    assert stats.depth2_cap_hit is False
    assert agent.cumulative_depth2_trials_full == stats.simulations


def test_illegal_sample_falls_back_without_depth2_generation(monkeypatch):
    game = _playable_game()
    view = game.public_view()
    monkeypatch.setattr("scrabble_engine.agents._sample_tiles", lambda *_args: [Tile("Z")])
    agent = SearchAgent(
        seed=0,
        candidates=2,
        trials=2,
        exact_endgame=False,
        rollout_depth=2,
        rollout_depth_ms_cap=1e9,
    )
    agent.choose(view)
    stats = agent.last_stats
    assert stats is not None
    assert stats.simulations >= 2
    assert stats.depth2_trials_full == 0
    assert stats.depth2_trials_fallback_depth1 == stats.simulations
    assert stats.opponent_reply_play_generations == 0
    assert stats.our_counter_generations == 0
    assert stats.opponent_reply_max_score_calls == stats.simulations
    assert stats.depth2_cap_hit is False


def test_cap_before_rollout_matches_depth1_for_one_candidate(monkeypatch):
    game = _playable_game()
    view = game.public_view()
    clock = {"t": 0.0}

    def perf():
        clock["t"] += 0.01
        return clock["t"]

    monkeypatch.setattr("scrabble_engine.agents.time.perf_counter", perf)
    kwargs = dict(seed=9, candidates=1, trials=2, exact_endgame=False)
    depth2 = SearchAgent(**kwargs, rollout_depth=2, rollout_depth_ms_cap=0)
    depth1 = SearchAgent(**kwargs, rollout_depth=1)
    assert depth2.choose(view) == depth1.choose(view)
    stats = depth2.last_stats
    assert stats is not None
    assert stats.depth2_cap_hit is True
    assert stats.depth2_trials_full == 0
    assert stats.depth2_trials_fallback_depth1 == 2
    assert stats.opponent_reply_play_generations == 0
    assert stats.our_counter_generations == 0
    assert stats.opponent_reply_max_score_calls == 2


def test_cap_during_depth2_discards_partial_and_stops_later_trials(monkeypatch):
    game = _playable_game()
    view = game.public_view()
    clock = {"t": 0.0}
    calls = {"n": 0}
    real = generate_plays_best

    def perf():
        return clock["t"]

    def wrapped(board, rack, lexicon):
        calls["n"] += 1
        if calls["n"] > 1:
            clock["t"] = 10.0
        return real(board, rack, lexicon)

    monkeypatch.setattr("scrabble_engine.agents.time.perf_counter", perf)
    monkeypatch.setattr("scrabble_engine.agents.generate_plays_best", wrapped)
    agent = SearchAgent(
        seed=3,
        candidates=1,
        trials=2,
        exact_endgame=False,
        rollout_depth=2,
        rollout_depth_ms_cap=2500,
    )
    agent.choose(view)
    stats = agent.last_stats
    assert stats is not None
    assert calls["n"] == 2
    assert stats.depth2_cap_hit is True
    assert stats.depth2_trials_full == 0
    assert stats.depth2_trials_fallback_depth1 == 2
    assert stats.opponent_reply_play_generations == 1
    assert stats.our_counter_generations == 1
    assert stats.opponent_reply_max_score_calls == 2


def test_depth2_exception_falls_back_and_does_not_retry(monkeypatch):
    game = _playable_game()
    view = game.public_view()
    calls = {"n": 0}
    real = generate_plays_best

    def wrapped(board, rack, lexicon):
        calls["n"] += 1
        if calls["n"] > 1:
            raise RuntimeError("boom")
        return real(board, rack, lexicon)

    monkeypatch.setattr("scrabble_engine.agents.generate_plays_best", wrapped)
    agent = SearchAgent(
        seed=4,
        candidates=1,
        trials=2,
        exact_endgame=False,
        rollout_depth=2,
        rollout_depth_ms_cap=1e9,
    )
    agent.choose(view)
    stats = agent.last_stats
    assert stats is not None
    assert calls["n"] == 2
    assert stats.depth2_cap_hit is True
    assert stats.depth2_trials_full == 0
    assert stats.depth2_trials_fallback_depth1 == 2
    assert stats.opponent_reply_play_generations == 1
    assert stats.our_counter_generations == 0
    assert stats.opponent_reply_max_score_calls == 2
