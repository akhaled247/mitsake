"""Asset-free opt-in end-to-end decision wall on play_search_vs_macondo."""

from pathlib import Path

from scrabble_engine.lexicon import Lexicon
from scrabble_engine.macondo_match import play_search_vs_macondo
from scrabble_engine.moves import pass_move

TOY = Lexicon(["AT", "TA"])
WALL_KEYS = (
    "mitsake_end_to_end_decision_wall_ms_by_decision",
    "mitsake_end_to_end_decision_wall_ms_total",
    "macondo_end_to_end_decision_wall_ms_by_decision",
    "macondo_end_to_end_decision_wall_ms_total",
)


class _Clock:
    def __init__(self) -> None:
        self.t = 0.0

    def __call__(self) -> float:
        return self.t


class _DelayedPass:
    def __init__(self, clock: _Clock, delays_s: list[float]) -> None:
        self._clock = clock
        self._delays = iter(delays_s)

    def choose(self, _view):
        self._clock.t += next(self._delays)
        return pass_move()


def _stub_match(monkeypatch, search_agent, macondo_agent, clock=None):
    monkeypatch.setattr(
        "scrabble_engine.macondo_match._search_agent",
        lambda *_a, **_k: search_agent,
    )
    monkeypatch.setattr(
        "scrabble_engine.macondo_match._MacondoAgent",
        lambda *_a, **_k: macondo_agent,
    )
    monkeypatch.setattr(
        "scrabble_engine.macondo_match.search_agent_game_diagnostics",
        lambda _agent: {},
    )
    if clock is not None:
        monkeypatch.setattr(
            "scrabble_engine.macondo_match.time.perf_counter",
            clock,
        )


def test_collect_decision_wall_absent_by_default_and_records_both_seats(monkeypatch):
    clock = _Clock()
    common = dict(
        game_index=0,
        macondo_exe=Path("/unused/macondo"),
        macondo_cwd=Path("/unused"),
        lua_script=None,
        max_turns=4,
        search_candidates=1,
        search_trials=1,
        search_exact_endgame_tile_threshold=0,
    )
    _stub_match(monkeypatch, _DelayedPass(clock, [0.0, 0.0]), _DelayedPass(clock, [0.0, 0.0]))
    default_row = play_search_vs_macondo(TOY, 1, **common)
    assert all(key not in default_row for key in WALL_KEYS)
    clock = _Clock()
    search_agent = _DelayedPass(clock, [0.125, 0.250])
    macondo_agent = _DelayedPass(clock, [0.375, 0.500])
    _stub_match(monkeypatch, search_agent, macondo_agent, clock=clock)
    events = []
    enabled = play_search_vs_macondo(
        TOY,
        1,
        collect_decision_wall=True,
        turn_observer=events.append,
        **common,
    )
    assert [event["player"] for event in events] == [0, 1, 0, 1]
    assert enabled["search_seat"] == 0
    assert enabled["mitsake_end_to_end_decision_wall_ms_by_decision"] == [125.0, 250.0]
    assert enabled["macondo_end_to_end_decision_wall_ms_by_decision"] == [375.0, 500.0]
    assert enabled["mitsake_end_to_end_decision_wall_ms_total"] == 375.0
    assert enabled["macondo_end_to_end_decision_wall_ms_total"] == 875.0
    assert enabled["mitsake_end_to_end_decision_wall_ms_total"] == sum(
        enabled["mitsake_end_to_end_decision_wall_ms_by_decision"]
    )
    assert enabled["macondo_end_to_end_decision_wall_ms_total"] == sum(
        enabled["macondo_end_to_end_decision_wall_ms_by_decision"]
    )


def test_collected_wall_matches_charged_turn_clock_including_view_build(monkeypatch):
    from scrabble_engine.game import Game

    clock = _Clock()
    search_agent = _DelayedPass(clock, [0.125, 0.250])
    macondo_agent = _DelayedPass(clock, [0.375, 0.500])
    _stub_match(monkeypatch, search_agent, macondo_agent, clock=clock)
    original_public_view = Game.public_view

    def delayed_public_view(game):
        clock.t += 0.001
        return original_public_view(game)

    monkeypatch.setattr(Game, "public_view", delayed_public_view)
    events = []
    row = play_search_vs_macondo(
        TOY,
        1,
        collect_decision_wall=True,
        turn_observer=events.append,
        game_index=0,
        macondo_exe=Path("/unused/macondo"),
        macondo_cwd=Path("/unused"),
        lua_script=None,
        max_turns=4,
        search_candidates=1,
        search_trials=1,
        search_exact_endgame_tile_threshold=0,
    )

    for player, key in (
        (row["search_seat"], "mitsake_end_to_end_decision_wall_ms_by_decision"),
        (1 - row["search_seat"], "macondo_end_to_end_decision_wall_ms_by_decision"),
    ):
        event_times = [
            event["decision_elapsed_ms"]
            for event in events
            if event["event_type"] == "completed_decision" and event["player"] == player
        ]
        assert row[key] == event_times
