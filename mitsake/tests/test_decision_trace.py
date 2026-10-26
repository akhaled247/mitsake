"""EX-026: diagnostics stay off the champion path unless opted in."""

import json
import random

import pytest

from scrabble_engine.agents import (
    HeuristicAgent,
    SearchAgent,
    _sample_tiles,
    diagnostic_shared_trial_racks,
    evaluate_candidates_on_racks,
)
from scrabble_engine.decision_trace import (
    CandidateRecord,
    TrialRecord,
    ablation_selected,
    champion_selected_index,
    component_delta,
)
from scrabble_engine.evaluate import equity, tie_key
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import generate_plays, generate_plays_max_score, notation
from scrabble_engine.tiles import Tile
from scrabble_engine.public_json import public_state

WORDS = Lexicon(["AT", "TA", "ATE", "EAT", "TEA", "ETA", "CAT", "HAT", "ACT", "AA", "HI", "THE", "HER"])


def _opening():
    game = Game.new(WORDS, seed=0)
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


def test_trace_disabled_matches_enabled_choice_and_rng():
    _, view = _opening()
    off = SearchAgent(seed=5, candidates=3, trials=2, exact_endgame=False, decision_trace=False)
    on = SearchAgent(seed=5, candidates=3, trials=2, exact_endgame=False, decision_trace=True)
    move_off = off.choose(view)
    move_on = on.choose(view)
    assert move_off.placement_key() == move_on.placement_key()
    assert off.rng.getstate() == on.rng.getstate()
    assert off.last_decision_trace is None
    assert on.last_decision_trace is not None
    assert on.last_decision_trace.research_artifact is True
    assert on.last_decision_trace.selected_notation == notation(view.board, move_on)
    assert on.last_decision_trace.formula == "score - reply_score + leave"


def test_repeated_trace_is_deterministic():
    _, view = _opening()
    first = SearchAgent(seed=5, candidates=3, trials=2, exact_endgame=False, decision_trace=True)
    second = SearchAgent(seed=5, candidates=3, trials=2, exact_endgame=False, decision_trace=True)
    assert first.choose(view).placement_key() == second.choose(view).placement_key()
    assert first.last_decision_trace.to_dict() == second.last_decision_trace.to_dict()


def test_equal_utilities_keep_the_earlier_equity_candidate(monkeypatch):
    def _constant(*_args, **_kwargs):
        return 4.0

    monkeypatch.setattr("scrabble_engine.agents._rollout_trial_value", _constant)
    _, view = _opening()
    agent = SearchAgent(seed=1, candidates=4, trials=2, exact_endgame=False, decision_trace=True)
    move = agent.choose(view)
    plays = generate_plays(view.board, view.rack, view.lexicon)
    equity_best = max(plays, key=lambda item: (equity(view.board, view.rack, item), item.score, tie_key(item)))
    assert move.placement_key() == equity_best.placement_key()
    trace = agent.last_decision_trace
    assert trace.equity_best_selected is True
    assert trace.selected_index == 0
    assert trace.extras["rollout_index"] == 0
    assert champion_selected_index([4.0, 4.0, 9.0]) == 2
    assert champion_selected_index([5.0, 5.0]) == 0


def test_legacy_reply_matches_max_score_and_utility_arithmetic():
    _, view = _opening()
    agent = SearchAgent(seed=9, candidates=2, trials=1, exact_endgame=False, decision_trace=True)
    agent.choose(view)
    trace = agent.last_decision_trace
    sampled = _sample_tiles(view.unseen, view.opponent_rack_size, random.Random(9))
    plays = generate_plays(view.board, view.rack, view.lexicon)
    ranked = sorted(plays, key=lambda item: (equity(view.board, view.rack, item), item.score, tie_key(item)), reverse=True)
    move = ranked[0]
    after = view.board.copy()
    for placement in move.placements:
        after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
    reply = generate_plays_max_score(after, sampled, view.lexicon).max_score
    trial = trace.candidates[0].trials[0]
    candidate = trace.candidates[0]
    assert trial.reply_score == reply
    assert candidate.score - trial.reply_score + candidate.leave == pytest.approx(trial.utility)
    assert trial.sampled_unseen_multiset == "".join(sorted("?" if tile.is_blank else tile.letter for tile in sampled))


def _candidate(index: int, score: int, leave: float, reply: float, exposure: float = 0.0) -> CandidateRecord:
    utility = score - reply + leave
    trial = TrialRecord(0, "abc", "A", reply, utility, "legacy")
    return CandidateRecord(
        candidate_index=index,
        stable_id=index,
        notation=f"M{index}",
        equity_rank=index + 1,
        equity=score + leave - exposure,
        score=score,
        leave=leave,
        exposure=exposure,
        trials=[trial],
        mean_utility=utility,
        mean_reply=reply,
        final_rank=0,
    )


def test_component_delta_and_ablation_are_not_a_new_policy():
    equity_best = _candidate(0, 20, 1.0, 10.0, exposure=3.0)
    chosen = _candidate(1, 14, 2.0, 2.0, exposure=0.0)
    delta = component_delta(chosen, equity_best)
    assert delta["immediate_score"] == -6
    assert delta["leave"] == pytest.approx(1.0)
    assert delta["exposure"] == pytest.approx(-3.0)
    assert delta["mean_reply"] == pytest.approx(-8.0)
    assert delta["mean_utility"] == pytest.approx(3.0)
    assert ablation_selected([equity_best, chosen], "actual") == 1
    assert ablation_selected([equity_best, chosen], "drop_reply") == 0
    assert ablation_selected([equity_best, chosen], "hold_reply") == 0
    assert ablation_selected([equity_best, chosen], "drop_exposure") == 1
    assert champion_selected_index([11.0, 11.0]) == 0


def test_shared_racks_do_not_touch_agent_or_game_rng():
    game, view = _opening()
    agent = SearchAgent(seed=3, candidates=2, trials=2, exact_endgame=False)
    agent_state = agent.rng.getstate()
    game_state = game.rng.getstate()
    bag = list(game.bag)
    racks = diagnostic_shared_trial_racks(view.unseen, view.opponent_rack_size, 2, 12345)
    assert agent.rng.getstate() == agent_state
    assert game.rng.getstate() == game_state
    assert [tile.token() for tile in game.bag] == [tile.token() for tile in bag]
    plays = generate_plays(view.board, view.rack, view.lexicon)[:2]
    means = evaluate_candidates_on_racks(view, plays, racks)
    assert len(means) == 2
    assert agent.rng.getstate() == agent_state
    assert [tile.token() for tile in game.bag] == [tile.token() for tile in bag]


def test_public_views_do_not_include_the_trace_or_the_hidden_rack():
    game, view = _opening()
    hidden = "".join(sorted(tile.token() for tile in game.racks[1]))
    agent = SearchAgent(seed=2, candidates=2, trials=1, exact_endgame=False, decision_trace=True)
    agent.choose(view)
    assert agent.last_decision_trace is not None
    assert "last_decision_trace" not in game.public_view().__slots__
    state = public_state(game)
    blob = json.dumps(state)
    assert "research_artifact" not in blob
    assert "sampled_unseen_multiset" not in blob
    assert "decision_trace" not in blob
    assert hidden not in blob
    saved = game.to_dict()
    assert "research_artifact" not in json.dumps(saved)
    assert HeuristicAgent().choose(view).kind == "play"
