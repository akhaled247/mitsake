from __future__ import annotations

from scrabble_engine.agents import SearchAgent, _rank_search_candidates
from scrabble_engine.evaluate import equity
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays, tie_key
from scrabble_engine.search_sampling import stable_candidate_id


def _rust_debug_placement_id(move):
    placed = sorted(
        (p.row, p.col, ord(p.letter.upper()) - ord("A"), p.is_blank)
        for p in move.placements
    )
    values = [f"({row}, {col}, {letter}, {str(blank).lower()})" for row, col, letter, blank in placed]
    return "[" + ", ".join(values) + "]"


def test_fill12_support_has_exact_deterministic_width_and_preserves_seed_sets():
    lexicon = get_cached_lexicon(default_lexicon_path())
    for seed in (7000201, 7000202, 7000203):
        game = Game.new(lexicon, seed=seed)
        view = game.public_view()
        plays = generate_plays(view.board, view.rack, lexicon)
        rank_equity = lambda move: (
            equity(view.board, view.rack, move, lexicon_name=lexicon.name),
            move.score,
            tie_key(move),
        )
        rank_score = lambda move: (move.score, tie_key(move))
        by_equity = sorted(plays, key=rank_equity, reverse=True)
        by_score = sorted(plays, key=rank_score, reverse=True)
        expected_ids = {stable_candidate_id(move) for move in by_equity[:4] + by_score[:8]}
        seed_ids = set(expected_ids)
        expected_ids.update(stable_candidate_id(move) for move in by_equity)
        ranked = _rank_search_candidates(
            plays, view, candidates=12, candidate_pool="equity4_score8_fill12"
        )
        assert len(ranked) == min(12, len(plays))
        ranked_ids = {stable_candidate_id(move) for move in ranked}
        assert ranked_ids <= expected_ids
        assert seed_ids <= ranked_ids
        assert ranked == sorted(ranked, key=rank_equity, reverse=True)


def test_compute_capped_broad_pool_has_eight_unique_actions():
    lexicon = get_cached_lexicon(default_lexicon_path())
    game = Game.new(lexicon, seed=7000206)
    view = game.public_view()
    plays = generate_plays(view.board, view.rack, lexicon)
    ranked = _rank_search_candidates(
        plays, view, candidates=8, candidate_pool="equity4_score4_fill8"
    )
    assert len(ranked) == min(8, len(plays))
    assert len({stable_candidate_id(move) for move in ranked}) == len(ranked)


def test_m700_native_depth2_arms_are_legal_and_complete_frozen_trials(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    lexicon = get_cached_lexicon(default_lexicon_path())
    game = Game.new(lexicon, seed=7000204)
    view = game.public_view()
    plays = generate_plays(view.board, view.rack, lexicon)
    assert len(plays) >= 8
    for name, candidates, trials, pool, expected_trials in (
        ("control", 6, 4, "equity", 24),
        ("treatment", 8, 3, "equity4_score4_fill8", 24),
    ):
        agent = SearchAgent(
            seed=7000205,
            candidates=candidates,
            trials=trials,
            exact_endgame=True,
            rollout_depth=2,
            rollout_depth_ms_cap=6000.0,
            candidate_pool=pool,
            reply_eval="max_score",
        )
        move = agent.choose(view)
        assert move.placement_key() in {candidate.placement_key() for candidate in plays}
        stats = agent.last_stats
        assert stats is not None, name
        assert stats.depth2_trials_full == expected_trials, name
        assert stats.depth2_trials_fallback_depth1 == 0, name
        assert not stats.depth2_cap_hit, name
        assert sum(len(times) for times in stats.depth2_candidate_trial_elapsed_ms) == expected_trials, name
        assert all(value > 0.0 for times in stats.depth2_candidate_trial_elapsed_ms for value in times), name
        if name == "treatment":
            expected = _rank_search_candidates(
                plays, view, candidates=8, candidate_pool=pool
            )
            assert stats.depth2_candidate_root_ids == [
                _rust_debug_placement_id(move) for move in expected
            ]


def test_candidate_trial_cost_telemetry_covers_shared_rack_world_path(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    lexicon = get_cached_lexicon(default_lexicon_path())
    game = Game.new(lexicon, seed=7000207)
    view = game.public_view()
    plays = generate_plays(view.board, view.rack, lexicon)
    assert len(plays) >= 8
    agent = SearchAgent(
        seed=7000208,
        candidates=8,
        trials=2,
        exact_endgame=True,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        candidate_pool="equity4_score4_fill8",
        reply_eval="max_score",
        pair_trial_samples=True,
    )
    move = agent.choose(view)
    assert move.placement_key() in {candidate.placement_key() for candidate in plays}
    stats = agent.last_stats
    assert stats is not None
    assert stats.depth2_trials_full == 16
    assert sum(len(times) for times in stats.depth2_candidate_trial_elapsed_ms) == 16
