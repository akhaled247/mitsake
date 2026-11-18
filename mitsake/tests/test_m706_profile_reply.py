import sys
import math

import pytest

from scrabble_engine.agents import SearchAgent
from scrabble_engine.agents import _depth2_reply_temperature
from scrabble_engine.game import Game
from scrabble_engine.evaluate import equity
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import (
    _native_reply_policy_args,
    native_list_plays,
    native_softmax_action_probability,
)
from scrabble_engine.repo_layout import AI_VAULT_ROOT

pytest.importorskip("scrabble_native")


@pytest.mark.parametrize(
    ("mode", "native_tau", "expected_temperature"),
    [
        ("equity_softmax_hasty_stream", -2.0, 2.0),
        ("equity_softmax_simming_stream", -3.0, 6.0),
    ],
)
def test_m706_profile_reply_modes_are_native_depth2_only(
    mode, native_tau, expected_temperature, monkeypatch
):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    agent = SearchAgent(
        seed=706,
        candidates=12,
        trials=2,
        rollout_depth=2,
        rollout_depth_ms_cap=500.0,
        exact_endgame=False,
        candidate_pool="equity_score_union",
        reply_eval=mode,
    )

    assert _native_reply_policy_args(agent) == (sys.maxsize, native_tau)
    assert agent._rust_rollout_eligible()
    assert expected_temperature in (2.0, 6.0)


@pytest.mark.parametrize(
    ("mode", "expected_temperature"),
    [
        ("equity_softmax_hasty_stream", 2.0),
        ("equity_softmax_simming_stream", 6.0),
    ],
)
def test_m706_python_reply_fallback_uses_frozen_profile_temperature(
    mode, expected_temperature
):
    assert _depth2_reply_temperature(mode, 20, 10.0) == expected_temperature
    assert _depth2_reply_temperature(mode, 0, 10.0) == expected_temperature


@pytest.mark.parametrize(
    ("bag", "placed", "expected"),
    [(13, 3, 6.0), (12, 3, 4.0), (9, 1, 4.0), (0, 0, 4.0)],
)
def test_m706_shared_phase_control_keeps_existing_boundary(bag, placed, expected):
    assert _depth2_reply_temperature(
        "equity_softmax_phase_stream", bag - placed, 10.0
    ) == expected


@pytest.mark.parametrize(
    "mode", ["equity_softmax_hasty_stream", "equity_softmax_simming_stream"]
)
def test_m706_profile_reply_mode_returns_legal_native_search_move(mode, monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    opening = Game.load(
        str(AI_VAULT_ROOT / "experiments" / "sample_opening.json"), lexicon
    )
    view = opening.public_view(0)
    agent = SearchAgent(
        seed=706,
        candidates=12,
        trials=2,
        rollout_depth=2,
        rollout_depth_ms_cap=500.0,
        exact_endgame=False,
        candidate_pool="equity_score_union",
        reply_eval=mode,
    )

    move = agent.choose(view)
    legal = native_list_plays(view.board, view.rack, view.lexicon)
    assert move.placement_key() in {candidate.placement_key() for candidate in legal}
    assert agent.last_stats is not None
    assert agent.last_stats.depth2_trials_full > 0


@pytest.mark.parametrize("temperature", [2.0, 4.0, 6.0])
def test_m706_frozen_temperature_probability_matches_independent_equity_oracle(
    temperature,
):
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    opening = Game.load(
        str(AI_VAULT_ROOT / "experiments" / "sample_opening.json"), lexicon
    )
    view = opening.public_view(0)
    plays = native_list_plays(view.board, view.rack, view.lexicon)
    values = [
        equity(view.board, view.rack, move, lexicon_name=view.lexicon.name)
        for move in plays
    ]
    maximum = max(values)
    weights = [math.exp((value - maximum) / temperature) for value in values]
    denominator = math.fsum(weights)

    for move, weight in zip(plays[:5], weights[:5]):
        actual, legal_count = native_softmax_action_probability(
            view.board, view.rack, move, view.lexicon, temperature
        )
        assert legal_count == len(plays)
        assert actual == pytest.approx(weight / denominator, abs=1e-12)
