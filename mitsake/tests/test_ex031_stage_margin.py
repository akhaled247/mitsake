"""EX-031 locked rules and position checks. No ENABLE match."""

from scrabble_engine.agents import HeuristicAgent, SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import notation, pass_move
from scripts.ex031_stage_margin import (
    assign_stage,
    champion_defaults_ok,
    choose_search,
    classify,
    cluster_mean_interval,
    evaluate_position,
    fingerprint,
    leave_one_out_sensitive,
    one_ply_delta,
    paired_margin,
    play_analyzed_game,
    primary_rows,
    projected_main_seconds,
    replay_fingerprints,
)
from tests.test_endgame import _hook_cats_position


WORDS = Lexicon(["AT", "TA", "AA"])


def _row(game: int, stage: str, margin: float, *, exact: bool = False, status: str = "ok") -> dict:
    return {
        "game_index": game,
        "stage": stage,
        "margin": margin,
        "status": status,
        "exact_used": exact,
        "override": margin != 0,
        "search_wall_seconds": 0.1,
        "equity_gap": 0.5,
        "score_diff": 0,
        "bingo_available": False,
        "empty_tw": 3,
    }


def _set_racks(game: Game, rack0: list[str], rack1: list[str]) -> None:
    pool = list(game.bag) + list(game.racks[0]) + list(game.racks[1])

    def take(token: str):
        for index, tile in enumerate(pool):
            if tile.token() == token:
                return pool.pop(index)
        raise AssertionError(token)

    game.racks[0] = [take(token) for token in rack0]
    game.racks[1] = [take(token) for token in rack1]
    game.bag = pool
    game.turn = 0
    game.assert_tile_invariant()


def test_champion_defaults_stay_put():
    assert champion_defaults_ok()
    agent = SearchAgent()
    assert agent.decision_trace is False
    assert agent.pair_trial_samples is False
    assert agent.isolated_trial_sampling is False


def test_stage_boundaries_include_opening_and_empty_bag():
    assert assign_stage(86) == "opening"
    assert assign_stage(81) == "opening"
    assert assign_stage(80) == "early"
    assert assign_stage(50) == "early"
    assert assign_stage(49) == "middle"
    assert assign_stage(25) == "middle"
    assert assign_stage(24) == "late"
    assert assign_stage(1) == "late"
    assert assign_stage(0) == "bag_empty"
    game = Game.new(WORDS, seed=1)
    assert len(game.bag) == 86
    assert assign_stage(len(game.bag)) == "opening"


def test_margin_sign_and_identical_move():
    assert paired_margin(5, 3) == 2
    assert paired_margin(3, 5) == -2
    game = Game.new(WORDS, seed=2)
    _set_racks(game, ["A", "T", "B", "B", "C", "C", "D"], ["F", "F", "G", "G", "G", "H", "H"])
    before = fingerprint(game)
    play = HeuristicAgent().choose(game.public_view())
    assert play.kind == "play"
    play_delta = one_ply_delta(game, play)["delta"]
    pass_delta = one_ply_delta(game, pass_move())["delta"]
    assert paired_margin(play_delta, pass_delta) == play_delta - pass_delta
    assert play_delta > pass_delta
    again = one_ply_delta(game, play)["delta"]
    assert paired_margin(again, play_delta) == 0
    assert fingerprint(game) == before


def test_policies_share_a_view_and_ignore_hidden_split():
    game = Game.new(WORDS, seed=4)
    view = game.public_view()
    opponent = 1 - game.turn
    bag_tile = game.bag.pop()
    rack_tile = game.racks[opponent].pop()
    game.bag.append(rack_tile)
    game.racks[opponent].append(bag_tile)
    swapped = game.public_view()
    assert view.unseen == swapped.unseen
    assert view.bag_count == swapped.bag_count
    assert len(view.rack) == len(swapped.rack)
    h1 = notation(view.board, HeuristicAgent().choose(view))
    h2 = notation(swapped.board, HeuristicAgent().choose(swapped))
    assert h1 == h2
    s1, info1 = choose_search(view, 11, decision_trace=False)
    s2, info2 = choose_search(swapped, 11, decision_trace=False)
    assert notation(view.board, s1) == notation(swapped.board, s2)
    traced, _info = choose_search(view, 11, decision_trace=True)
    assert notation(view.board, traced) == notation(view.board, s1)
    assert info1["exact_used"] is False
    assert info2["exact_used"] is False


def test_exact_solver_takes_precedence_over_rollout():
    game = _hook_cats_position()
    view = game.public_view()
    move, info = choose_search(view, 3, decision_trace=True)
    assert info["exact_used"] is True
    assert info["simulations"] == 0
    assert move is not None
    assert move.main_word == "CATS"


def test_replay_fingerprints_match_and_primary_drops_invalid():
    lexicon = Lexicon(["AT", "TA", "CAT", "AA", "HAT"])
    played = play_analyzed_game(lexicon, 0)
    assert replay_fingerprints(lexicon, 0) == [row["fingerprint"] for row in played["rows"]]
    assert played["rows"]
    assert all(row["heuristic"] for row in played["rows"] if row["status"] == "ok")
    first = played["rows"][0]
    assert first["search"] 
    assert first["margin"] == paired_margin(first["search_delta"], first["heuristic_delta"])
    rows = [
        _row(0, "early", 1.0),
        _row(0, "early", None, status="invalid"),
        _row(1, "late", 9.0, exact=True),
    ]
    rows[1]["margin"] = None
    kept = primary_rows(rows)
    assert len(kept) == 1
    assert kept[0]["stage"] == "early"


def test_cluster_mean_is_deterministic_and_game_level():
    rows = [_row(game, "early", float(game)) for game in range(8) for _ in range(4)]
    first = cluster_mean_interval(rows, seed=20261432, draws=200)
    second = cluster_mean_interval(rows, seed=20261432, draws=200)
    assert first["ci95"] == second["ci95"]
    assert first["games"] == 8
    assert first["mean"] == sum(range(8)) / 8


def test_classify_stage_difference_and_sensitivity():
    rows = []
    for game in range(8):
        rows.extend(_row(game, "early", 0.0) for _ in range(3))
        rows.extend(_row(game, "late", 1.0) for _ in range(3))
    report = classify(rows)
    assert report["pattern"] == "STAGE_DEPENDENT"
    assert report["result"] == "STAGE_DEPENDENT"
    assert report["stages"]["late"]["label"] == "BENEFIT"
    assert report["stages"]["middle"]["label"] == "UNDERPOWERED"
    assert report["champion_change_authorized"] is False
    assert report["practical_bar_met"] is False
    sensitive = [_row(0, "early", 50.0) for _ in range(4)]
    sensitive.extend(_row(game, "early", -1.0) for game in range(1, 8) for _ in range(4))
    assert leave_one_out_sensitive(sensitive)["sensitive"] is True


def test_projection_uses_the_preregistered_safety_factor():
    assert projected_main_seconds(20.0) == (20.0 / 2) * 16 * 1.5


def test_evaluate_position_keeps_both_policies_on_the_same_state():
    game = Game.new(WORDS, seed=8)
    _set_racks(game, ["A", "T", "Q", "Z", "X", "J", "K"], ["B", "C", "D", "F", "G", "H", "L"])
    before = fingerprint(game)
    row = evaluate_position(game, game_index=3, game_seed=20261434, ply=0, search_starts=True)
    assert row["status"] == "ok"
    assert row["stage"] == "opening"
    assert fingerprint(game) == before
    assert row["margin"] == row["search_delta"] - row["heuristic_delta"]
