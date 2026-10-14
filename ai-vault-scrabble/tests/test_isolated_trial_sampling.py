"""EX-016: decision-local opponent-rack sampling and isolated CRN."""

from __future__ import annotations

import random
from collections import Counter

import pytest

from scrabble_engine.agents import SearchAgent, _sample_tiles
from scrabble_engine.game import Game, _dump_rng
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.search_sampling import (
    independent_candidate_trial_rack,
    mix_seed,
    multiset_legal_sample,
    paired_trial_racks,
    sample_opponent_rack,
    stable_candidate_id,
)


def _oracle_sample(unseen: dict[str, int], size: int, seed: int) -> list:
    """Independent sampler: index picks without sharing shuffle code path order."""
    pool: list[str] = []
    for letter, count in sorted(unseen.items()):
        pool.extend([letter] * count)
    rng = random.Random(seed)
    indices = list(range(len(pool)))
    rng.shuffle(indices)
    chosen = [pool[i] for i in indices[:size]]
    from scrabble_engine.tiles import Tile

    out = []
    for letter in chosen:
        out.append(Tile("?", True) if letter == "?" else Tile(letter, False))
    return out


def test_defaults_unchanged():
    agent = SearchAgent()
    assert agent.pair_trial_samples is False
    assert agent.isolated_trial_sampling is False


def test_paired_isolated_uses_one_rack_list_per_decision(monkeypatch):
    from pathlib import Path

    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.search_benchmark import build_after_one_greedy_opening

    root = Path(__file__).resolve().parents[1]
    lexicon = get_cached_lexicon(str(root / "lexicons" / "enable1.txt"))
    opening = root / "AI_Vault" / "experiments" / "sample_opening.json"
    game = build_after_one_greedy_opening(opening, lexicon)
    view = game.public_view()
    calls = 0
    real = paired_trial_racks

    def wrapped(unseen, opp_size, trials, decision_seed):
        nonlocal calls
        calls += 1
        return real(unseen, opp_size, trials, decision_seed)

    monkeypatch.setattr("scrabble_engine.agents.paired_trial_racks", wrapped)
    SearchAgent(
        seed=11,
        candidates=3,
        trials=4,
        pair_trial_samples=True,
        isolated_trial_sampling=True,
    ).choose(view)
    assert calls == 1


def test_isolated_control_independent_per_candidate_trial():
    unseen = {"A": 2, "B": 1, "?": 1}
    decision_seed = mix_seed(99, 0)
    cid_a, cid_b = 1001, 1002
    r1 = independent_candidate_trial_rack(unseen, 2, decision_seed, cid_a, 0)
    r2 = independent_candidate_trial_rack(unseen, 2, decision_seed, cid_b, 0)
    r3 = independent_candidate_trial_rack(unseen, 2, decision_seed, cid_a, 1)
    assert multiset_legal_sample(unseen, r1)
    assert multiset_legal_sample(unseen, r2)
    assert multiset_legal_sample(unseen, r3)
    assert r1 != r2 or r1 != r3


def test_samples_legal_vs_oracle():
    unseen = {"C": 3, "D": 2, "?": 1}
    for seed in range(20):
        rng = random.Random(seed)
        sampled = sample_opponent_rack(unseen, 4, rng)
        oracle = _oracle_sample(unseen, 4, seed + 5000)
        assert multiset_legal_sample(unseen, sampled)
        assert multiset_legal_sample(unseen, oracle)
        assert len(sampled) == 4


def test_reorder_candidates_same_isolated_samples():
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.search_benchmark import build_after_one_greedy_opening
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    lexicon = get_cached_lexicon(str(root / "lexicons" / "enable1.txt"))
    opening = root / "AI_Vault" / "experiments" / "sample_opening.json"
    game = build_after_one_greedy_opening(opening, lexicon)
    view = game.public_view()
    plays = generate_plays(view.board, view.rack, view.lexicon)
    ranked = sorted(plays, key=lambda m: m.score, reverse=True)[:3]
    if len(ranked) < 2:
        pytest.skip("need candidates")
    decision_seed = mix_seed(42, 0)
    unseen = view.unseen
    size = view.opponent_rack_size
    first = {
        stable_candidate_id(m): [
            independent_candidate_trial_rack(unseen, size, decision_seed, stable_candidate_id(m), t)
            for t in range(4)
        ]
        for m in ranked
    }
    shuffled = list(reversed(ranked))
    second = {
        stable_candidate_id(m): [
            independent_candidate_trial_rack(unseen, size, decision_seed, stable_candidate_id(m), t)
            for t in range(4)
        ]
        for m in shuffled
    }
    assert first == second


def test_same_seed_reproduces_isolated_paired_racks():
    unseen = {"E": 5, "R": 2}
    d = mix_seed(7, 3)
    a = paired_trial_racks(unseen, 3, 5, d)
    b = paired_trial_racks(unseen, 3, 5, d)
    assert a == b
    c = paired_trial_racks(unseen, 3, 5, mix_seed(8, 3))
    assert a != c


def test_isolated_does_not_touch_game_or_agent_rng():
    game = Game.new(Lexicon(["AT", "TA", "CAT"]), seed=5)
    game_state = _dump_rng(game.rng)
    agent = SearchAgent(seed=99, isolated_trial_sampling=True, pair_trial_samples=True, trials=3)
    agent_rng_before = agent.rng.getstate()
    agent.choose(game.public_view())
    assert _dump_rng(game.rng) == game_state
    assert agent.rng.getstate() == agent_rng_before


def test_legacy_pairing_still_advances_agent_rng():
    from pathlib import Path

    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.search_benchmark import build_after_one_greedy_opening

    root = Path(__file__).resolve().parents[1]
    lexicon = get_cached_lexicon(str(root / "lexicons" / "enable1.txt"))
    opening = root / "AI_Vault" / "experiments" / "sample_opening.json"
    game = build_after_one_greedy_opening(opening, lexicon)
    agent = SearchAgent(
        seed=99,
        pair_trial_samples=False,
        isolated_trial_sampling=False,
        trials=4,
        candidates=6,
        exact_endgame=False,
    )
    before = agent.rng.getstate()
    agent.choose(game.public_view())
    assert agent.rng.getstate() != before


def test_isolated_pair_sample_draw_count():
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.search_benchmark import build_after_one_greedy_opening
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    lexicon = get_cached_lexicon(str(root / "lexicons" / "enable1.txt"))
    opening = root / "AI_Vault" / "experiments" / "sample_opening.json"
    game = build_after_one_greedy_opening(opening, lexicon)
    agent = SearchAgent(
        seed=0,
        candidates=6,
        trials=4,
        pair_trial_samples=True,
        isolated_trial_sampling=True,
    )
    agent.choose(game.public_view())
    stats = agent.last_stats
    assert stats is not None
    assert stats.sample_draws == 4
    assert stats.opponent_reply_generations == 6 * 4


def test_isolated_control_sample_draw_count():
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.search_benchmark import build_after_one_greedy_opening
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    lexicon = get_cached_lexicon(str(root / "lexicons" / "enable1.txt"))
    opening = root / "AI_Vault" / "experiments" / "sample_opening.json"
    game = build_after_one_greedy_opening(opening, lexicon)
    agent = SearchAgent(
        seed=0,
        candidates=6,
        trials=4,
        pair_trial_samples=False,
        isolated_trial_sampling=True,
    )
    agent.choose(game.public_view())
    stats = agent.last_stats
    assert stats is not None
    assert stats.sample_draws == 6 * 4


def test_public_view_hides_opponent_rack():
    game = Game.new(Lexicon(["AT", "TA", "CAT"]), seed=1)
    view = game.public_view(0)
    assert not hasattr(view, "opponent_rack") or getattr(view, "opponent_rack", None) is None
    assert view.opponent_rack_size >= 0


def test_empty_bag_isolated_sampling():
    from scripts.profile_search_three_positions import _empty_bag_above_exact_cap
    from scrabble_engine.lexicon import get_cached_lexicon
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    lexicon = get_cached_lexicon(str(root / "lexicons" / "enable1.txt"))
    game = _empty_bag_above_exact_cap(lexicon)
    view = game.public_view(0)
    agent = SearchAgent(
        seed=1,
        candidates=4,
        trials=3,
        isolated_trial_sampling=True,
        pair_trial_samples=True,
        exact_endgame=True,
    )
    move = agent.choose(view)
    assert move is not None
    stats = agent.last_stats
    assert stats is not None
    assert stats.exact_seconds == 0.0
