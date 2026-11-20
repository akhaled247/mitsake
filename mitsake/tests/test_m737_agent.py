from collections import Counter
from types import SimpleNamespace

from scrabble_engine import m737_agent as module


class FakeFallback:
    def choose(self, view):
        return "fallback"


def make_view(**overrides):
    fields = {
        "rack": list("AENORST"), "bag_count": 12, "opponent_rack_size": 7,
        "unseen": Counter({"A": 9, "B": 8}), "board": object(), "lexicon": object(),
    }
    fields.update(overrides)
    return SimpleNamespace(**fields)


def test_batch_policy_uses_common_worlds_and_returns_highest_mean(monkeypatch):
    candidates = list(range(12))
    calls = []

    def fake_batch(view, moves, worlds):
        calls.append((tuple(moves), tuple(tuple(w["rack"]) for w in worlds)))
        return [[float(index) for _ in worlds] for index in moves]

    monkeypatch.setattr(module, "generate_plays", lambda *args: candidates)
    monkeypatch.setattr(module, "_rank_search_candidates", lambda *args, **kwargs: candidates)
    monkeypatch.setattr(module, "native_diagnostic_depth2_trial_values", fake_batch)
    agent = module.BatchDiagnosticAgent(seed=5, max_worlds=4)
    agent.fallback = FakeFallback()
    assert agent.choose(make_view()) == 11
    assert len(calls) == 1 and calls[0][0] == tuple(candidates)
    assert len(calls[0][1]) == 4
    assert agent.last_decision_stats["worlds"] == 4


def test_batch_policy_uses_first_action_for_exact_tie(monkeypatch):
    candidates = list(range(12))
    monkeypatch.setattr(module, "generate_plays", lambda *args: candidates)
    monkeypatch.setattr(module, "_rank_search_candidates", lambda *args, **kwargs: candidates)
    monkeypatch.setattr(module, "native_diagnostic_depth2_trial_values",
                        lambda view, moves, worlds: [[1.0] * len(worlds) for _ in moves])
    agent = module.BatchDiagnosticAgent(seed=5, max_worlds=4)
    agent.fallback = FakeFallback()
    assert agent.choose(make_view()) == 0


def test_batch_policy_delegates_outside_registered_state_gate():
    agent = module.BatchDiagnosticAgent(seed=5)
    agent.fallback = FakeFallback()
    assert agent.choose(make_view(bag_count=7)) == "fallback"
    assert agent.last_decision_stats["reason"] == "outside_registered_state_gate"
