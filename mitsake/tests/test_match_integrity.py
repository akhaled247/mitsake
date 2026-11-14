"""Turn guard and match-evaluation integrity.

The 120-turn cap is a safety guard. It is not a WESPA end condition.
`turn_limit` does not settle racks and is excluded from win/spread aggregates.
"""

import json

from scrabble_engine.game import Game, play_match
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.match_eval import main, play_series_recorded
from scrabble_engine.moves import pass_move


class _Pass:
    def choose(self, _view):
        return pass_move()


def test_turn_guard_stops_without_rack_settlement():
    game = Game.new(Lexicon(["AT", "TA"]), seed=1)
    before_scores = list(game.scores)
    play_match(game, lambda _player: _Pass(), max_turns=2)
    assert game.over is True
    assert game.end_reason == "turn_limit"
    assert game.consecutive_zeros == 2
    assert game.scores == before_scores
    assert game.adjustment is None
    assert len(game.history) == 2


def test_six_passes_end_under_the_guard():
    game = Game.new(Lexicon(["AT", "TA"]), seed=1)
    play_match(game, lambda _player: _Pass(), max_turns=20)
    assert game.end_reason == "six_zeros"
    assert len(game.history) == 6
    assert game.adjustment["mode"] == "six_zeros"


def test_optional_turn_observer_records_actual_transitions_without_hidden_tiles():
    game = Game.new(Lexicon(["AT", "TA"]), seed=17)
    rows = []
    play_match(
        game,
        lambda _player: _Pass(),
        max_turns=2,
        turn_observer=rows.append,
    )

    assert [row["turn_index"] for row in rows] == [0, 1]
    assert [row["player"] for row in rows] == [0, 1]
    assert all(row["move_kind"] == "pass" for row in rows)
    assert rows[0]["scores_after"] == rows[1]["scores_before"]
    assert rows[0]["board_after"] == rows[1]["board_before"]
    assert all(row["move_score"] == 0 for row in rows)
    assert all(len(row["board_after"]) == 15 for row in rows)
    assert not any("rack" in key.lower() and "size" not in key.lower() for row in rows for key in row)
    assert not any("bag_tiles" in key.lower() or "opponent_rack" in key.lower() for row in rows for key in row)


def test_turn_observer_can_capture_only_selected_actors_rack():
    from scrabble_engine.tiles import rack_token

    game = Game.new(Lexicon(["AT", "TA"]), seed=17)
    expected_rack = rack_token(game.racks[0])
    rows = []
    play_match(
        game,
        lambda _player: _Pass(),
        max_turns=2,
        turn_observer=rows.append,
        rack_capture_player=0,
    )

    assert "acting_rack_before" in rows[0]
    assert rows[0]["acting_rack_before"] == expected_rack
    assert "acting_rack_before" not in rows[1]
    assert not any("opponent_rack" in key.lower() for row in rows for key in row)


def test_turn_observer_can_capture_macondo_actor_rack_without_exposing_it_to_agent():
    from scrabble_engine.game import PublicView
    from scrabble_engine.tiles import rack_token

    game = Game.new(Lexicon(["AT", "TA"]), seed=19)
    expected_rack = rack_token(game.racks[1])
    rows = []
    received_views = []

    class _ViewCheckingPass:
        def choose(self, view):
            received_views.append(view)
            assert isinstance(view, PublicView)
            assert not hasattr(view, "opponent_rack")
            return pass_move()

    play_match(
        game,
        lambda _player: _ViewCheckingPass(),
        max_turns=2,
        turn_observer=rows.append,
        rack_capture_player=1,
    )

    assert len(received_views) == 2
    assert "acting_rack_before" not in rows[0]
    assert rows[1]["acting_rack_before"] == expected_rack
    assert not any("opponent_rack" in key.lower() for row in rows for key in row)


def test_turn_observer_does_not_change_game_transitions():
    from scrabble_engine.agents import GreedyAgent

    lexicon = Lexicon(["AT", "TA", "ATE", "EAT", "TEA"])
    baseline = Game.new(lexicon, seed=31)
    observed = Game.new(lexicon, seed=31)
    play_match(baseline, lambda _player: GreedyAgent())
    events = []
    play_match(observed, lambda _player: GreedyAgent(), turn_observer=events.append)

    assert events
    assert baseline.history == observed.history
    assert baseline.scores == observed.scores
    assert baseline.board.fingerprint() == observed.board.fingerprint()
    assert baseline.racks == observed.racks
    assert baseline.bag == observed.bag


def test_truncated_games_stay_out_of_the_aggregate(tmp_path, monkeypatch):
    monkeypatch.delenv("SCRABBLE_NATIVE", raising=False)
    path = tmp_path / "tiny.txt"
    path.write_text("at\nta\n", encoding="utf-8")
    report = play_series_recorded(
        str(path),
        "random",
        "random",
        2,
        5,
        max_turns=1,
    )
    assert report["scheduled_games"] == 2
    assert report["truncated_games"] == 2
    assert report["games"] == 0
    assert report["wins"] == 0
    assert report["mean_spread"] is None
    assert report["movegen_backend"] == "python"
    assert report["max_turns"] == 1
    assert [row["truncated"] for row in report["games_detail"]] == [True, True]
    assert [row["end_reason"] for row in report["games_detail"]] == ["turn_limit", "turn_limit"]
    assert [row["pairing_key"] for row in report["games_detail"]] == [5, 6]
    assert [row["agent_a_starts"] for row in report["games_detail"]] == [True, False]
    assert report["lexicon"] == "tiny"
    assert report["lexicon_size"] == 2
    assert report["search_reply_eval"] == "max_score"
    assert report["search_rollout_utility"] == "legacy"


def test_completed_summary_matches_per_game_rows(tmp_path, monkeypatch):
    monkeypatch.delenv("SCRABBLE_NATIVE", raising=False)
    path = tmp_path / "tiny.txt"
    path.write_text("at\nta\n", encoding="utf-8")
    report = play_series_recorded(str(path), "greedy", "greedy", 2, 3, max_turns=30)
    finished = [row for row in report["games_detail"] if not row["truncated"]]
    assert report["truncated_games"] == 0
    assert report["games"] == len(finished) == 2
    assert report["wins"] + report["draws"] + report["losses"] == report["games"]
    assert report["mean_spread"] == sum(row["spread_a"] for row in finished) / len(finished)
    assert [row["seed"] for row in finished] == [3, 4]


def test_json_out_refuses_duplicate_path(tmp_path, monkeypatch):
    monkeypatch.delenv("SCRABBLE_NATIVE", raising=False)
    lexicon = tmp_path / "tiny.txt"
    lexicon.write_text("at\nta\n", encoding="utf-8")
    destination = tmp_path / "out.json"
    args = [
        "--agent-a",
        "greedy",
        "--agent-b",
        "greedy",
        "--games",
        "1",
        "--seed",
        "1",
        "--lexicon",
        str(lexicon),
        "--max-turns",
        "30",
        "--json-out",
        str(destination),
    ]
    assert main(args) == 0
    first = destination.read_text(encoding="utf-8")
    assert json.loads(first)["games"] == 1
    assert not destination.with_name(destination.name + ".partial").exists()
    assert main(args) == 2
    assert destination.read_text(encoding="utf-8") == first
    assert main(args + ["--overwrite"]) == 0
    assert json.loads(destination.read_text(encoding="utf-8"))["scheduled_games"] == 1
