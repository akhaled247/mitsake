from collections import Counter
import subprocess
import time

import pytest

from scrabble_engine.board import Board
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.tiles import Tile
import scripts.m1083_magpie_feasibility as magpie_adapter
from scripts.m1083_magpie_feasibility import (
    build_public_cgp,
    parse_endgame_choice,
    parse_rank_one,
)


def _view(*, board=None, rack="AEINRST", unseen=None, opponent_size=7, bag=86, player=0, scores=(0, 0), lexicon=None):
    return PublicView(
        board=board or Board(),
        rack=tuple(Tile(ch, ch == "?") for ch in rack),
        unseen=Counter(unseen or {"A": 7, "E": 7, "I": 7, "N": 7, "R": 7, "S": 7, "T": 7, "O": 7, "?": 1}),
        opponent_rack_size=opponent_size,
        bag_count=bag,
        scores=scores,
        player=player,
        lexicon=lexicon or Lexicon(["AEINRST", "BEHINDS", "BORT", "AT", "TA"]),
        endgame_mode="wespa_double",
        consecutive_zeros=0,
    )


def _board_from_cgp(board_text):
    board = Board()
    for row_index, encoded in enumerate(board_text.split("/")):
        col = index = 0
        while index < len(encoded):
            if encoded[index].isdigit():
                stop = index + 1
                while stop < len(encoded) and encoded[stop].isdigit():
                    stop += 1
                col += int(encoded[index:stop])
                index = stop
            else:
                token = encoded[index]
                board.grid[row_index][col] = Tile(token.upper(), token.islower())
                col += 1
                index += 1
        assert col == 15
    board.sync_placed_count()
    return board


def test_nonempty_bag_cgp_leaves_opponent_rack_unknown_for_native_sampling():
    view = _view(unseen={"A": 7, "E": 7, "?": 1}, opponent_size=7, bag=8)
    cgp, policy = build_public_cgp(view)
    _, racks, _, _ = cgp.split()
    assert racks == "AEINRST/"
    assert policy == "magpie_native_random_unseen"


def test_empty_bag_cgp_uses_only_publicly_deduced_opponent_rack():
    view = _view(unseen={"?": 1, "A": 2, "E": 2}, opponent_size=5, bag=0)
    cgp, policy = build_public_cgp(view)
    _, racks, _, _ = cgp.split()
    assert racks == "AEINRST/?AAEE"
    assert policy == "publicly_deduced_empty_bag"


def test_rank_parser_preserves_blank_identity_and_through_runs():
    lexicon = Lexicon(["BEHINDS", "ZONULE", "BORT", "GAM", "HUI", "FECIT", "TOWIES", "ENGUARD", "NAOI", "PYE", "COVE", "MICKIES", "THEW", "DOR", "OY"])
    blank_view = _view(rack="HE?DINB", unseen={"A": 1}, opponent_size=0, bag=1, lexicon=lexicon)
    blank_move, _ = parse_rank_one("board  1: 8B BEHINDs 5 30.0 2: 8C BIND 4", blank_view)
    assert blank_move.kind == "play"
    assert any(placement.is_blank for placement in blank_move.placements)

    board_text = "ZONULE1B2APAID/1KY2RHANJA4/GAM4R2HUI2/7G6D/6FECIT3O/6AE1TOWIES/6I4O2E/1EnGUARD3R2D/NAOI2W4M3/6AT3R3/5PYE3O3/5L1L3O3/2COVE1L3T3/5X1E7/7N7"
    through_view = _view(board=_board_from_cgp(board_text), rack="BFQRTTV", unseen={"E": 7}, opponent_size=7, bag=0, lexicon=lexicon)
    through_move, _ = parse_rank_one("board  1: 11K B(O)RT FQTV 12 46.0 2: 2B Z(A) 20", through_view)
    assert through_move.kind == "play"
    assert len(through_move.placements) == 3


def test_endgame_parser_requires_finished_status_and_pass_is_explicit():
    view = _view(unseen={"A": 1}, opponent_size=1, bag=0)
    move, action, provenance = parse_endgame_choice(
        "Endgame (depth: 6, time: 0.004s, status: finished)\nPlay V S Turn 2\npass 0 0",
        view,
    )
    assert move.kind == "pass" and action == "PASS"
    assert provenance == {"endgame_depth": 6, "reported_search_seconds": 0.004, "status": "finished"}


def test_view_scores_are_reordered_for_magpie_current_player():
    view = _view(player=1, scores=(23, 41), unseen={"A": 7, "E": 7}, opponent_size=7, bag=7)
    cgp, _ = build_public_cgp(view)
    assert cgp.endswith(" AEINRST/ 41/23 0")


class _FakeStdin:
    def __init__(self):
        self.writes = []

    def write(self, text):
        self.writes.append(text)

    def flush(self):
        pass


class _FakeProcess:
    def __init__(self, stdout_lines=(), *, exit_code=None, kill_exits=True):
        self.stdout = iter(stdout_lines)
        self.stdin = _FakeStdin()
        self.pid = 1234
        self.exit_code = exit_code
        self.wait_calls = 0
        self.kill_exits = kill_exits

    def poll(self):
        return self.exit_code

    def wait(self, timeout=None):
        self.wait_calls += 1
        if self.exit_code is None:
            raise subprocess.TimeoutExpired("fake-magpie", timeout)
        return self.exit_code

    def kill(self):
        if self.kill_exits:
            self.exit_code = -9


def _patch_magpie_process(monkeypatch, tmp_path, fake_popen):
    exe = tmp_path / "magpie.exe"
    exe.write_bytes(b"test")
    table = tmp_path / "data" / "strategy" / "winpct_english.csv"
    table.parent.mkdir(parents=True)
    table.write_text("fixture", encoding="utf-8")
    monkeypatch.setattr(magpie_adapter, "MAGPIE_EXE", exe)
    monkeypatch.setattr(magpie_adapter, "MAGPIE_HOME", tmp_path)
    monkeypatch.setattr(magpie_adapter, "MAGPIE_DATA", tmp_path / "data")
    monkeypatch.setattr(magpie_adapter, "sha256", lambda _: magpie_adapter.EXPECTED_MAGPIE_SHA256)
    monkeypatch.setattr(magpie_adapter.subprocess, "Popen", fake_popen)


def test_startup_handshake_allows_delayed_ready_with_separate_budget(monkeypatch, tmp_path):
    spawned = []

    def popen(*args, **kwargs):
        def delayed_lines():
            time.sleep(0.03)
            yield "MAGPIE 0.2.0 ready"
        process = _FakeProcess(delayed_lines())
        spawned.append(process)
        return process

    _patch_magpie_process(monkeypatch, tmp_path, popen)
    events = []
    started = time.perf_counter()
    helper = magpie_adapter.MagpieProcess(9001, startup_timeout=0.5, startup_event=events.append)
    elapsed = time.perf_counter() - started
    try:
        assert len(spawned) == 1
        assert helper.startup_attempts_used == 1
        assert events[-1]["phase"] == "ready"
        assert events[-1]["elapsed_ms"] < 500.0
        assert elapsed >= 0.03
    finally:
        helper.close()


def test_startup_retries_only_after_dead_process_is_confirmed(monkeypatch, tmp_path):
    spawned = []
    processes = [_FakeProcess((), exit_code=17), _FakeProcess(["MAGPIE 0.2.0 ready"])]

    def popen(*args, **kwargs):
        process = processes[len(spawned)]
        spawned.append(process)
        return process

    _patch_magpie_process(monkeypatch, tmp_path, popen)
    events = []
    helper = magpie_adapter.MagpieProcess(9002, startup_timeout=0.5, startup_event=events.append)
    try:
        assert len(spawned) == 2
        assert helper.startup_attempts_used == 2
        failed = [event for event in events if event["phase"] == "attempt_failed"]
        assert len(failed) == 1
        assert failed[0]["process_exited"] is True
        assert failed[0]["exit_code"] == 17
        assert events[-1]["phase"] == "ready"
    finally:
        helper.close()


def test_startup_does_not_retry_when_failed_process_exit_is_unconfirmed(monkeypatch, tmp_path):
    spawned = []

    def popen(*args, **kwargs):
        process = _FakeProcess((), kill_exits=False)
        spawned.append(process)
        return process

    _patch_magpie_process(monkeypatch, tmp_path, popen)
    with pytest.raises(RuntimeError, match="confirmed exited process"):
        magpie_adapter.MagpieProcess(9004, startup_timeout=0.01, startup_attempts=2)
    assert len(spawned) == 1
    assert spawned[0].poll() is None


def test_startup_retry_budget_cannot_exceed_two_total_attempts():
    with pytest.raises(ValueError, match="between 1 and 2"):
        magpie_adapter.MagpieProcess(9005, startup_attempts=3)


def test_live_search_timeout_is_never_restarted(monkeypatch, tmp_path):
    spawned = []

    def popen(*args, **kwargs):
        process = _FakeProcess(["MAGPIE 0.2.0 ready"])
        spawned.append(process)
        return process

    _patch_magpie_process(monkeypatch, tmp_path, popen)
    helper = magpie_adapter.MagpieProcess(9003, startup_timeout=0.5, startup_attempts=2)
    view = _view()
    monkeypatch.setattr(magpie_adapter, "build_public_cgp", lambda _: ("fixture-cgp", "test"))

    def timed_out_search(*args, **kwargs):
        raise TimeoutError("live search exceeded its command watchdog")

    helper._command = timed_out_search
    with pytest.raises(TimeoutError, match="live search"):
        helper.choose(view, 0)
    assert len(spawned) == 1
    assert spawned[0].poll() is None
    helper.close()
    assert spawned[0].poll() is not None
