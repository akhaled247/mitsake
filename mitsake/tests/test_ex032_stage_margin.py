"""EX-032 seed span, gate, and heuristic trajectory. No ENABLE match."""

from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scripts.ex031_stage_margin import assign_stage, champion_defaults_ok, paired_margin
from scripts.ex032_stage_margin import (
    MAIN_INDICES,
    PILOT_INDICES,
    SEED_BASE,
    gate_allows_main,
    game_seed,
    play_heuristic_game,
    projected_main_seconds,
    replay_fingerprints,
    seed_span,
)


def test_seed_span_matches_the_preregistration():
    assert seed_span() == (20261510, 20261527)
    assert [game_seed(index) for index in PILOT_INDICES] == [20261510, 20261511]
    assert [game_seed(index) for index in MAIN_INDICES] == list(range(20261512, 20261528))
    assert len(MAIN_INDICES) == 16
    assert SEED_BASE == 20261510


def test_gate_uses_measured_wall_and_the_safety_factor():
    assert projected_main_seconds(40.0) == (40.0 / 2) * 16 * 1.5
    assert gate_allows_main(40.0) is True
    assert gate_allows_main(100.0) is False
    assert projected_main_seconds(100.0) + 100.0 == 1300.0


def test_champion_defaults_unchanged():
    assert champion_defaults_ok()


def test_stage_bins_stay_locked():
    assert assign_stage(81) == "opening"
    assert assign_stage(80) == "early"
    assert assign_stage(50) == "early"
    assert assign_stage(49) == "middle"
    assert assign_stage(25) == "middle"
    assert assign_stage(24) == "late"
    assert assign_stage(1) == "late"
    assert assign_stage(0) == "bag_empty"


def test_heuristic_trajectory_replays_and_keeps_the_margin_sign():
    lexicon = Lexicon(["AT", "TA", "CAT", "AA", "HAT"])
    played = play_heuristic_game(lexicon, 0)
    assert played["game_seed"] == 20261510
    assert played["trajectory"] == "heuristic_heuristic"
    assert replay_fingerprints(lexicon, 0) == [row["fingerprint"] for row in played["rows"]]
    assert all(row["trajectory_seat"] == "heuristic" for row in played["rows"])
    ok = [row for row in played["rows"] if row["status"] == "ok"]
    assert ok
    assert ok[0]["margin"] == paired_margin(ok[0]["search_delta"], ok[0]["heuristic_delta"])
    fresh = Game.new(lexicon, seed=20261510)
    assert len(fresh.bag) == 86
