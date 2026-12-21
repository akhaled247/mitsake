"""EX-016: decision-local opponent-rack sampling and isolated CRN."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT

import random
from collections import Counter

import pytest

from scrabble_engine.agents import SearchAgent, _sample_tiles
from scrabble_engine.game import Game, _dump_rng
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.decision_trace import champion_selected_index
from scrabble_engine.endgame import public_view_exact_eligible
from scrabble_engine.moves import notation
from scrabble_engine.search_sampling import (
    decision_sampling_seed,
    independent_candidate_trial_rack,
    mix_seed,
    multiset_legal_sample,
    paired_trial_racks,
    sample_opponent_rack,
    stable_candidate_id,
)
from test_endgame import _hook_cats_position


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

    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.search_benchmark import build_after_one_greedy_opening

    root = Path(__file__).resolve().parents[1]
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    opening = AI_VAULT_ROOT / "experiments" / "sample_opening.json"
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


def test_partial_rack_draw_has_multiset_law_and_boundaries():
    from collections import Counter

    unseen = {"A": 2, "B": 1, "?": 1}
    draws = Counter()
    rng = random.Random(974)
    for _ in range(6000):
        rack = sample_opponent_rack(unseen, 2, rng)
        assert multiset_legal_sample(unseen, rack)
        draws[tuple(sorted("?" if tile.is_blank else tile.letter for tile in rack))] += 1
    expected = {("A", "A"): 1, ("A", "B"): 2, ("?", "A"): 2, ("?", "B"): 1}
    for rack, multiplicity in expected.items():
        assert abs(draws[rack] / 6000 - multiplicity / 6) < 0.03
    assert len(draws) == len(expected)
    assert sample_opponent_rack(unseen, 0, rng) == []
    with pytest.raises(ValueError):
        sample_opponent_rack(unseen, 5, rng)
    with pytest.raises(ValueError):
        sample_opponent_rack(unseen, -1, rng)


def test_reorder_candidates_same_isolated_samples():
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.search_benchmark import build_after_one_greedy_opening
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    opening = AI_VAULT_ROOT / "experiments" / "sample_opening.json"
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

    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.search_benchmark import build_after_one_greedy_opening

    root = Path(__file__).resolve().parents[1]
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    opening = AI_VAULT_ROOT / "experiments" / "sample_opening.json"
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
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.search_benchmark import build_after_one_greedy_opening
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    opening = AI_VAULT_ROOT / "experiments" / "sample_opening.json"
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
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.search_benchmark import build_after_one_greedy_opening
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    opening = AI_VAULT_ROOT / "experiments" / "sample_opening.json"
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
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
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


def _letters(tiles) -> tuple[str, ...]:
    return tuple(sorted("?" if tile.is_blank else tile.letter for tile in tiles))


def _assert_without_replacement(unseen: dict[str, int], tiles, size: int) -> None:
    assert len(tiles) == size
    got = Counter("?" if tile.is_blank else tile.letter for tile in tiles)
    assert sum(got.values()) == size
    for letter, count in got.items():
        assert count <= unseen[letter]
    assert multiset_legal_sample(unseen, tiles)


def test_independent_sampling_is_deterministic_and_identity_sensitive():
    unseen = {"A": 1, "B": 1, "C": 1, "D": 1, "E": 2, "?": 1}
    decision_seed = mix_seed(20261310, 1)
    base = _letters(independent_candidate_trial_rack(unseen, 3, decision_seed, 11, 0))
    again = _letters(independent_candidate_trial_rack(unseen, 3, decision_seed, 11, 0))
    assert base == again
    _assert_without_replacement(
        unseen,
        independent_candidate_trial_rack(unseen, 3, decision_seed, 11, 0),
        3,
    )
    candidate_differs = any(
        _letters(independent_candidate_trial_rack(unseen, 3, decision_seed, candidate_id, 0)) != base
        for candidate_id in range(12, 40)
    )
    trial_differs = any(
        _letters(independent_candidate_trial_rack(unseen, 3, decision_seed, 11, trial_index)) != base
        for trial_index in range(1, 12)
    )
    assert candidate_differs
    assert trial_differs


def test_shared_sampling_is_deterministic_and_trials_can_differ():
    unseen = {"A": 2, "E": 4, "R": 2, "S": 2, "?": 1}
    decision_seed = mix_seed(20261310, 2)
    first = paired_trial_racks(unseen, 4, 6, decision_seed)
    second = paired_trial_racks(unseen, 4, 6, decision_seed)
    assert [_letters(rack) for rack in first] == [_letters(rack) for rack in second]
    for rack in first:
        _assert_without_replacement(unseen, rack, 4)
    assert len({_letters(rack) for rack in first}) > 1


def _rollout_game():
    """Opening with several legal plays so the rollout path, not the exchange fallback, runs."""
    lexicon = Lexicon(["AT", "TA", "ATE", "EAT", "TEA", "ETA", "CAT", "HAT", "ACT", "AA", "HI"])
    game = Game.new(lexicon, seed=0)
    original = game.racks[0] + game.racks[1] + game.bag
    wanted = []
    for letter in "ATE":
        for index, tile in enumerate(original):
            if not tile.is_blank and tile.letter == letter:
                wanted.append(original.pop(index))
                break
    game.racks[0] = wanted
    game.racks[1] = original[:7]
    game.bag = original[7:]
    game.assert_tile_invariant()
    return game, game.public_view()


def _traced_choose(view, *, pair: bool, seed: int = 9):
    agent = SearchAgent(
        seed=seed,
        candidates=4,
        trials=4,
        exact_endgame=False,
        isolated_trial_sampling=True,
        pair_trial_samples=pair,
        decision_trace=True,
    )
    move = agent.choose(view)
    trace = agent.last_decision_trace
    assert trace is not None
    assert agent.last_stats is not None
    return agent, move, trace


def test_treatment_shares_one_rack_per_trial_and_control_does_not():
    _game, view = _rollout_game()
    unseen = dict(view.unseen)
    size = view.opponent_rack_size
    _, _, shared = _traced_choose(view, pair=True)
    assert len(shared.candidates) >= 2
    decision_seed = decision_sampling_seed(9, 0)
    expected = paired_trial_racks(unseen, size, 4, decision_seed)
    for trial_index in range(4):
        multisets = [candidate.trials[trial_index].sampled_unseen_multiset for candidate in shared.candidates]
        assert len(set(multisets)) == 1
        assert multisets[0] == "".join(_letters(expected[trial_index]))
        _assert_without_replacement(unseen, expected[trial_index], size)
    assert len({shared.candidates[0].trials[index].sampled_unseen_multiset for index in range(4)}) > 1

    _, _, independent = _traced_choose(view, pair=False)
    differ = False
    for candidate in independent.candidates:
        for trial in candidate.trials:
            rack = independent_candidate_trial_rack(
                unseen,
                size,
                decision_seed,
                candidate.stable_id,
                trial.trial_index,
            )
            assert trial.sampled_unseen_multiset == "".join(_letters(rack))
            _assert_without_replacement(unseen, rack, size)
        for other in independent.candidates:
            if other is candidate:
                continue
            for trial_index in range(4):
                if (
                    candidate.trials[trial_index].sampled_unseen_multiset
                    != other.trials[trial_index].sampled_unseen_multiset
                ):
                    differ = True
    assert differ


def test_both_isolated_modes_leave_agent_and_game_rng_unchanged():
    for pair in (False, True):
        game, view = _rollout_game()
        game_state = _dump_rng(game.rng)
        agent = SearchAgent(
            seed=99,
            isolated_trial_sampling=True,
            pair_trial_samples=pair,
            trials=3,
            exact_endgame=False,
        )
        before = agent.rng.getstate()
        agent.choose(view)
        assert _dump_rng(game.rng) == game_state
        assert agent.rng.getstate() == before
        assert agent.last_stats is not None
        if pair:
            assert agent.last_stats.sample_draws == 3
        else:
            assert agent.last_stats.sample_draws == agent.last_stats.simulations
            assert agent.last_stats.sample_draws > 3


def test_sampling_flags_do_not_change_legality_score_or_exact_eligibility():
    _game, view = _rollout_game()
    plays = generate_plays(view.board, view.rack, view.lexicon)
    by_notation = {notation(view.board, play): play for play in plays}
    assert not public_view_exact_eligible(view)
    for pair in (False, True):
        agent, move, _trace = _traced_choose(view, pair=pair, seed=3)
        assert public_view_exact_eligible(view) is False
        key = notation(view.board, move)
        assert key in by_notation
        assert by_notation[key].score == move.score
        assert agent.last_stats is not None
        assert agent.last_stats.exact_seconds == 0.0

    game = _hook_cats_position()
    exact_view = game.public_view(0)
    assert public_view_exact_eligible(exact_view)
    for kwargs in (
        {},
        {"isolated_trial_sampling": True, "pair_trial_samples": False},
        {"isolated_trial_sampling": True, "pair_trial_samples": True},
    ):
        agent = SearchAgent(seed=1, candidates=2, trials=2, exact_endgame=True, **kwargs)
        move = agent.choose(exact_view)
        assert public_view_exact_eligible(exact_view)
        assert move.main_word == "CATS"
        assert move.score == 6
        assert agent.last_stats is not None
        assert agent.last_stats.exact_seconds > 0.0
        assert agent.last_stats.sample_draws == 0


def test_default_champion_path_ignores_experimental_flags():
    _game, view = _rollout_game()
    bare = SearchAgent(seed=21, candidates=4, trials=3, exact_endgame=False)
    explicit = SearchAgent(
        seed=21,
        candidates=4,
        trials=3,
        exact_endgame=False,
        pair_trial_samples=False,
        isolated_trial_sampling=False,
        rollout_depth=1,
        equity_lead_floor=None,
        equity_reply_flip=False,
        decision_trace=False,
    )
    assert bare.pair_trial_samples is False
    assert bare.isolated_trial_sampling is False
    assert bare.decision_trace is False
    assert bare.rollout_utility == "legacy"
    assert bare.reply_eval == "max_score"
    left = bare.choose(view)
    right = explicit.choose(view)
    assert notation(view.board, left) == notation(view.board, right)
    assert left.score == right.score
    assert bare.rng.getstate() == explicit.rng.getstate()
    assert bare.last_stats is not None and bare.last_stats.sample_draws == 0
    assert bare.last_decision_trace is None


def test_python_and_native_receive_the_same_samples(monkeypatch):
    pytest.importorskip("scrabble_native")
    _game, view = _rollout_game()

    def run(native: bool, pair: bool):
        if native:
            monkeypatch.setenv("SCRABBLE_NATIVE", "1")
        else:
            monkeypatch.delenv("SCRABBLE_NATIVE", raising=False)
        _agent, move, trace = _traced_choose(view, pair=pair, seed=9)
        samples = [
            [trial.sampled_unseen_multiset for trial in candidate.trials] for candidate in trace.candidates
        ]
        means = [candidate.mean_utility for candidate in trace.candidates]
        return notation(view.board, move), samples, means, trace.selected_index

    for pair in (False, True):
        python_result = run(False, pair)
        native_result = run(True, pair)
        assert python_result[1] == native_result[1]
        assert python_result[3] == champion_selected_index(python_result[2])
        assert native_result[3] == champion_selected_index(native_result[2])
        if python_result[2] == native_result[2]:
            assert python_result[0] == native_result[0]
