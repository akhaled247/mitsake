"""Failure injection at proof, resource, and native asset boundaries."""
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace
import math
import struct
import threading

import pytest

from scrabble_engine import endgame, klv2_reader, native_bridge as bridge
from scrabble_engine.agents import SearchAgent
from scrabble_engine.board import Board
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon, serialize_trie_for_native
from scrabble_engine.moves import pass_move
from scrabble_engine.tiles import Tile
from tests.test_endgame_oracle import finished_game


def _small_endgame():
    return finished_game(Lexicon(["AT", "TA"]), [(7, 7, "A")],
                         [[Tile("T")], [Tile("Q")]], (0, 1), 4)


def test_interrupted_memo_contains_only_completed_subgames(monkeypatch):
    game = _small_endgame()
    memo = {}
    # Interrupt upon the first terminal cache write. Other children remain.
    clock = SimpleNamespace(perf_counter=lambda: 1.0 if memo else 0.0)
    monkeypatch.setattr(endgame, "time", clock)
    result = endgame.solve_exact(game, memo=memo, deadline=0.5)
    assert not result.exact and memo and result.nodes == 1
    assert all(key[-2] for key in memo)
    fresh = endgame.solve_exact(game)
    resumed = endgame.solve_exact(game, memo=memo)
    assert resumed.exact and resumed.score_diff == fresh.score_diff
    assert resumed.move == fresh.move
    assert not endgame.solve_exact(game, deadline=0.0).exact


def test_failed_generated_action_has_no_ancestor_proof(monkeypatch):
    game = _small_endgame()
    expected = endgame.solve_exact(game)
    original = Game.apply
    memo = {}

    def fail(self, move):
        if self.turn == 1:
            raise RuntimeError("invalid interior edge")
        return original(self, move)

    with monkeypatch.context() as patch:
        patch.setattr(Game, "apply", fail)
        with pytest.raises(RuntimeError, match="interior edge"):
            endgame.solve_exact(game, memo=memo)
    assert all(key[-2] for key in memo)
    assert endgame.solve_exact(game, memo=memo).score_diff == expected.score_diff


def test_python_agent_charges_preparation_against_exact_deadline(monkeypatch):
    from scrabble_engine import agents

    game = _small_endgame()
    agent = SearchAgent(total_decision_deadline_ms=100, exact_endgame=True)
    now = [0.0]
    clock = SimpleNamespace(perf_counter=lambda: now[0])
    monkeypatch.setattr(agents, "time", clock)
    monkeypatch.setattr(endgame, "time", clock)
    monkeypatch.setattr(agent, "_prepare_posterior", lambda view: now.__setitem__(0, 0.101))
    assert agent.choose(game.public_view()) == pass_move()
    assert agent.last_stats.exact_endgame_fallback
    assert agent.last_stats.exact_solves == agent.last_stats.exact_nodes == 0
    assert agent.last_stats.decision_deadline_overrun_ms == pytest.approx(1.0)


def test_bridge_clamps_nested_budgets_charges_packing_and_restores(monkeypatch):
    now = [0]
    monkeypatch.setattr(bridge, "time", SimpleNamespace(monotonic_ns=lambda: now[0]))

    @bridge._native_call
    def inner(*, budget_ms):
        assert bridge._remaining_native_ms() == 3
        now[0] += 4_000_000
        assert bridge._remaining_native_ms() == 0
        raise LookupError("child")

    @bridge._native_call
    def outer(*, time_budget_ms):
        now[0] += 2_000_000
        with pytest.raises(LookupError):
            inner(budget_ms=500)
        assert bridge._remaining_native_ms() == 0

    outer(time_budget_ms=5)
    assert bridge._NATIVE_DEADLINE.get() is None
    pack = bridge.pack_board_cells

    def slow_pack(board):
        now[0] += 101_000_000
        return pack(board)

    monkeypatch.setattr(bridge, "pack_board_cells", slow_pack)
    result, complete, _ = bridge.native_solve_exact_bounded(_small_endgame(), time_budget_ms=100)
    assert not complete and not result.exact and result.nodes == 0
    assert bridge._NATIVE_DEADLINE.get() is None


@pytest.mark.parametrize("field", [
    "rollout_depth_ms_cap", "total_decision_deadline_ms", "search_decision_deadline_reserve_ms"
])
@pytest.mark.parametrize("bad", [math.inf, -math.inf, math.nan])
def test_nonfinite_clock_is_never_accepted(field, bad):
    with pytest.raises(ValueError):
        SearchAgent(**{field: bad})


@pytest.mark.parametrize("point", ["allocation", "posterior", "debit"])
def test_failure_before_or_after_choose_restores_configuration(monkeypatch, point):
    agent = SearchAgent(rollout_depth=2, rollout_depth_ms_cap=6000, candidates=12, trials=64,
                        candidate_pool="equity_score_union", search_clock_policy="game_time_bank")
    bank = agent.game_time_bank
    original = bank.debit

    def fail(*args):
        if point == "debit":
            original(*args)
        raise LookupError(point)

    monkeypatch.setattr(agent, "_choose_impl", lambda view: pass_move())
    with monkeypatch.context() as patch:
        target = {"allocation": (bank, "trial_budget_for_cap"),
                  "posterior": (agent, "_prepare_posterior"), "debit": (bank, "debit")}
        patch.setattr(*target[point], fail)
        with pytest.raises(LookupError, match=point):
            agent.choose(_small_endgame().public_view())
    assert agent._active_decision_started is None and agent.total_decision_deadline_ms is None
    assert (agent.rollout_depth_ms_cap, agent.trials) == (6000, 64)
    assert len(bank.assigned_caps_ms) == len(bank.decision_overruns_ms) == 1
    assert agent.choose(_small_endgame().public_view()) == pass_move()


def _klv(nodes, values):
    return (struct.pack(f"<I{len(nodes)}I", len(nodes), *nodes)
            + struct.pack(f"<I{len(values)}f", len(values), *values))


_END, _ACCEPT = 1 << 22, 1 << 23
_A = (1 << 24) | _ACCEPT | _END
_GRAPH = [2, _END, _A]


def test_invalid_tables_cannot_replace_or_poison_a_good_one(tmp_path):
    import scrabble_native as native
    path = tmp_path / "test.klv2"
    native.init_nwl23_klv2(_GRAPH, [0.0])
    try:
        for nodes, values in [
            (_GRAPH, [math.nan]), (_GRAPH, [math.inf]), (_GRAPH, []), (_GRAPH, [1.0, 2.0]),
            ([2, _END, _A | 2], [1.0]), ([9, _END, _A], [1.0]),
            ([2, _END, _A ^ _END], [1.0]), ([2, _END, _A ^ _END, _A], [1.0, 2.0]),
            ([2, _END, (28 << 24) | _ACCEPT | _END], [1.0]),
            ([2, _END, (2 << 24) | _END | 3, _A], [1.0]),
        ]:
            path.write_bytes(_klv(nodes, values))
            with pytest.raises(ValueError):
                klv2_reader.KLV2.from_path(path)
            with pytest.raises(ValueError):
                native.init_nwl23_klv2(nodes, values)
            assert native.nwl23_macondo_leave(["A"]) == 0.0
            assert native.nwl23_macondo_leave(["B"]) is None
        good = _klv(_GRAPH, [1.0])
        for blob in (good[:2], good[:9], good[:-1], good + b"more"):
            path.write_bytes(blob)
            with pytest.raises(ValueError):
                klv2_reader.KLV2.from_path(path)
    finally:
        native.clear_nwl23_klv2()


def test_intervening_direct_asset_load_is_detected(tmp_path, monkeypatch):
    import scrabble_native as native
    table = tmp_path / "local.klv2"
    table.write_bytes(_klv(_GRAPH, [3.25]))
    monkeypatch.setenv("MITSAKE_NWL23_KLV2_PATH", str(table))
    first = Lexicon(["AT"], name="nwl23")
    second = Lexicon(["TA"])
    rack = _hand()
    try:
        bridge._ensure_trie(first)
        native.init_nwl23_klv2(_GRAPH, [9.0])
        native.init_trie(serialize_trie_for_native(second.root))
        assert native.trie_contains("TA") and native.nwl23_macondo_leave(["A"]) == 9.0
        moves = bridge.native_list_plays(Board(), rack, first)
        assert {m.main_word for m in moves} == {"AT"}
        assert native.nwl23_macondo_leave(["A"]) == 3.25
    finally:
        bridge._ensure_trie(second)
    assert not native.nwl23_klv2_loaded()


def _hand():
    return (Tile("A"), Tile("T"))


def test_two_callers_cannot_swap_lexicons_during_packing(monkeypatch):
    first, second = Lexicon(["AT"]), Lexicon(["TA"])
    waiting = threading.Event()
    attempted = threading.Event()
    blocked = []
    pack = bridge.pack_board_cells
    board = Board()

    def interleave(arg):
        if arg is board:
            waiting.set()
            assert attempted.wait(5.0)
        return pack(arg)

    def other():
        assert waiting.wait(5.0)
        lock = klv2_reader.NATIVE_STATE_LOCK
        acquired = lock.acquire(blocking=False)
        blocked.append(not acquired)
        if acquired:
            lock.release()
        attempted.set()
        return bridge.native_list_plays(Board(), _hand(), second)

    monkeypatch.setattr(bridge, "pack_board_cells", interleave)
    with ThreadPoolExecutor(max_workers=1) as pool:
        future = pool.submit(other)
        a = bridge.native_list_plays(board, _hand(), first)
        b = future.result(timeout=5.0)
    assert blocked == [True]
    assert {m.main_word for m in a} == {"AT"}
    assert {m.main_word for m in b} == {"TA"}
