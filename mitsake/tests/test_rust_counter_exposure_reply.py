"""Tests for opt-in O02 counter-exposure opponent reply reranking."""
from __future__ import annotations

import inspect
import time

import pytest

from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays, pass_move
from scrabble_engine.native_bridge import (
    _ensure_trie,
    _rack_counts,
    pack_board_cells,
    native_rank_search_candidates,
)
from scrabble_engine.tiles import DISTRIBUTION, LETTERS, Tile

pytest.importorskip("scrabble_native")


def _lexicon():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    return lex


def _kwargs(seed: int = 1, **overrides):
    base = dict(
        seed=seed,
        candidates=6,
        trials=4,
        rollout_depth=1,
        rollout_depth_ms_cap=2500.0,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        candidate_pool="equity",
        reply_eval="max_score",
        rollout_utility="legacy",
        reject_score_sacrifice_override=True,
        total_decision_deadline_ms=5000.0,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
    )
    base.update(overrides)
    return base


def _opening_view(seed: int):
    lex = _lexicon()
    game = Game.new(lex, seed=seed)
    for _ in range(3):
        view = game.public_view()
        ranked = native_rank_search_candidates(
            view, candidates=1, candidate_pool="equity"
        )
        game.apply(ranked[0])
    return game.public_view()


def _counts_from_tokens(tokens) -> list[int]:
    counts = [0] * 27
    for token in tokens:
        if token == "?":
            counts[26] += 1
        else:
            counts[LETTERS.index(token.upper())] += 1
    return counts


def test_counter_exposure_default_off_and_validation(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    assert (
        inspect.signature(SearchAgent.__init__)
        .parameters["reply_counter_exposure"]
        .default
        is False
    )
    kwargs = _kwargs()
    assert SearchAgent(**kwargs).reply_counter_exposure is False
    agent = SearchAgent(**kwargs, reply_counter_exposure=True)
    assert agent.reply_counter_exposure is True
    with pytest.raises(ValueError):
        SearchAgent(
            **{**kwargs, "reply_eval": "max_equity"},
            reply_counter_exposure=True,
        )
    with pytest.raises(ValueError):
        SearchAgent(
            **kwargs,
            reply_counter_exposure=True,
            pair_trial_samples=True,
        )
    with pytest.raises(ValueError):
        SearchAgent(
            **kwargs,
            reply_counter_exposure=True,
            early_rack_board_same_rack_correction=True,
        )


def test_counter_exposure_default_parity_and_determinism(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    view = _opening_view(1001000521)
    first = SearchAgent(**_kwargs(seed=1001000521))
    second = SearchAgent(**_kwargs(seed=1001000521))
    move_first = first.choose(view)
    move_second = second.choose(view)
    assert move_first.placement_key() == move_second.placement_key()
    assert first.rng.getstate() == second.rng.getstate()
    stats = first.last_stats
    assert stats is not None
    assert stats.counter_exposure_active is False
    assert stats.counter_exposure_reply_trials == 0
    assert stats.counter_exposure_root_switches == 0

    cand_a = SearchAgent(
        **_kwargs(seed=1001000521), reply_counter_exposure=True
    )
    cand_b = SearchAgent(
        **_kwargs(seed=1001000521), reply_counter_exposure=True
    )
    move_a = cand_a.choose(view)
    move_b = cand_b.choose(view)
    assert move_a.placement_key() == move_b.placement_key()
    assert cand_a.rng.getstate() == cand_b.rng.getstate()
    sa = cand_a.last_stats
    assert sa is not None
    assert sa.counter_exposure_active is True
    assert sa.counter_exposure_reply_trials == 24
    assert sa.counter_exposure_root_comparisons == 1
    assert sa.counter_exposure_counter_racks == 48
    assert sa.counter_exposure_fallback is False
    assert sa.counter_exposure_reply_switches > 0
    assert cand_a.cumulative_counter_exposure_reply_trials == 24
    assert cand_a.cumulative_counter_exposure_root_comparisons == 1


def test_counter_exposure_inactive_below_bag_scope_parity(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    lex = _lexicon()
    game = Game.new(lex, seed=1001000522)
    while len(game.bag) >= 20 and game.end_reason is None:
        view = game.public_view()
        ranked = native_rank_search_candidates(
            view, candidates=1, candidate_pool="equity"
        )
        if not ranked:
            break
        game.apply(ranked[0])
    view = game.public_view()
    assert view.bag_count < 20
    base = SearchAgent(**_kwargs(seed=1001000522))
    cand = SearchAgent(
        **_kwargs(seed=1001000522), reply_counter_exposure=True
    )
    move_base = base.choose(view)
    move_cand = cand.choose(view)
    assert move_base.placement_key() == move_cand.placement_key()
    assert base.rng.getstate() == cand.rng.getstate()
    assert base.last_stats.counter_exposure_active is False
    assert cand.last_stats.counter_exposure_active is False
    assert cand.last_stats.counter_exposure_reply_trials == 0


def test_counter_exposure_deadline_fallback(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    view = _opening_view(1001000523)
    agent = SearchAgent(
        **_kwargs(
            seed=1001000523,
            total_decision_deadline_ms=250.0,
            search_decision_deadline_reserve_ms=100.0,
        ),
        reply_counter_exposure=True,
    )
    started = time.perf_counter()
    move = agent.choose(view)
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    assert move is not None and move.kind in ("play", "exchange", "pass")
    stats = agent.last_stats
    assert stats is not None
    assert stats.counter_exposure_active is True
    assert stats.counter_exposure_fallback is True
    assert elapsed_ms < 1000.0


def test_counter_exposure_private_rack_partition_invariance(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    import scrabble_native

    lex = _lexicon()
    seed = 1001000524
    view = _opening_view(seed)
    plays = generate_plays(view.board, view.rack, view.lexicon)
    chosen_play = next(
        play
        for play in plays
        if 2 <= len(play.placements) <= 6 and play.kind == "play"
    )
    placements = [
        (
            int(p.row),
            int(p.col),
            LETTERS.index(p.letter.upper()),
            bool(p.is_blank),
        )
        for p in chosen_play.placements
    ]
    placement_counts = [0] * 27
    for _, _, letter_idx, is_blank in placements:
        placement_counts[26 if is_blank else letter_idx] += 1

    board_before_counts = [0] * 27
    for row in view.board.grid:
        for tile in row:
            if tile is not None:
                board_before_counts[26 if tile.is_blank else LETTERS.index(tile.letter)] += 1
    total_counts = [0] * 27
    for idx, letter in enumerate(LETTERS):
        total_counts[idx] = DISTRIBUTION[letter]
    total_counts[26] = DISTRIBUTION["?"]
    board_after_counts = [
        board_before_counts[i] + placement_counts[i] for i in range(27)
    ]

    unseen_pool: list[str] = []
    for token, count in sorted(view.unseen.items()):
        if token == "?":
            unseen_pool.extend(["?",] * int(count))
        else:
            unseen_pool.extend([token.upper(),] * int(count))
    opponent_tokens = unseen_pool[:7]
    opponent_counts = _counts_from_tokens(opponent_tokens)
    pool_counts = [
        total_counts[i] - board_after_counts[i] - opponent_counts[i]
        for i in range(27)
    ]
    assert all(count >= 0 for count in pool_counts)
    leave_size = 7 - len(placements)
    pool_tokens = []
    for idx in range(26):
        pool_tokens.extend([LETTERS[idx]] * pool_counts[idx])
    pool_tokens.extend(["?",] * pool_counts[26])
    assert len(pool_tokens) >= leave_size * 2
    leave_a = pool_tokens[:leave_size]
    leave_b = list(reversed(pool_tokens))[:leave_size]
    assert sorted(leave_a) != sorted(leave_b)

    def partition(leave_tokens):
        rack_counts = list(placement_counts)
        for idx, value in enumerate(_counts_from_tokens(leave_tokens)):
            rack_counts[idx] += value
        unseen_counts = [
            total_counts[i] - board_before_counts[i] - rack_counts[i]
            for i in range(27)
        ]
        unseen = []
        for idx in range(26):
            if unseen_counts[idx]:
                unseen.append((LETTERS[idx], int(unseen_counts[idx])))
        if unseen_counts[26]:
            unseen.append(("?", int(unseen_counts[26])))
        return rack_counts, unseen

    rack_a, unseen_a = partition(leave_a)
    rack_b, unseen_b = partition(leave_b)
    board_cells = pack_board_cells(view.board)
    result_a = scrabble_native.diagnostic_counter_exposure_reply(
        board_cells,
        rack_a,
        unseen_a,
        placements,
        opponent_tokens,
        seed,
    )
    result_b = scrabble_native.diagnostic_counter_exposure_reply(
        board_cells,
        rack_b,
        unseen_b,
        placements,
        opponent_tokens,
        seed,
    )
    assert result_a == result_b
    assert result_a[0] is not None
    assert result_a[3] == 2
