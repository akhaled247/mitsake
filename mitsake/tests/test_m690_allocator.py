from __future__ import annotations

import random
from types import SimpleNamespace
import pytest

from scrabble_engine.agents import GreedyAgent, RandomAgent
from scrabble_engine.m690_allocator import (
    SAMPLE_BUDGET, paired_successive_halving, reference_action_stable,
    simple_regret, ucb1_allocation,
)
from scrabble_engine.endgame import _clone_for_search
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m683_rollout import physical_assignment
from scrabble_engine.m690_rollout import (
    _scenario_seed, compare_allocators_on_position,
    public_two_decision_reward, top_four_public_actions,
)
import scrabble_engine.m690_rollout as m690_rollout
from scrabble_engine.endgame import _utility
from scrabble_engine.moves import pass_move
from scripts.m690_collect_positions import _phase
from scripts.m690_analyze import analyze, percentile_position_ci
from scrabble_engine.m689_support_search import _tile
from scrabble_engine.native_bridge import native_best_play
from scrabble_engine.moves import generate_plays


def test_m690_pssh_uses_registered_two_stage_fixed_budget():
    outcomes = [
        [10.0 + (i % 3) for i in range(24)],
        [20.0 + (i % 3) for i in range(24)],
        [0.0 + (i % 3) for i in range(24)],
        [1.0 + (i % 3) for i in range(24)],
    ]
    calls = []
    result = paired_successive_halving(
        lambda arm, scenario: calls.append((arm, scenario)) or outcomes[arm][scenario]
    )
    assert len(result.schedule) == SAMPLE_BUDGET
    assert result.schedule[:8] == (0, 1, 2, 3, 0, 1, 2, 3)
    assert calls[:8] == [(0, 0), (1, 0), (2, 0), (3, 0),
                         (0, 1), (1, 1), (2, 1), (3, 1)]
    assert result.sample_counts == (10, 10, 2, 2)
    assert result.selected_arm == 1
    assert len(calls) == SAMPLE_BUDGET
    assert tuple(arm for arm, _scenario in calls) == result.schedule
    assert max(scenario for _arm, scenario in calls) == 9


def test_m690_pssh_reads_only_the_requested_exploration_samples():
    base = [[float(arm + index / 100) for index in range(24)] for arm in range(4)]
    altered = [row[:] for row in base]
    for row in altered:
        row[10:] = [1e9] * 14
    first = paired_successive_halving(lambda arm, index: base[arm][index])
    second = paired_successive_halving(lambda arm, index: altered[arm][index])
    assert first == second


def test_m690_pssh_breaks_equal_mean_ties_in_native_action_order():
    result = paired_successive_halving(lambda _arm, _scenario: 0.0)
    assert result.selected_arm == 0
    assert result.sample_counts == (10, 10, 2, 2)


def test_m690_allocators_reject_nonfinite_rollout_rewards():
    with pytest.raises(ValueError, match="must be finite"):
        paired_successive_halving(lambda _arm, scenario: float("nan") if scenario == 0 else 0.0)


def test_m690_ucb1_uses_24_calls_and_samples_each_arm_in_order():
    outcomes = [[float((arm + 1) * (index % 5)) for index in range(24)]
                for arm in range(4)]
    calls = []
    result = ucb1_allocation(
        lambda arm, scenario: calls.append((arm, scenario)) or outcomes[arm][scenario]
    )
    assert len(result.schedule) == SAMPLE_BUDGET
    assert result.schedule[:4] == (0, 1, 2, 3)
    assert sum(result.sample_counts) == SAMPLE_BUDGET
    assert all(count >= 1 for count in result.sample_counts)
    assert len(calls) == SAMPLE_BUDGET
    assert tuple(arm for arm, _scenario in calls) == result.schedule
    assert result.selected_arm == max(range(4), key=lambda arm: result.sample_means[arm])
    assert result == ucb1_allocation(lambda arm, scenario: outcomes[arm][scenario])


def test_m690_rollout_is_public_world_invariant_and_preserves_input():
    lexicon = get_cached_lexicon(default_lexicon_path())
    game = Game.new(lexicon, seed=6901001)
    player = game.turn
    actions = top_four_public_actions(game)
    legal = {move.placement_key() for move in generate_plays(game.board, game.racks[player], lexicon)}
    assert len(actions) == 4
    assert all(action.placement_key() in legal for action in actions)
    action = actions[0]
    alternate = _clone_for_search(game)
    view = alternate.public_view(player)
    opponent, bag = physical_assignment(view.unseen, view.opponent_rack_size, 912345)
    alternate.racks[1 - player] = [_tile(token) for token in opponent]
    alternate.bag = [_tile(token) for token in reversed(bag)]
    alternate.rng = random.Random(7654321)
    alternate.assert_tile_invariant()
    first = public_two_decision_reward(game, action, player=player,
                                       scenario_index=7, seed=6907)
    second = public_two_decision_reward(alternate, action, player=player,
                                        scenario_index=7, seed=6907)
    assert first == second
    assert first == public_two_decision_reward(
        game, action, player=player, scenario_index=7, seed=6907
    )
    game.assert_tile_invariant()
    alternate.assert_tile_invariant()
    assert len(game.history) == 0 and len(alternate.history) == 0


def test_m690_exploration_and_reference_use_disjoint_seed_domains():
    common = ("root-hash", 6909, 0)
    exploration = _scenario_seed(*common, "exploration", 0)
    reference1 = _scenario_seed(*common, "reference", 1)
    reference2 = _scenario_seed(*common, "reference", 2)
    assert len({exploration, reference1, reference2}) == 3
    assert exploration == _scenario_seed(*common, "exploration", 0)


def test_m690_native_reply_matches_python_greedy_maximum_score():
    lexicon = get_cached_lexicon(default_lexicon_path())
    for seed, target_plies in ((6901011, 0), (6901012, 2), (6901013, 4)):
        game = Game.new(lexicon, seed=seed)
        for ply in range(target_plies):
            game.apply(RandomAgent(seed=seed * 10 + ply).choose(game.public_view(game.turn)))
            if game.over:
                break
        view = game.public_view(game.turn)
        python_move = GreedyAgent().choose(view)
        native = native_best_play(game.board, view.rack, lexicon)
        if native.best is None:
            assert python_move.kind in {"exchange", "pass"}
        else:
            assert native.best.score == python_move.score


def test_m690_reference_is_independent_scoring_only_and_checks_stability():
    exploration = [[float(arm + (index % 3) / 100) for index in range(24)]
                   for arm in range(4)]
    sampler = lambda arm, scenario: exploration[arm][scenario]
    pssh = paired_successive_halving(sampler)
    ucb = ucb1_allocation(sampler)
    pssh_choice, ucb_choice = pssh.selected_arm, ucb.selected_arm
    reference1 = [[10.0] * 128, [8.0] * 128, [4.0] * 128, [0.0] * 128]
    reference2 = [[10.1] * 128, [8.1] * 128, [4.1] * 128, [0.1] * 128]
    assert reference_action_stable(reference1, reference2)
    assert pssh.selected_arm == 3
    assert simple_regret(pssh, reference1) == 10.0
    assert (pssh.selected_arm, ucb.selected_arm) == (pssh_choice, ucb_choice)
    unstable = [[0.0] * 128, [20.0] * 128, [4.0] * 128, [0.0] * 128]
    assert not reference_action_stable(reference1, unstable)


def test_m690_integrated_runner_separates_exploration_and_reference(monkeypatch):
    game = Game.new(get_cached_lexicon(default_lexicon_path()), seed=6901021)
    calls = []
    selectors_finished = []

    def pssh_wrapper(sample):
        result = paired_successive_halving(sample)
        selectors_finished.append("pssh")
        return result

    def ucb_wrapper(sample):
        result = ucb1_allocation(sample)
        selectors_finished.append("ucb1")
        return result

    def fake_reward(_game, action, *, player, scenario_index, seed, stream, batch):
        calls.append((stream, batch, action, scenario_index))
        if stream == "reference":
            assert selectors_finished == ["pssh", "ucb1"]
            return float(action * 10 + (batch - 1))
        return float(action * 10 + (scenario_index % 3))

    monkeypatch.setattr(m690_rollout, "paired_successive_halving", pssh_wrapper)
    monkeypatch.setattr(m690_rollout, "ucb1_allocation", ucb_wrapper)
    monkeypatch.setattr(m690_rollout, "public_two_decision_reward", fake_reward)
    result = compare_allocators_on_position(
        game, (0, 1, 2, 3), player=game.turn, seed=1, reference_seed=2,
    )
    assert result.pssh_logical_calls == result.ucb1_logical_calls == 24
    assert result.reference_rollouts == 2 * 4 * 128
    assert 0 < result.unique_exploration_rollouts <= 48
    first_reference = next(i for i, call in enumerate(calls) if call[0] == "reference")
    assert all(call[0] == "exploration" for call in calls[:first_reference])
    assert all(call[0] == "reference" for call in calls[first_reference:])
    assert result.reference_stable


def test_m690_rollout_handles_bag_empty_go_out_terminal():
    lexicon = get_cached_lexicon(default_lexicon_path())
    game = Game.new(lexicon, seed=6901011)
    agents = [RandomAgent(seed=69010110 + player) for player in range(2)]
    go_out = None
    while not game.over:
        if not game.bag:
            legal = generate_plays(game.board, game.racks[game.turn], lexicon)
            go_out = next((move for move in legal
                           if len(move.placements) == len(game.racks[game.turn])), None)
            if go_out is not None:
                break
        game.apply(agents[game.turn].choose(game.public_view(game.turn)))
    assert go_out is not None
    before = len(game.history)
    reward = public_two_decision_reward(game, go_out, player=game.turn,
                                        scenario_index=0, seed=6901011)
    assert isinstance(reward, float)
    assert len(game.history) == before
    game.assert_tile_invariant()


def test_m690_reward_matches_terminal_utility_minus_initial_spread(monkeypatch):
    lexicon = get_cached_lexicon(default_lexicon_path())
    game = Game.new(lexicon, seed=6901001)
    player = game.turn
    initial_spread = game.scores[player] - game.scores[1 - player]
    action = top_four_public_actions(game)[0]
    seen = {}
    original_utility = _utility

    def recording_utility(final_game, root_player):
        seen["game"] = final_game
        seen["player"] = root_player
        return original_utility(final_game, root_player)

    monkeypatch.setattr(m690_rollout, "_utility", recording_utility)
    reward = public_two_decision_reward(
        game, action, player=player, scenario_index=4, seed=6901001,
    )
    assert reward == original_utility(seen["game"], player) - initial_spread
    assert seen["game"].turn in (0, 1)
    seen["game"].assert_tile_invariant()


def test_m690_native_reply_uses_existing_fallback_when_no_play(monkeypatch):
    view = object()
    game = SimpleNamespace(
        board=object(), racks=[[], []], turn=0, lexicon=object(),
        public_view=lambda _player: view,
    )
    expected = pass_move()
    monkeypatch.setattr(m690_rollout, "native_best_play",
                        lambda *_args: SimpleNamespace(best=None, count=0))
    monkeypatch.setattr(m690_rollout, "_fallback_exchange", lambda actual: expected
                        if actual is view else None)
    assert m690_rollout._fixed_max_score_reply(game) == expected


def test_m690_collection_phase_bands_match_preregistration():
    assert _phase(71) == "opening"
    assert _phase(70) == "midgame"
    assert _phase(20) == "midgame"
    assert _phase(19) == "low_bag"
    assert _phase(1) == "low_bag"
    assert _phase(0) is None


def test_m690_bootstrap_is_position_paired_and_deterministic():
    assert percentile_position_ci([2.0] * 12) == (2.0, 2.0)
    result = {
        "status": "HELDOUT_COMPLETE", "completed_roots": 12,
        "stable_reference_roots": 12, "result_sha256": "fixture",
        "rows": [
            {"pssh_regret_reference1": 1.0, "ucb1_regret_reference1": 3.0,
             "pssh_selected_index": 0, "ucb1_selected_index": 1,
             "phase": ("opening", "midgame", "low_bag")[i % 3]}
            for i in range(12)
        ],
    }
    first = analyze(result)
    second = analyze(result)
    assert first == second
    assert first["status"] == "PSSH_LOWER_SIMPLE_REGRET"
    assert first["mean_regret_reduction"] == 2.0
