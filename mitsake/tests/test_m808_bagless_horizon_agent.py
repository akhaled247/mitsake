from collections import Counter
from types import SimpleNamespace

import pytest

from scrabble_engine.agents import SearchAgent
from scrabble_engine.board import Board
from scrabble_engine.game import Game, PublicView
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import generate_plays, pass_move
from scrabble_engine.tiles import Tile
from scrabble_engine.native_bridge import native_bagless_horizon_search


WORDS = Lexicon(["AT", "TA", "ATE", "TEA", "EAT", "SAT", "CAT"])


def _view(rack_tokens, opponent_rack_size, *, bag_count=0):
    unseen_count = opponent_rack_size + bag_count
    return PublicView(
        board=Board(),
        rack=tuple(Tile(token) for token in rack_tokens),
        unseen=Counter({"E": unseen_count}),
        opponent_rack_size=opponent_rack_size,
        bag_count=bag_count,
        scores=(0, 0),
        player=0,
        lexicon=WORDS,
        endgame_mode="wespa_double",
        consecutive_zeros=0,
    )


def _agent(**kwargs):
    candidates = kwargs.pop("candidates", 12)
    return SearchAgent(
        candidates=candidates,
        trials=16,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        candidate_pool="equity_score_union",
        bagless_horizon_endgame=True,
        **kwargs,
    )


def _make_native_fixture_board(
    board,
    rack_tokens=("A", "T", "E", "E", "E", "E", "E"),
    unseen=None,
):
    from scrabble_engine.tiles import make_bag

    if unseen is None:
        unseen = Counter({"E": 7})
    pool = make_bag()

    def take_token(token):
        index = next(i for i, tile in enumerate(pool) if tile.token() == token)
        return pool.pop(index)

    for token in rack_tokens:
        take_token(token)
    for token, count in unseen.items():
        for _ in range(count):
            take_token(token)
    board.place(7, 7, take_token("A"))
    board.place(7, 8, take_token("T"))
    rows = list(range(0, 6)) + list(range(9, 15))
    placed = 0
    for row in rows:
        for col in range(15):
            if (row + col) % 2 or not pool:
                continue
            tile = pool.pop()
            if tile.is_blank:
                tile = Tile("Z", True)
            board.place(row, col, tile)
            placed += 1
    assert placed == 84 and not pool


def test_m808_opt_in_routes_bagless_large_racks_to_horizon_search(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    view = _view(["A", "T", "E", "E", "E", "E", "E"], 7)
    expected = generate_plays(view.board, view.rack, view.lexicon)[0]
    calls = []

    def horizon(view_arg, **kwargs):
        calls.append((view_arg.bag_count, kwargs["budget_ms"], kwargs["candidates"]))
        return expected, {
            "candidate_count": 12,
            "valid_candidates": 12,
            "completed_depth": 3,
            "value": 17,
            "nodes": 500,
            "elapsed_ms": 120.0,
            "fallback": False,
        }

    monkeypatch.setattr("scrabble_engine.native_bridge.native_bagless_horizon_search", horizon)
    agent = _agent()
    move = agent.choose(view)

    assert move == expected
    assert calls and calls[0][0] == 0 and calls[0][2] == 12
    assert agent.last_stats.bagless_horizon_calls == 1
    assert agent.last_stats.bagless_horizon_completed_depth == 3
    assert agent.last_stats.bagless_horizon_nodes == 500
    assert agent.last_stats.bagless_horizon_value == 17
    assert agent.last_stats.bagless_horizon_fallback is False
    assert agent.last_stats.full_decision_wall_ms > 0


def test_m808_exact_small_endgame_keeps_priority(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    view = _view(["A", "T"], 4)
    expected = generate_plays(view.board, view.rack, view.lexicon)[0]
    monkeypatch.setattr("scrabble_engine.agents.game_from_public_view", lambda _view: object())
    monkeypatch.setattr(
        "scrabble_engine.native_bridge.native_solve_exact",
        lambda *_args, **_kwargs: SimpleNamespace(move=expected, nodes=7),
    )
    monkeypatch.setattr(
        "scrabble_engine.native_bridge.native_bagless_horizon_search",
        lambda *_args, **_kwargs: pytest.fail("horizon path must not intercept exact-eligible state"),
    )

    agent = _agent()
    move = agent.choose(view)

    assert move == expected
    assert agent.last_stats.exact_solves == 1
    assert agent.last_stats.bagless_horizon_calls == 0


def test_m808_nonempty_bag_does_not_activate_horizon_search(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    view = _view(["A", "T", "E", "E", "E", "E", "E"], 7, bag_count=1)
    expected = generate_plays(view.board, view.rack, view.lexicon)[0]
    monkeypatch.setattr("scrabble_engine.native_bridge._ensure_trie", lambda _lexicon: None)
    monkeypatch.setattr(
        "scrabble_engine.native_bridge.native_search_choose_depth2",
        lambda *_args, **_kwargs: expected,
    )
    monkeypatch.setattr(
        "scrabble_engine.native_bridge.native_bagless_horizon_search",
        lambda *_args, **_kwargs: pytest.fail("nonempty bag must not use bagless search"),
    )

    move = _agent().choose(view)

    assert move == expected
    assert move.kind == "play"


def test_m808_config_guard_keeps_route_on_frozen_court():
    with pytest.raises(ValueError, match="bagless_horizon_endgame"):
        SearchAgent(
            candidates=12,
            trials=16,
            rollout_depth=2,
            rollout_depth_ms_cap=2500.0,
            candidate_pool="equity_score_union",
            bagless_horizon_endgame=True,
        )


def test_m1475_champion_horizon_court_guard_and_deadline_budget(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    view = _view(["A", "T", "E", "E", "E", "E", "E"], 7)
    expected = generate_plays(view.board, view.rack, view.lexicon)[0]
    seen = {}

    def horizon(_view, **kwargs):
        seen.update(kwargs)
        return expected, {
            "candidate_count": 6,
            "valid_candidates": 6,
            "completed_depth": 2,
            "value": 0,
            "nodes": 10,
            "elapsed_ms": 5.0,
            "fallback": False,
        }

    monkeypatch.setattr(
        "scrabble_engine.native_bridge.native_bagless_horizon_search", horizon
    )
    agent = SearchAgent(
        seed=1475,
        candidates=6,
        trials=4,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        candidate_pool="equity",
        reply_eval="max_score",
        rollout_utility="legacy",
        rollout_depth=1,
        rollout_depth_ms_cap=2500.0,
        total_decision_deadline_ms=2000.0,
        search_decision_deadline_reserve_ms=20.0,
        bagless_horizon_endgame=True,
    )
    move = agent.choose(view)

    assert move == expected
    assert agent.last_stats.bagless_horizon_calls == 1
    assert 0 < seen["budget_ms"] <= 1980
    assert seen["candidates"] == 6
    assert seen["candidate_pool"] == "equity"
    assert seen["workers"] == 1

    with pytest.raises(ValueError, match="bagless_horizon_endgame"):
        SearchAgent(
            candidates=6,
            trials=4,
            candidate_pool="equity",
            rollout_depth=1,
            rollout_depth_ms_cap=2500.0,
            total_decision_deadline_ms=3000.0,
            search_decision_deadline_reserve_ms=20.0,
            bagless_horizon_endgame=True,
        )
    with pytest.raises(ValueError, match="bagless_horizon_endgame"):
        SearchAgent(
            candidates=6,
            trials=4,
            candidate_pool="equity",
            rollout_depth=1,
            rollout_depth_ms_cap=2500.0,
            total_decision_deadline_ms=2000.0,
            search_decision_deadline_reserve_ms=10.0,
            bagless_horizon_endgame=True,
        )


def test_m817_parallel_workers_require_opt_in_horizon_route():
    with pytest.raises(ValueError, match="bagless_horizon_endgame"):
        SearchAgent(
            candidates=12,
            trials=16,
            rollout_depth=2,
            rollout_depth_ms_cap=2500.0,
            candidate_pool="equity_score_union",
            bagless_horizon_workers=4,
        )


def test_m821_candidate_width_24_is_available_only_inside_frozen_opt_in_route(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    assert _agent(candidates=12).candidates == 12
    assert _agent(candidates=24).candidates == 24
    ordinary = SearchAgent(candidates=24)
    assert ordinary.bagless_horizon_endgame is False
    with pytest.raises(ValueError, match="bagless_horizon_endgame"):
        SearchAgent(
            candidates=16,
            trials=16,
            rollout_depth=2,
            rollout_depth_ms_cap=6000.0,
            candidate_pool="equity_score_union",
            bagless_horizon_endgame=True,
        )


def test_m822_conservation_flag_is_frozen_to_width24_single_worker_route(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    agent = _agent(candidates=24, bagless_horizon_conservation=True)
    assert agent.bagless_horizon_conservation is True
    with pytest.raises(ValueError, match="24 candidates"):
        _agent(candidates=12, bagless_horizon_conservation=True)
    with pytest.raises(ValueError, match="24 candidates"):
        _agent(candidates=24, bagless_horizon_workers=2, bagless_horizon_conservation=True)
    with pytest.raises(ValueError, match="24 candidates"):
        SearchAgent(bagless_horizon_conservation=True)
    with pytest.raises(ValueError, match="requires bagless_horizon_conservation"):
        _agent(candidates=24, bagless_horizon_conservation_fast_scan=True)
    optimized = _agent(
        candidates=24,
        bagless_horizon_conservation=True,
        bagless_horizon_conservation_fast_scan=True,
    )
    assert optimized.bagless_horizon_conservation_fast_scan is True


def test_m825_fast_scan_flag_reaches_agent_horizon_dispatch(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    view = _view(["A", "T", "E", "E", "E", "E", "E"], 7)
    expected = generate_plays(view.board, view.rack, view.lexicon)[0]
    observed = {}

    def horizon(view_arg, **kwargs):
        observed["bag_count"] = view_arg.bag_count
        observed["conservation"] = kwargs["conservation"]
        observed["fast_stuck_scan"] = kwargs["fast_stuck_scan"]
        return expected, {
            "candidate_count": 24,
            "valid_candidates": 24,
            "completed_depth": 1,
            "value": 0,
            "nodes": 1,
            "elapsed_ms": 0.1,
            "fallback": False,
        }

    monkeypatch.setattr("scrabble_engine.native_bridge.native_bagless_horizon_search", horizon)
    agent = _agent(
        candidates=24,
        bagless_horizon_conservation=True,
        bagless_horizon_conservation_fast_scan=True,
    )

    assert agent.choose(view) == expected
    assert observed == {
        "bag_count": 0,
        "conservation": True,
        "fast_stuck_scan": True,
    }


def test_m808_flag_accepts_parallel_m794_package(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    agent = _agent(search_parallel_rollouts=True)
    assert agent.bagless_horizon_endgame is True


def test_m808_native_bridge_returns_a_valid_common_depth_move(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    view = _view(["A", "T", "E", "E", "E", "E", "E"], 7)
    _make_native_fixture_board(view.board, ["A", "T", "E", "E", "E", "E", "E"], view.unseen)

    def synthetic_known_rack(public_view):
        game = Game(public_view.lexicon, seed=5)
        game.board = public_view.board.copy()
        game.racks = [list(public_view.rack), [Tile("E") for _ in range(7)]]
        game.bag = []
        game.scores = list(public_view.scores)
        game.turn = public_view.player
        return game

    monkeypatch.setattr("scrabble_engine.endgame.game_from_public_view", synthetic_known_rack)
    move, diagnostics = native_bagless_horizon_search(
        view, budget_ms=1000, candidates=12, deep_width=4, max_depth=3,
    )

    assert move == pass_move() or move in generate_plays(view.board, view.rack, view.lexicon)
    assert diagnostics["valid_candidates"] == diagnostics["candidate_count"] > 0
    assert diagnostics["completed_depth"] >= 1

    parallel_move, parallel_diagnostics = native_bagless_horizon_search(
        view, budget_ms=1000, candidates=12, deep_width=4, max_depth=3, workers=4,
    )
    assert parallel_move == move
    assert parallel_diagnostics["valid_candidates"] == parallel_diagnostics["candidate_count"] > 0
    assert parallel_diagnostics["completed_depth"] == diagnostics["completed_depth"]


def test_m809_bridge_returns_native_selected_pass(monkeypatch):
    import scrabble_native

    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    view = _view(["A", "T", "E", "E", "E", "E", "E"], 7)
    _make_native_fixture_board(view.board)

    def synthetic_known_rack(public_view):
        game = Game(public_view.lexicon, seed=5)
        game.board = public_view.board.copy()
        game.racks = [list(public_view.rack), [Tile("E") for _ in range(7)]]
        game.bag = []
        game.scores = list(public_view.scores)
        game.turn = public_view.player
        return game

    observed = {}
    choose_pass_action = {"enabled": True}

    def choose_pass(*args):
        keys = args[10]
        observed["keys"] = keys
        selected = (False, ()) if choose_pass_action["enabled"] else None
        depth = 1 if selected is not None else 0
        value = 0 if selected is not None else None
        return [True] * len(keys), selected, value, depth, 10, 1.0

    monkeypatch.setattr("scrabble_engine.endgame.game_from_public_view", synthetic_known_rack)
    monkeypatch.setattr(
        scrabble_native,
        "evaluate_bounded_peg_endgame_root_candidates_broad_screen",
        choose_pass,
    )
    move, diagnostics = native_bagless_horizon_search(
        view, budget_ms=1000, candidates=12, deep_width=4, max_depth=3,
    )

    assert move == pass_move()
    assert (False, ()) in observed["keys"]
    assert diagnostics["valid_candidates"] == diagnostics["candidate_count"]

    choose_pass_action["enabled"] = False
    fallback, fallback_diagnostics = native_bagless_horizon_search(
        view, budget_ms=0, candidates=12, deep_width=4, max_depth=3,
    )
    assert fallback.kind == "play"
    assert fallback in generate_plays(view.board, view.rack, view.lexicon)
    assert fallback_diagnostics["fallback"] is True


def test_m825_bridge_forwards_conservation_and_fast_scan_flags(monkeypatch):
    import scrabble_native

    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    view = _view(["A", "T", "E", "E", "E", "E", "E"], 7)
    _make_native_fixture_board(view.board)

    def synthetic_known_rack(public_view):
        game = Game(public_view.lexicon, seed=6)
        game.board = public_view.board.copy()
        game.racks = [list(public_view.rack), [Tile("E") for _ in range(7)]]
        game.bag = []
        game.scores = list(public_view.scores)
        game.turn = public_view.player
        return game

    observed = {}

    def choose_first(*args):
        candidate_keys = args[10]
        observed["flags"] = args[-2:]
        first_play_key = next(key for key in candidate_keys if key != (False, ()))
        return [True] * len(candidate_keys), first_play_key, 0, 1, 1, 0.1

    monkeypatch.setattr("scrabble_engine.endgame.game_from_public_view", synthetic_known_rack)
    monkeypatch.setattr(
        scrabble_native,
        "evaluate_bounded_peg_endgame_root_candidates_broad_screen",
        choose_first,
    )

    move, diagnostics = native_bagless_horizon_search(
        view,
        budget_ms=100,
        candidates=24,
        deep_width=4,
        max_depth=1,
        conservation=True,
        fast_stuck_scan=True,
    )

    assert move in generate_plays(view.board, view.rack, view.lexicon)
    assert diagnostics["completed_depth"] == 1
    assert observed["flags"] == (True, True)
