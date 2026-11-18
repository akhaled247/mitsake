from __future__ import annotations

import random

from scrabble_engine import robust_reply_online as online
from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.tiles import Tile


def _fixture():
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    view = Game.new(lexicon, seed=6950001).public_view()
    moves = generate_plays(view.board, view.rack, lexicon)[:12]
    assert len(moves) == 12
    return view, moves


def test_online_selector_uses_complete_common_world_batches(monkeypatch):
    view, moves = _fixture()
    ticks = [0.0]
    calls = []

    def now():
        return ticks[0]

    def sampler(unseen, size, rng):
        assert isinstance(rng, random.Random)
        return [Tile("A") for _ in range(size)]

    def evaluate(_view, move, rack, *, reply_model, rng_seed):
        calls.append((repr(move.placement_key()), reply_model, tuple(rack), rng_seed))
        ticks[0] += 0.01
        # Model A favors action 0, model B favors action 1, and C is tied;
        # stable minimax-regret tie breaking therefore selects action 0.
        action = 0 if move is moves[0] else 1
        values = {
            "max_score": (10.0, 0.0),
            "score_top3_uniform": (0.0, 10.0),
            "equity_softmax_all": (5.0, 5.0),
        }
        return values[reply_model][action]

    monkeypatch.setattr(online, "evaluate_reply_model_world", evaluate)
    selected, stats = online.choose_minimax_regret_reply(
        view,
        moves,
        seed=9,
        decision_index=0,
        budget_ms=600.0,
        sampler=sampler,
        now=now,
    )
    assert selected is moves[0]
    assert stats["completed_batches"] == 1
    assert len(calls) == len(moves) * len(online.M673_REPLY_MODELS)
    assert len({row[2] for row in calls}) == 1
    assert stats["discarded_incomplete_batch_calls"] == 0


def test_online_selector_discards_partial_batch_and_returns_legal_fallback(monkeypatch):
    view, moves = _fixture()
    ticks = [0.0]
    calls = 0

    def now():
        return ticks[0]

    def sampler(unseen, size, rng):
        return [Tile("A") for _ in range(size)]

    def evaluate(*args, **kwargs):
        nonlocal calls
        calls += 1
        ticks[0] += 0.02
        return 1.0

    monkeypatch.setattr(online, "evaluate_reply_model_world", evaluate)
    selected, stats = online.choose_minimax_regret_reply(
        view,
        moves,
        seed=9,
        decision_index=0,
        budget_ms=200.0,
        sampler=sampler,
        now=now,
    )
    assert selected is moves[0]
    assert calls < len(moves) * len(online.M673_REPLY_MODELS)
    assert stats["completed_batches"] == 0
    assert stats["discarded_incomplete_batch_calls"] == calls
    assert stats["fallback_used"] is True


def test_online_selector_rejects_support_outside_frozen_twelve(monkeypatch):
    view, moves = _fixture()
    try:
        online.choose_minimax_regret_reply(
            view,
            moves + moves[:1],
            seed=9,
            decision_index=0,
            budget_ms=1000.0,
            sampler=lambda unseen, size, rng: [Tile("A") for _ in range(size)],
        )
    except ValueError as error:
        assert "at most 12" in str(error)
    else:
        raise AssertionError("oversized root support should be rejected")


def test_search_agent_minimax_regret_mode_returns_a_legal_fallback():
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lexicon, seed=6950002)
    agent = SearchAgent(
        seed=17,
        candidates=12,
        trials=8,
        reply_eval="minimax_regret",
        rollout_depth=2,
        rollout_depth_ms_cap=1.0,
        candidate_pool="equity",
    )
    move = agent.choose(game.public_view())
    game.apply(move)
    assert agent.last_m695_stats["fallback_used"] is True
    assert agent.last_m695_stats["completed_batches"] == 0
