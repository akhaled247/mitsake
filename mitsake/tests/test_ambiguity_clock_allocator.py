from __future__ import annotations

from dataclasses import replace

import scrabble_engine.ambiguity_clock as ambiguity_clock
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import generate_exchanges, generate_plays


class _DeadlineAgent:
    def __init__(self, *, timeout: bool = False):
        self.total_decision_deadline_ms = None
        self.search_decision_deadline_reserve_ms = 0.0
        self.trials = 4
        self.timeout = timeout
        self.received_deadlines = []

    def choose(self, _view):
        self.received_deadlines.append(self.total_decision_deadline_ms)
        if self.timeout:
            raise TimeoutError("synthetic deadline")
        return None


def test_ambiguous_early_decisions_spend_banked_time(monkeypatch):
    game = Game.new(Lexicon(["AT", "TA", "ATE", "EAT", "TEA"]), seed=444)
    legal = generate_plays(game.board, game.racks[0], game.lexicon)
    assert len(legal) >= 2
    monkeypatch.setattr(
        ambiguity_clock,
        "native_rank_search_candidates",
        lambda *_args, **_kwargs: legal[:2],
    )
    monkeypatch.setattr(ambiguity_clock, "equity", lambda *_args, **_kwargs: 1.0)
    agent = _DeadlineAgent()
    allocator = ambiguity_clock.AmbiguityClockAllocator(agent)
    first = allocator.choose(game.public_view())
    assert first is legal[0]
    assert allocator.records[-1]["assigned_cap_ms"] == 500.0
    allocator.credit_ms = 1_500.0
    second = allocator.choose(game.public_view())
    assert second is legal[0]
    assert allocator.records[-1]["assigned_cap_ms"] > 500.0
    assert agent.received_deadlines[-1] > agent.received_deadlines[0]
    assert 0 <= allocator.remaining_ms <= allocator.initial_ms


def test_timeout_returns_publicly_ranked_legal_move(monkeypatch):
    game = Game.new(Lexicon(["AT", "TA", "ATE", "EAT", "TEA"]), seed=444)
    legal = generate_plays(game.board, game.racks[0], game.lexicon)
    monkeypatch.setattr(
        ambiguity_clock,
        "native_rank_search_candidates",
        lambda *_args, **_kwargs: legal[:2],
    )
    monkeypatch.setattr(ambiguity_clock, "equity", lambda *_args, **_kwargs: 1.0)
    agent = _DeadlineAgent(timeout=True)
    allocator = ambiguity_clock.AmbiguityClockAllocator(agent)
    move = allocator.choose(game.public_view())
    trial = Game.new(Lexicon(["AT", "TA", "ATE", "EAT", "TEA"]), seed=444)
    trial.apply(move)
    assert move is legal[0]
    assert allocator.records[-1]["fallback_used"] is True
    assert allocator.records[-1]["error"] == "TimeoutError: synthetic deadline"
    assert agent.total_decision_deadline_ms is None
    assert agent.trials == 4


def test_ambiguity_probe_failure_keeps_turn_legal(monkeypatch):
    game = Game.new(Lexicon(["AT", "TA", "ATE", "EAT", "TEA"]), seed=444)
    monkeypatch.setattr(
        ambiguity_clock,
        "native_rank_search_candidates",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(RuntimeError("probe failed")),
    )
    agent = _DeadlineAgent()
    allocator = ambiguity_clock.AmbiguityClockAllocator(agent)

    move = allocator.choose(game.public_view())

    game.apply(move)
    record = allocator.records[-1]
    assert record["priority"] == 0.0
    assert record["classification_error"] == "RuntimeError: probe failed"
    assert record["assigned_cap_ms"] <= allocator.base_ms


def test_timeout_uses_legal_exchange_or_pass_when_no_play_root(monkeypatch):
    game = Game.new(Lexicon(["AT", "TA", "ATE", "EAT", "TEA"]), seed=445)
    view = game.public_view()
    assert not generate_plays(view.board, view.rack, view.lexicon)
    agent = _DeadlineAgent(timeout=True)
    monkeypatch.setattr(ambiguity_clock, "native_rank_search_candidates", lambda *_a, **_k: [])
    exchange_allocator = ambiguity_clock.AmbiguityClockAllocator(agent)
    exchange = exchange_allocator.choose(view)
    assert exchange.kind == "exchange"
    assert exchange in generate_exchanges(view.rack, view.bag_count)

    pass_view = replace(view, bag_count=0)
    pass_allocator = ambiguity_clock.AmbiguityClockAllocator(_DeadlineAgent(timeout=True))
    passed = pass_allocator.choose(pass_view)
    assert passed.kind == "pass"
