import copy

import pytest

from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import serialize_view
from scrabble_engine.moves import generate_plays
from scripts.ex043_replay_positions import select_positions


@pytest.fixture
def fixture_data():
    lexicon = get_cached_lexicon(default_lexicon_path())
    game = Game.new(lexicon, seed=1044001)
    view = serialize_view(game.public_view(0))
    search = {
        "event_type": "completed_decision", "seed": 1044001, "game_index": 0,
        "turn_index": 0, "player": 0, "search_seat": 0, "agent_id": "search",
        "decision_elapsed_ms": 25.0, "search_full_decision_wall_ms": 24.0,
        "search_native_call_ms": 15.0, "search_algorithm_elapsed_ms": 17.0,
        "search_fallback_provenance": {"depth2_trials_fallback_depth1": 0},
        "public_view_before": view, "move_before": {"kind": "pass", "placements": [], "exchange": []},
        "board_before": view["board"], "scores_before": view["scores"],
        "bag_count_before": view["bag_count"], "spread_search_before": 0,
        "game_over": False,
    }
    opponent = {
        "event_type": "completed_decision", "seed": 1044001, "game_index": 0,
        "turn_index": 1, "player": 1, "search_seat": 0, "agent_id": "macondo-hasty",
        "decision_elapsed_ms": 12.0, "decision_provenance": {
            "decision_status": "completed", "illegal_candidate_count": 0,
            "helper_bestplay_metric_emitted": False, "fallback_reason": None,
            "helper_bestplay_elapsed_ms": 0.0, "helper_bestplay_elapsed_ns": 0,
            "helper_context_error": "",
        }, "game_over": True,
    }
    panel = {"truncated_games": 0, "games_detail": [{
        "index": 0, "seed": 1044001, "truncated": False,
        "end_reason": "rack_out", "spread_search": -4,
        "mitsake_end_to_end_decision_wall_ms_by_decision": [24.0],
        "macondo_end_to_end_decision_wall_ms_by_decision": [11.0],
        "full_decision_wall_ms_by_decision": [24.0],
        "macondo_bestplay_wall_ms_by_decision": [0.0],
        "macondo_bestplay_context_errors": [""],
    }]}
    return lexicon, panel, [search, opponent]


def test_selects_complete_replayable_loss_position_and_separates_clocks(fixture_data):
    lexicon, panel, events = fixture_data
    out = select_positions(panel, events, lexicon)
    assert out["charged_actor_wall_valid"] is True
    assert out["search_internal_clock_valid"] is True
    assert out["macondo_helper_search_clock_valid"] is False
    row = out["clock_heavy_positions_from_search_losses"][0]
    assert row["action"]["kind"] == "pass"
    assert row["clocks"]["charged_actor_decision_wall_ms"] == 25.0
    assert row["clocks"]["search_native_call_ms"] == 15.0
    assert "board_after" not in row


def test_rejects_incomplete_game_and_hidden_view_fields(fixture_data):
    lexicon, panel, events = fixture_data
    incomplete = copy.deepcopy(panel)
    incomplete["games_detail"][0]["truncated"] = True
    with pytest.raises(ValueError, match="incomplete"):
        select_positions(incomplete, events, lexicon)

    leaked = copy.deepcopy(events)
    leaked[0]["public_view_before"]["opponent_rack"] = ["Z"]
    with pytest.raises(ValueError, match="hidden/private"):
        select_positions(panel, leaked, lexicon)

    leaked_event = copy.deepcopy(events)
    leaked_event[1]["opponent_rack"] = ["Z"]
    with pytest.raises(ValueError, match="hidden/private"):
        select_positions(panel, leaked_event, lexicon)


def test_replay_consumer_checks_observed_play_legality(fixture_data):
    lexicon, panel, events = fixture_data
    event = copy.deepcopy(events[0])
    event["public_view_before"]["rack"] = ["A", "T"]
    view = event["public_view_before"]
    # Build the action from the actual public view so the accepted record is reproducible.
    from scrabble_engine.m692_public_data import deserialize_view
    public = deserialize_view(view, lexicon)
    moves = generate_plays(public.board, public.rack, lexicon)
    assert moves
    legal_move = moves[0]
    event["move_before"] = {
        "kind": "play",
        "placements": [{"row": p.row, "col": p.col, "letter": p.letter,
                        "is_blank": p.is_blank} for p in legal_move.placements],
        "exchange": [], "score": legal_move.score, "words": list(legal_move.words),
    }
    events[0] = event
    select_positions(panel, events, lexicon)

    events[0]["move_before"]["placements"][0]["row"] = 99
    with pytest.raises(ValueError, match="not legal"):
        select_positions(panel, events, lexicon)
