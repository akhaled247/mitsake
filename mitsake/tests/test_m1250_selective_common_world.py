"""M1250: selective extra common-world trials for leading depth-one roots."""

from __future__ import annotations


def _opening_view():
    from scrabble_engine.agents import GreedyAgent
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon

    lexicon = get_cached_lexicon(default_lexicon_path())
    game = Game.new(lexicon, seed=125000001)
    greedy = GreedyAgent()
    for _ in range(4):
        game.apply(greedy.choose(game.public_view()))
    return game.public_view(game.turn)


def _agent(extra_roots: int):
    from scrabble_engine.agents import SearchAgent

    return SearchAgent(
        seed=125000001,
        candidates=6,
        trials=4,
        rollout_depth=1,
        pair_trial_samples=True,
        pair_trial_extra_roots=extra_roots,
        total_decision_deadline_ms=3_000.0,
    )


def test_m1250_three_extra_roots_add_exactly_three_shared_trials(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    from scrabble_engine.moves import generate_plays

    view = _opening_view()
    control = _agent(0)
    treatment = _agent(3)
    control_move = control.choose(view)
    treatment_move = treatment.choose(view)

    legal = {move.placement_key() for move in generate_plays(view.board, view.rack, view.lexicon)}
    assert control_move is not None and control_move.placement_key() in legal
    assert treatment_move is not None and treatment_move.placement_key() in legal
    assert control.last_stats is not None and control.last_stats.completed_trials == 24
    assert treatment.last_stats is not None and treatment.last_stats.completed_trials == 27
    assert treatment.last_stats.to_dict()["completed_trials"] == 27


def test_m1250_extra_roots_require_paired_depth_one_rust(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    import pytest
    from scrabble_engine.agents import SearchAgent

    with pytest.raises(ValueError, match="requires Rust, paired sampling, depth 1"):
        SearchAgent(seed=1, candidates=6, trials=4, rollout_depth=1, pair_trial_extra_roots=3)
    with pytest.raises(ValueError, match="requires Rust, paired sampling, depth 1"):
        SearchAgent(
            seed=1,
            candidates=6,
            trials=4,
            rollout_depth=2,
            pair_trial_samples=True,
            pair_trial_extra_roots=3,
        )


def test_m1250_runner_uses_fresh_preregistered_cohort():
    from scripts import m1250_common_world_selective_confirmation as runner

    runner.configure()
    assert runner.screen.EXPERIMENT_ID == "M1250"
    assert runner.screen.COHORT == tuple(("M1250", seed) for seed in range(20302659, 20302683))
    assert runner.screen.CONTROL_TRIALS == 4
    assert runner.screen.TREATMENT_TRIALS == 4
    assert runner.screen.PAIR_TRIAL_EXTRA_ROOTS == 3


def test_m1251_runner_matches_two_second_clock_and_uses_fresh_cohort():
    from scripts import m1251_common_world_selective_confirmation as runner

    runner.configure()
    assert runner.screen.EXPERIMENT_ID == "M1251"
    assert runner.screen.COHORT == tuple(("M1251", seed) for seed in range(20302683, 20302707))
    assert runner.screen.ROOT_DECISION_MS == 2000.0
    assert runner.screen.PAIR_TRIAL_EXTRA_ROOTS == 3
