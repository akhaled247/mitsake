from __future__ import annotations

import sys
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from scrabble_engine.macondo_siu import MacondoSiuClient, SiuAutoOptions, SiuProtocolError
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.macondo_match import _MacondoAgent
from scrabble_engine.macondo_match import play_search_vs_macondo
from scrabble_engine.macondo_opponents import SIU_ORACLE, get_macondo_opponent


_FAKE_ENGINE = r"""
import sys
for raw in sys.stdin:
    command = raw.strip()
    if command == 'siu':
        print('id name fixture 1', flush=True)
        print('id protocol siu 0.3', flush=True)
        print('capability auto stream stop', flush=True)
        print('siuok', flush=True)
    elif command == 'isready':
        print('readyok', flush=True)
    elif command.startswith('go '):
        print('info string provenance engine=fixture/1 lexicon=NWL23', flush=True)
        print('info string command ' + command, flush=True)
        print('bestmove 8B.ANESTRI', flush=True)
    elif command == 'quit':
        break
"""

_STOP_ENGINE = r"""
import sys, threading
stopped = threading.Event()
def finish_search():
    stopped.wait(2.0)
    print('bestmove 8B.ANESTRI', flush=True)
for raw in sys.stdin:
    command = raw.strip()
    if command == 'siu':
        print('id name fixture 1', flush=True)
        print('id protocol siu 0.3', flush=True)
        print('capability auto stream stop', flush=True)
        print('siuok', flush=True)
    elif command == 'isready':
        print('readyok', flush=True)
    elif command.startswith('go '):
        threading.Thread(target=finish_search, daemon=True).start()
    elif command == 'stop':
        print('info string stop received', flush=True)
        stopped.set()
    elif command == 'quit':
        break
"""


def _client(*, command=None, **kwargs) -> MacondoSiuClient:
    return MacondoSiuClient(
        command or [sys.executable, "-u", "-c", _FAKE_ENGINE],
        data_path="local-data",
        **kwargs,
    )


def test_siu_client_handshakes_and_returns_search_telemetry() -> None:
    with _client(threads=2) as client:
        assert client.engine_name == "fixture 1"
        assert client.protocol == "siu 0.3"
        prepared = client.prepare_position(
            "15/15/15/15/15/15/15/15/15/15/15/15/15/15/15 AEINRST/ 0/0 0"
        )
        result = client.search(
            "15/15/15/15/15/15/15/15/15/15/15/15/15/15/15 AEINRST/ 0/0 0",
            mode="gen",
            movetime_ms=100,
            seed=124400001,
        )
    assert result.bestmove == "8B.ANESTRI"
    assert prepared[-1] == "readyok"
    assert result.elapsed_ms >= 0
    assert "info string provenance engine=fixture/1 lexicon=NWL23" in result.lines
    assert "info string command go gen movetime 100 seed 124400001" in result.lines
    assert result.stop_requested is False


def test_siu_client_sends_stop_at_external_wall_deadline() -> None:
    with _client(command=[sys.executable, "-u", "-c", _STOP_ENGINE]) as client:
        deadline = time.perf_counter() + 0.15
        result = client.search(
            "15/15/15/15/15/15/15/15/15/15/15/15/15/15/15 AEINRST/ 0/0 0",
            mode="auto",
            movetime_ms=1000,
            hard_deadline_at=deadline,
            stop_reserve_ms=10,
            stop_grace_ms=200,
        )
    assert result.bestmove == "8B.ANESTRI"
    assert result.stop_requested is True
    assert "info string stop received" in result.lines
    assert result.elapsed_ms < 500


def test_siu_client_sends_explicit_auto_profile_options() -> None:
    with _client() as client:
        result = client.search(
            "15/15/15/15/15/15/15/15/15/15/15/15/15/15/15 AEINRST/ 0/0 0",
            mode="auto",
            movetime_ms=2000,
            auto_options=SiuAutoOptions(),
        )
    assert (
        "info string command go auto movetime 2000 inferbudget 0 candidates 100 "
        "stopcondition 99 cap 1000 bestcap 10000 cycle 1 leaves 1 leafbag 2 leafplies 2"
    ) in result.lines


def test_siu_client_rejects_auto_options_for_other_modes() -> None:
    with _client() as client:
        with pytest.raises(ValueError, match="only for mode='auto'"):
            client.search(
                "15/15/15/15/15/15/15/15/15/15/15/15/15/15/15 AEINRST/ 0/0 0",
                mode="sim",
                movetime_ms=2000,
                auto_options=SiuAutoOptions(),
            )


def test_siu_auto_options_reject_invalid_limits() -> None:
    with pytest.raises(ValueError, match="stop_condition"):
        SiuAutoOptions(stop_condition=101).command_suffix()


def test_siu_client_rejects_multiline_position() -> None:
    with _client() as client:
        with pytest.raises(ValueError, match="one line"):
            client.search("15/15\n15/15", mode="gen", movetime_ms=100)


def test_siu_client_rejects_out_of_range_search_seed() -> None:
    with _client() as client:
        with pytest.raises(ValueError, match="unsigned 64-bit"):
            client.search(
                "15/15/15/15/15/15/15/15/15/15/15/15/15/15/15 AEINRST/ 0/0 0",
                mode="gen",
                movetime_ms=100,
                seed=1 << 64,
            )


def test_macondo_siu_match_agent_uses_deterministic_auto_search() -> None:
    class FakeSiu:
        call = None

        def search(self, cgp, **kwargs):
            self.call = (cgp, kwargs)
            return SimpleNamespace(bestmove="pass", elapsed_ms=3.25, stop_requested=False)

    game = Game.new(Lexicon(["AT", "TA"]), seed=91)
    client = FakeSiu()
    spec = get_macondo_opponent("macondo-zig-auto")
    assert spec.oracle == SIU_ORACLE
    agent = _MacondoAgent(
        game,
        spec=spec,
        macondo_exe=Path("macondo-zig.exe"),
        macondo_cwd=Path("local-macondo"),
        lua_script=None,
        cgp_bot_exe=None,
        siu_client=client,
        siu_movetime_ms=700,
        total_decision_deadline_ms=700,
        siu_seed_base=1234,
    )

    move = agent.choose(game.public_view())

    assert move.kind == "pass"
    assert client.call is not None
    cgp, kwargs = client.call
    assert "lex MEMORY;" in cgp
    assert kwargs["mode"] == "auto"
    assert kwargs["movetime_ms"] == 700
    assert kwargs["seed"] == 1234
    assert time.perf_counter() < kwargs["hard_deadline_at"] <= time.perf_counter() + 0.7
    assert agent.last_turn_provenance["siu_external_stop_requested"] is False
    assert agent.last_turn_provenance["siu_elapsed_ms"] == 3.25


def test_siu_match_requires_matched_budget_and_game_total_accounting() -> None:
    with pytest.raises(ValueError, match="per-side game-total"):
        play_search_vs_macondo(
            Lexicon(["AT", "TA"]),
            91,
            game_index=0,
            macondo_exe=Path("macondo-zig.exe"),
            macondo_cwd=Path("local-macondo"),
            lua_script=None,
            opponent_id="macondo-zig-auto",
            total_decision_deadline_ms=1000,
            siu_movetime_ms=1000,
        )

    with pytest.raises(ValueError, match="cooperative SearchAgent deadline"):
        play_search_vs_macondo(
            Lexicon(["AT", "TA"]),
            91,
            game_index=0,
            macondo_exe=Path("macondo-zig.exe"),
            macondo_cwd=Path("local-macondo"),
            lua_script=None,
            opponent_id="macondo-zig-auto",
            total_decision_deadline_ms=1000,
            collect_decision_wall=True,
            siu_movetime_ms=1000,
        )


def test_siu_client_rejects_bad_protocol_and_closes_child() -> None:
    bad_engine = r"""
import sys
for raw in sys.stdin:
    if raw.strip() == 'siu':
        print('id name fixture 1', flush=True)
        print('id protocol siu 0.2', flush=True)
        print('capability auto stream stop', flush=True)
        print('siuok', flush=True)
    elif raw.strip() == 'quit':
        break
"""
    with pytest.raises(SiuProtocolError, match="unsupported SIU protocol"):
        _client(command=[sys.executable, "-u", "-c", bad_engine])
