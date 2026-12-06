"""Rust union candidate pool + depth-1/2 matches Python SearchAgent."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

from pathlib import Path

import pytest

from scrabble_engine.agents import SearchAgent, _rank_search_candidates
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import native_list_plays, native_rank_search_candidates
from scrabble_engine.moves import tie_key
from scrabble_engine.evaluate import equity
from scrabble_engine.search_benchmark import build_after_one_greedy_opening

pytest.importorskip("scrabble_native")

ROOT = Path(__file__).resolve().parents[1]
OPENING = AI_VAULT_ROOT / "experiments" / "sample_opening.json"

EX166 = {
    "candidates": 8,
    "trials": 8,
    "rollout_depth": 2,
    "rollout_depth_ms_cap": 1200.0,
    "candidate_pool": "equity_score_union",
}


def _agent(seed: int = 20263241, *, rollout_depth: int = 2) -> SearchAgent:
    return SearchAgent(
        seed=seed,
        exact_endgame=False,
        reply_eval="max_score",
        rollout_utility="legacy",
        candidates=EX166["candidates"],
        trials=EX166["trials"],
        rollout_depth=rollout_depth,
        rollout_depth_ms_cap=EX166["rollout_depth_ms_cap"],
        candidate_pool=EX166["candidate_pool"],
    )


def _rank_keys(view, *, candidates: int, candidate_pool: str) -> list[tuple]:
    plays_py = native_list_plays(view.board, view.rack, view.lexicon)
    py_ranked = _rank_search_candidates(
        plays_py,
        view,
        candidates=candidates,
        candidate_pool=candidate_pool,
    )
    rust_ranked = native_rank_search_candidates(
        view,
        candidates=candidates,
        candidate_pool=candidate_pool,
    )
    py_keys = [move.placement_key() for move in py_ranked]
    rust_keys = [move.placement_key() for move in rust_ranked]
    assert py_keys == rust_keys
    return py_keys


def test_union_pool_rust_eligible():
    assert _agent()._rust_rollout_eligible() is True


def test_union_rank_parity_opening_and_midgame():
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    opening = Game.load(str(OPENING), lexicon)
    _rank_keys(
        opening.public_view(0),
        candidates=EX166["candidates"],
        candidate_pool=EX166["candidate_pool"],
    )
    after = build_after_one_greedy_opening(OPENING, lexicon)
    keys = _rank_keys(
        after.public_view(0),
        candidates=EX166["candidates"],
        candidate_pool=EX166["candidate_pool"],
    )
    assert len(keys) >= 2


def test_union_capfill_preserves_union_root_order_opening_and_midgame():
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    opening = Game.load(str(OPENING), lexicon)
    for view in (opening.public_view(0), build_after_one_greedy_opening(OPENING, lexicon).public_view(0)):
        union_keys = _rank_keys(view, candidates=12, candidate_pool="equity_score_union")
        capfill_keys = _rank_keys(view, candidates=12, candidate_pool="equity_score_union_capfill")
        assert capfill_keys == union_keys


def test_e4s8_budget96_rust_candidate_order_matches_python():
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    opening = Game.load(str(OPENING), lexicon)
    keys = _rank_keys(
        opening.public_view(0),
        candidates=12,
        candidate_pool="equity4_score8_budget96",
    )
    assert 1 <= len(keys) <= 12


def test_full_support_equity_reply_mode_uses_native_depth2(monkeypatch):
    from scrabble_engine import native_bridge

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    opening = Game.load(str(OPENING), lexicon)
    view = opening.public_view(0)
    agent = SearchAgent(
        seed=2026, candidates=12, trials=2, rollout_depth=2,
        rollout_depth_ms_cap=500.0, exact_endgame=False,
        candidate_pool="equity_score_union", reply_eval="equity_softmax_all",
    )
    assert agent._rust_rollout_eligible()
    calls = []
    native_choose = native_bridge.native_search_choose_depth2

    def counted_native_choose(*args, **kwargs):
        calls.append(True)
        return native_choose(*args, **kwargs)

    monkeypatch.setattr(native_bridge, "native_search_choose_depth2", counted_native_choose)
    move = agent.choose(view)
    legal = native_list_plays(view.board, view.rack, view.lexicon)
    assert move.placement_key() in {candidate.placement_key() for candidate in legal}
    stats = agent.last_stats
    assert stats is not None
    assert calls
    assert stats.depth2_trials_full > 0


def test_streaming_full_support_reply_mode_uses_native_depth2(monkeypatch):
    from scrabble_engine import native_bridge

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    opening = Game.load(str(OPENING), lexicon)
    view = opening.public_view(0)
    agent = SearchAgent(
        seed=203, candidates=12, trials=2, rollout_depth=2,
        rollout_depth_ms_cap=500.0, exact_endgame=False,
        candidate_pool="equity_score_union", reply_eval="equity_softmax_stream",
    )
    assert agent._rust_rollout_eligible()
    calls = []
    native_choose = native_bridge.native_search_choose_depth2

    def counted_native_choose(*args, **kwargs):
        calls.append(True)
        return native_choose(*args, **kwargs)

    monkeypatch.setattr(native_bridge, "native_search_choose_depth2", counted_native_choose)
    move = agent.choose(view)
    legal = native_list_plays(view.board, view.rack, view.lexicon)
    assert move.placement_key() in {candidate.placement_key() for candidate in legal}
    assert calls
    assert agent.last_stats is not None
    assert agent.last_stats.depth2_trials_full > 0


def test_phase_stream_reply_mode_executes_native_depth2(monkeypatch):
    from scrabble_engine import native_bridge

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    opening = Game.load(str(OPENING), lexicon)
    view = opening.public_view(0)
    agent = SearchAgent(
        seed=205, candidates=12, trials=2, rollout_depth=2,
        rollout_depth_ms_cap=500.0, exact_endgame=False,
        candidate_pool="equity_score_union", reply_eval="equity_softmax_phase_stream",
    )
    assert agent._rust_rollout_eligible()
    calls = []
    native_choose = native_bridge.native_search_choose_depth2

    def counted_native_choose(*args, **kwargs):
        calls.append(True)
        return native_choose(*args, **kwargs)

    monkeypatch.setattr(native_bridge, "native_search_choose_depth2", counted_native_choose)
    move = agent.choose(view)
    legal = native_list_plays(view.board, view.rack, view.lexicon)
    assert move.placement_key() in {candidate.placement_key() for candidate in legal}
    assert calls
    assert agent.last_stats is not None
    assert agent.last_stats.depth2_trials_full > 0


def test_multi_style_softmax_matches_separate_native_calls():
    from scrabble_engine.native_bridge import (
        native_leave_weighted_softmax_action_probabilities_multi,
        native_leave_weighted_softmax_action_probability,
    )

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    opening = Game.load(str(OPENING), lexicon)
    midgame = build_after_one_greedy_opening(OPENING, lexicon)
    coefficients = (1.0, 1.25)
    for game in (opening, midgame):
        view = game.public_view(0)
        legal = native_list_plays(view.board, view.rack, view.lexicon)
        assert legal
        for observed in legal[:2]:
            multi = native_leave_weighted_softmax_action_probabilities_multi(
                view.board, view.rack, observed, view.lexicon, 6.0, coefficients
            )
            separate = [
                native_leave_weighted_softmax_action_probability(
                    view.board, view.rack, observed, view.lexicon, 6.0, coefficient
                )
                for coefficient in coefficients
            ]
            assert [count for _, count in multi] == [count for _, count in separate]
            assert [prob for prob, _ in multi] == pytest.approx(
                [prob for prob, _ in separate], abs=1e-12
            )


def test_multi_style_softmax_rejects_invalid_coefficients():
    import pytest

    from scrabble_engine.native_bridge import native_leave_weighted_softmax_action_probabilities_multi

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    view = Game.load(str(OPENING), lexicon).public_view(0)
    observed = native_list_plays(view.board, view.rack, view.lexicon)[0]
    with pytest.raises(ValueError, match="leave coefficients"):
        native_leave_weighted_softmax_action_probabilities_multi(
            view.board, view.rack, observed, view.lexicon, 6.0, (1.0, -0.1)
        )


def test_native_stream_reply_policy_arguments_preserve_temperature():
    import sys
    from types import SimpleNamespace

    from scrabble_engine.native_bridge import _native_reply_policy_args

    common = dict(depth2_reply_tau=2.75, depth2_reply_topk=0)
    assert _native_reply_policy_args(SimpleNamespace(
        reply_eval="equity_softmax_stream", **common
    )) == (sys.maxsize, 2.75)
    assert _native_reply_policy_args(SimpleNamespace(
        reply_eval="equity_softmax_phase_stream", **common
    )) == (sys.maxsize, -1.0)
    assert _native_reply_policy_args(SimpleNamespace(
        reply_eval="equity_softmax_all", **common
    )) == (2 * sys.maxsize + 1, 4.0)


def test_phase_stream_reply_mode_is_native_eligible():
    agent = SearchAgent(
        seed=204, candidates=12, trials=2, rollout_depth=2,
        rollout_depth_ms_cap=500.0, exact_endgame=False,
        candidate_pool="equity_score_union", reply_eval="equity_softmax_phase_stream",
    )
    assert agent._rust_rollout_eligible()


def test_e4s8_pool_rank_parity_opening_and_midgame():
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    opening = Game.load(str(OPENING), lexicon)
    for view in (opening.public_view(0), build_after_one_greedy_opening(OPENING, lexicon).public_view(0)):
        keys = _rank_keys(view, candidates=12, candidate_pool="equity4_score8")
        assert len(keys) <= 12
        plays = native_list_plays(view.board, view.rack, view.lexicon)
        expected = _rank_search_candidates(
            plays, view, candidates=12, candidate_pool="equity4_score8"
        )
        assert keys == [move.placement_key() for move in expected]
        adaptive_keys = _rank_keys(
            view, candidates=12, candidate_pool="equity4_score8_budget96"
        )
        assert adaptive_keys == keys
        capfill_keys = _rank_keys(
            view, candidates=12, candidate_pool="equity4_score8_capfill"
        )
        assert capfill_keys == keys


def test_budget96_native_requests_candidate_aware_trials():
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    view = build_after_one_greedy_opening(OPENING, lexicon).public_view(0)
    agent = SearchAgent(
        seed=31, candidates=12, trials=8, rollout_depth=2, exact_endgame=False,
        candidate_pool="equity4_score8_budget96", rollout_depth_ms_cap=10_000.0,
    )
    move = agent.choose(view)
    expected = native_rank_search_candidates(
        view, candidates=12, candidate_pool="equity4_score8_budget96"
    )
    assert move.placement_key() in {m.placement_key() for m in native_list_plays(
        view.board, view.rack, view.lexicon
    )}
    visits = agent.last_stats.depth2_candidate_visits
    assert len(visits) == len(expected)
    assert set(visits) == {(12 * 8 + len(expected) - 1) // len(expected)}


@pytest.mark.parametrize("candidate_pool", ["equity4_score8_capfill", "equity_score_union_capfill"])
def test_capfill_native_reports_actual_balanced_visits(candidate_pool):
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    view = build_after_one_greedy_opening(OPENING, lexicon).public_view(0)
    agent = SearchAgent(
        seed=32, candidates=12, trials=8, rollout_depth=2, exact_endgame=False,
        candidate_pool=candidate_pool, rollout_depth_ms_cap=150.0,
    )
    move = agent.choose(view)
    expected = native_rank_search_candidates(
        view, candidates=12, candidate_pool=candidate_pool
    )
    assert move.placement_key() in {m.placement_key() for m in native_list_plays(
        view.board, view.rack, view.lexicon
    )}
    stats = agent.last_stats
    assert stats is not None
    visits = stats.depth2_candidate_visits
    assert len(visits) == len(expected)
    assert sum(visits) > 0
    assert max(visits) - min(visits) <= 1
    assert sum(visits) == stats.depth2_trials_full + stats.depth2_trials_fallback_depth1


def test_union_rank_parity_for_top_two_24_root_pool():
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    opening = Game.load(str(OPENING), lexicon)
    keys = _rank_keys(
        opening.public_view(0), candidates=24, candidate_pool="equity_score_union"
    )
    # The union may return more than the requested count; the native search
    # freezes the shared policy prefix at 24 before rollout allocation.
    assert len(keys) >= 24
    assert len(set(keys[:24])) == 24


def test_union_rank_parity_for_top_two_12_root_pool_caps_support_at_24():
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    opening = Game.load(str(OPENING), lexicon)
    keys = _rank_keys(
        opening.public_view(0), candidates=12, candidate_pool="equity_score_union"
    )
    assert 12 <= len(keys) <= 24
    assert len(set(keys)) == len(keys)


def test_strategic_abstraction_rank_parity_and_anchor_coverage():
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    opening = Game.load(str(OPENING), lexicon)
    view = opening.public_view(0)
    keys = _rank_keys(view, candidates=12, candidate_pool="strategic_action_abstraction")
    plays = native_list_plays(view.board, view.rack, view.lexicon)
    ranked = _rank_search_candidates(
        plays, view, candidates=12, candidate_pool="strategic_action_abstraction"
    )
    assert len(keys) == 24
    assert len(set(keys)) == len(keys)
    assert {move.placement_key() for move in ranked} == set(keys)
    score_anchor = max(plays, key=lambda move: (move.score, tie_key(move)))
    assert score_anchor.placement_key() in set(keys)
    equity_anchor = max(
        plays,
        key=lambda move: (equity(view.board, view.rack, move, lexicon_name=view.lexicon.name), move.score, tie_key(move)),
    )
    assert ranked[0].placement_key() == equity_anchor.placement_key()


def test_m744_pareto_support_matches_python_and_control_width():
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    opening = Game.load(str(OPENING), lexicon)
    view = opening.public_view(0)
    plays = native_list_plays(view.board, view.rack, view.lexicon)
    baseline = _rank_search_candidates(
        plays, view, candidates=12, candidate_pool="equity_score_union"
    )
    expected = _rank_search_candidates(
        plays, view, candidates=12, candidate_pool="pareto_score_leave_exposure"
    )
    actual = _rank_keys(
        view, candidates=12, candidate_pool="pareto_score_leave_exposure"
    )
    assert len(expected) == len(baseline)
    assert len(set(actual)) == len(actual)
    assert set(actual) == {move.placement_key() for move in expected}


def test_equity_rank_parity_midgame():
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    after = build_after_one_greedy_opening(OPENING, lexicon)
    _rank_keys(after.public_view(0), candidates=6, candidate_pool="equity")


def test_invalid_candidate_pool_raises():
    import scrabble_native

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    after = build_after_one_greedy_opening(OPENING, lexicon)
    view = after.public_view(0)
    from scrabble_engine.native_bridge import _ensure_trie, pack_board_cells, pack_cross_masks, _rack_counts

    _ensure_trie(view.lexicon)
    with pytest.raises(ValueError, match="not_a_pool"):
        scrabble_native.rank_search_candidates_py(
            pack_board_cells(view.board),
            _rack_counts(view.rack),
            pack_cross_masks(view.board, view.lexicon),
            8,
            "not_a_pool",
        )


def _choose_parity(monkeypatch, *, rollout_depth: int, seed: int = 11):
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = build_after_one_greedy_opening(OPENING, lexicon)
    view = game.public_view(0)
    agent = _agent(seed, rollout_depth=rollout_depth)
    monkeypatch.setenv("SCRABBLE_ENGINE", "python")
    py_move = agent.choose(view)
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    rust_move = agent.choose(view)
    assert py_move.score == rust_move.score
    assert py_move.placement_key() == rust_move.placement_key()


def test_union_depth2_choose_parity_on_greedy_opening(monkeypatch):
    _choose_parity(monkeypatch, rollout_depth=2)


def test_union_depth1_choose_parity_on_greedy_opening(monkeypatch):
    _choose_parity(monkeypatch, rollout_depth=1)
