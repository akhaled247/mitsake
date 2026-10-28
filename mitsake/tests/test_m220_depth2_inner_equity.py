"""M-220: depth-2 inner static-equity alignment knob (EX-206)."""


from __future__ import annotations

import pytest

from scrabble_engine.agents import SearchAgent
from scrabble_engine.repo_layout import AI_VAULT_ROOT
from scrabble_engine.lexicon import default_lexicon_path, load_wordlist
from scrabble_engine.search_benchmark import build_after_one_greedy_opening

OPENING = AI_VAULT_ROOT / "experiments" / "sample_opening.json"


def test_inner_eval_validation():
    with pytest.raises(ValueError):
        SearchAgent(depth2_inner_eval="bogus")
    with pytest.raises(ValueError):
        SearchAgent(rollout_depth=1, depth2_inner_eval="static_equity")


def test_static_equity_depth2_smoke(monkeypatch):
    pytest.importorskip("scrabble_native")
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    lex = load_wordlist(default_lexicon_path())
    game = build_after_one_greedy_opening(OPENING, lex)
    view = game.public_view(0)
    agent = SearchAgent(
        seed=13,
        candidates=4,
        trials=2,
        rollout_depth=2,
        rollout_depth_ms_cap=1200.0,
        exact_endgame=False,
        candidate_pool="equity_score_union",
        depth2_inner_eval="static_equity",
    )
    move = agent.choose(view)
    assert move is not None
    assert agent.last_stats is not None


@pytest.mark.parametrize("mode", ["equity_select", "equity_charge"])
def test_inner_eval_isolation_modes_smoke(monkeypatch, mode):
    pytest.importorskip("scrabble_native")
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    lex = load_wordlist(default_lexicon_path())
    game = build_after_one_greedy_opening(OPENING, lex)
    view = game.public_view(0)
    agent = SearchAgent(
        seed=15,
        candidates=4,
        trials=2,
        rollout_depth=2,
        rollout_depth_ms_cap=1200.0,
        exact_endgame=False,
        candidate_pool="equity_score_union",
        depth2_inner_eval=mode,
    )
    move = agent.choose(view)
    assert move is not None
    assert agent.last_stats is not None


def test_sequential_halving_validation():
    with pytest.raises(ValueError):
        SearchAgent(rollout_depth=1, depth2_sequential_halving=True)
    with pytest.raises(ValueError):
        SearchAgent(
            rollout_depth=2,
            pair_trial_samples=True,
            depth2_sequential_halving=True,
        )
    with pytest.raises(ValueError):
        SearchAgent(
            rollout_depth=2,
            depth2_trial_rebalance_top_k=4,
            depth2_sequential_halving=True,
        )


def test_sequential_halving_smoke(monkeypatch):
    pytest.importorskip("scrabble_native")
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    lex = load_wordlist(default_lexicon_path())
    game = build_after_one_greedy_opening(OPENING, lex)
    view = game.public_view(0)
    agent = SearchAgent(
        seed=16,
        candidates=4,
        trials=4,
        rollout_depth=2,
        rollout_depth_ms_cap=1200.0,
        exact_endgame=False,
        candidate_pool="equity_score_union",
        depth2_sequential_halving=True,
    )
    move = agent.choose(view)
    assert move is not None
    assert agent.last_stats is not None
    assert agent.last_stats.depth2_trials_full >= 1


def test_sequential_halving_requires_rust(monkeypatch):
    pytest.importorskip("scrabble_native")
    monkeypatch.setenv("SCRABBLE_ENGINE", "python")
    lex = load_wordlist(default_lexicon_path())
    game = build_after_one_greedy_opening(OPENING, lex)
    agent = SearchAgent(
        seed=17,
        candidates=4,
        trials=4,
        rollout_depth=2,
        rollout_depth_ms_cap=1200.0,
        exact_endgame=False,
        depth2_sequential_halving=True,
    )
    with pytest.raises(ValueError):
        agent.choose(game.public_view(0))


def test_peg1_worlds_validation():
    with pytest.raises(ValueError):
        SearchAgent(rollout_depth=1, depth2_peg1_worlds=True)
    with pytest.raises(ValueError):
        SearchAgent(rollout_depth=2, pair_trial_samples=True, depth2_peg1_worlds=True)
    with pytest.raises(ValueError):
        SearchAgent(rollout_depth=2, depth2_trial_rebalance_top_k=4, depth2_peg1_worlds=True)
    with pytest.raises(ValueError):
        SearchAgent(rollout_depth=2, depth2_sequential_halving=True, depth2_peg1_worlds=True)


def test_peg1_worlds_native_enumeration(monkeypatch):
    """One-in-bag: deterministic worlds replace MC sampling (EX-210)."""
    pytest.importorskip("scrabble_native")
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    import scrabble_native

    from scrabble_engine.native_bridge import (
        _ensure_trie,
        _normalize_rng_state,
        pack_board_cells,
        pack_cross_masks,
        scored_tuple_to_move,
    )
    from scrabble_engine.moves import _rack_counts

    lex = load_wordlist(default_lexicon_path())
    game = build_after_one_greedy_opening(OPENING, lex)
    view = game.public_view(0)
    _ensure_trie(view.lexicon)
    rng = game.rng if hasattr(game, "rng") else __import__("random").Random(5)
    packed, new_rng, cap_hit, full, fallback, gated = scrabble_native.search_choose_depth2(
        pack_board_cells(view.board),
        _rack_counts(view.rack),
        pack_cross_masks(view.board, view.lexicon),
        [("E", 1), ("S", 1), ("I", 1)],  # unseen: bag(1) + opponent(2)
        2,  # opponent_rack_size
        1,  # bag_count == 1 → PEG-1 active
        3,
        4,
        1200.0,
        True,
        rng.getstate(),
        "equity_score_union",
        False,
        None,
        0.0,
        0,
        0.0,
        None,
        False,
        "score",
        False,
        True,  # peg1_worlds
    )
    _ = _normalize_rng_state(new_rng)
    move = scored_tuple_to_move(packed)
    assert move is not None
    assert full + fallback >= 9  # 3 worlds × 3 candidates evaluated


def test_stop99_validation():
    with pytest.raises(ValueError):
        SearchAgent(rollout_depth=1, depth2_stop99=True)
    with pytest.raises(ValueError):
        SearchAgent(rollout_depth=2, pair_trial_samples=True, depth2_stop99=True)
    with pytest.raises(ValueError):
        SearchAgent(rollout_depth=2, depth2_sequential_halving=True, depth2_stop99=True)
    with pytest.raises(ValueError):
        SearchAgent(rollout_depth=2, depth2_peg1_worlds=True, depth2_stop99=True)


def test_stop99_smoke(monkeypatch):
    pytest.importorskip("scrabble_native")
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    lex = load_wordlist(default_lexicon_path())
    game = build_after_one_greedy_opening(OPENING, lex)
    view = game.public_view(0)
    agent = SearchAgent(
        seed=23,
        candidates=24,
        trials=6,
        rollout_depth=2,
        rollout_depth_ms_cap=2000.0,
        exact_endgame=False,
        candidate_pool="equity_score_union",
        depth2_stop99=True,
    )
    move = agent.choose(view)
    assert move is not None
    assert agent.last_stats is not None


def test_reply_topk_validation():
    with pytest.raises(ValueError):
        SearchAgent(rollout_depth=1, depth2_reply_topk=4)
    with pytest.raises(ValueError):
        SearchAgent(rollout_depth=2, depth2_reply_topk=-1)
    with pytest.raises(ValueError):
        SearchAgent(rollout_depth=2, depth2_reply_topk=4, depth2_reply_tau=0.0)


def test_reply_score_uniform_requires_topk():
    with pytest.raises(ValueError):
        SearchAgent(rollout_depth=2, depth2_reply_score_uniform=True)


def test_reply_score_uniform_smoke(monkeypatch):
    pytest.importorskip("scrabble_native")
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    lex = load_wordlist(default_lexicon_path())
    game = build_after_one_greedy_opening(OPENING, lex)
    agent = SearchAgent(
        seed=25,
        candidates=4,
        trials=2,
        rollout_depth=2,
        rollout_depth_ms_cap=2000.0,
        exact_endgame=False,
        candidate_pool="equity_score_union",
        depth2_reply_topk=4,
        depth2_reply_score_uniform=True,
    )
    move = agent.choose(game.public_view(0))
    assert move is not None


def test_pure_trials_smoke(monkeypatch):
    pytest.importorskip("scrabble_native")
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    lex = load_wordlist(default_lexicon_path())
    game = build_after_one_greedy_opening(OPENING, lex)
    agent = SearchAgent(
        seed=26,
        candidates=4,
        trials=2,
        rollout_depth=2,
        rollout_depth_ms_cap=500.0,
        exact_endgame=False,
        candidate_pool="equity_score_union",
        depth2_pure_trials=True,
    )
    move = agent.choose(game.public_view(0))
    assert move is not None


def test_reply_topk_smoke(monkeypatch):
    pytest.importorskip("scrabble_native")
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    lex = load_wordlist(default_lexicon_path())
    game = build_after_one_greedy_opening(OPENING, lex)
    view = game.public_view(0)
    agent = SearchAgent(
        seed=24,
        candidates=4,
        trials=2,
        rollout_depth=2,
        rollout_depth_ms_cap=2000.0,
        exact_endgame=False,
        candidate_pool="equity_score_union",
        depth2_reply_topk=4,
        depth2_reply_tau=10.0,
    )
    first = agent.choose(view)
    assert first is not None
    second = agent.choose(view)
    assert second is not None


def test_rollout_depth_validation():
    with pytest.raises(ValueError):
        SearchAgent(rollout_depth=3)
    # depth 4 accepted at construction (rust court required at choose time)
    SearchAgent(rollout_depth=4, candidates=4, trials=4)


def test_depth4_native_smoke(monkeypatch):
    """Depth-4 rollout: two full opponent/our ply pairs inside one trial."""
    pytest.importorskip("scrabble_native")
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    import scrabble_native

    from scrabble_engine.native_bridge import (
        _ensure_trie,
        pack_board_cells,
        pack_cross_masks,
        scored_tuple_to_move,
    )
    from scrabble_engine.moves import _rack_counts

    lex = load_wordlist(default_lexicon_path())
    game = build_after_one_greedy_opening(OPENING, lex)
    view = game.public_view(0)
    _ensure_trie(view.lexicon)
    import random

    rng = random.Random(21)
    unseen = [(k, v) for k, v in view.unseen.items()]
    packed, new_rng, cap_hit, full, fallback, gated = scrabble_native.search_choose_depth2(
        pack_board_cells(view.board),
        _rack_counts(view.rack),
        pack_cross_masks(view.board, view.lexicon),
        unseen,
        view.opponent_rack_size,
        view.bag_count,
        4,
        2,
        60000.0,
        True,
        rng.getstate(),
        "equity_score_union",
        False,
        None,
        0.0,
        0,
        0.0,
        None,
        False,
        "score",
        False,
        False,
        4,  # rollout_depth = 4
    )
    _ = new_rng
    move = scored_tuple_to_move(packed)
    assert move is not None
    assert full + fallback >= 8  # 4 candidates × 2 trials


def test_depth4_agent_smoke(monkeypatch):
    pytest.importorskip("scrabble_native")
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    lex = load_wordlist(default_lexicon_path())
    game = build_after_one_greedy_opening(OPENING, lex)
    view = game.public_view(0)
    agent = SearchAgent(
        seed=22,
        candidates=4,
        trials=2,
        rollout_depth=4,
        rollout_depth_ms_cap=2000.0,
        exact_endgame=False,
        candidate_pool="equity_score_union",
    )
    move = agent.choose(view)
    assert move is not None
    assert agent.last_stats is not None


def test_inner_equity_requires_rust(monkeypatch):
    pytest.importorskip("scrabble_native")
    monkeypatch.setenv("SCRABBLE_ENGINE", "python")
    lex = load_wordlist(default_lexicon_path())
    game = build_after_one_greedy_opening(OPENING, lex)
    agent = SearchAgent(
        seed=14,
        candidates=4,
        trials=2,
        rollout_depth=2,
        rollout_depth_ms_cap=1200.0,
        exact_endgame=False,
        depth2_inner_eval="static_equity",
    )
    with pytest.raises(ValueError):
        agent.choose(game.public_view(0))


def test_native_best_static_equity_matches_python_argmax(monkeypatch):
    pytest.importorskip("scrabble_native")
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    lex = load_wordlist(default_lexicon_path())
    game = build_after_one_greedy_opening(OPENING, lex)
    view = game.public_view(0)
    from scrabble_engine.native_bridge import native_best_play_static_equity

    result = native_best_play_static_equity(view.board, view.rack, view.lexicon)
    best = result.best
    assert best is not None

    from scrabble_engine.evaluate import leave_value, remaining_letters
    from scrabble_engine.moves import generate_plays

    plays = generate_plays(view.board, view.rack, view.lexicon)

    def static_equity(move) -> float:
        return move.score + leave_value(remaining_letters(view.rack, move.placements))

    expected_value = max(static_equity(move) for move in plays)
    assert static_equity(best) == pytest.approx(expected_value)