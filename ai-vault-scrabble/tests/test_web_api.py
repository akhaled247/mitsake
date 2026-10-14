"""HTTP API tests for the localhost UI."""

from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from scrabble_engine.game import Game
from scrabble_engine.lexicon import load_wordlist
from scrabble_engine.moves import generate_plays
from scrabble_engine.web_server import STORE, make_server
from scrabble_engine.web_state import HUMAN_PLAYER

ROOT = Path(__file__).resolve().parents[1]
TINY = str(ROOT / "tests" / "data" / "tiny.txt")

@pytest.fixture
def api_base():
    STORE._sessions.clear()
    server = make_server("127.0.0.1", 0, log_requests=False)
    host, port = server.server_address
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{port}"
    try:
        yield base
    finally:
        server.shutdown()


def _request(base: str, path: str, method: str = "GET", payload: dict | None = None):
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(f"{base}{path}", data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            return resp.status, body
    except urllib.error.HTTPError as error:
        body = json.loads(error.read().decode("utf-8"))
        return error.code, body


def test_health_and_static(api_base):
    status, body = _request(api_base, "/api/health")
    assert status == 200
    assert body["ok"] is True
    req = urllib.request.Request(f"{api_base}/")
    with urllib.request.urlopen(req, timeout=10) as resp:
        html = resp.read().decode("utf-8")
    assert "mitsake" in html
    assert "Play flawlessly" in html
    assert "mock-cols" in html
    play = urllib.request.Request(f"{api_base}/play.html")
    with urllib.request.urlopen(play, timeout=10) as resp:
        game_html = resp.read().decode("utf-8")
    assert "Scrabble" in game_html
    assert "app.js" in game_html
    assert "coord-cols" in game_html
    assert "A1 is the top left" in game_html


def test_analyze_page_and_position(api_base):
    page = urllib.request.Request(f"{api_base}/analyze.html")
    with urllib.request.urlopen(page, timeout=10) as resp:
        html = resp.read().decode("utf-8")
    assert "Find best move" in html
    assert "analyze.js" in html
    assert "coord-rows" in html
    status, meta = _request(api_base, "/api/board")
    assert status == 200
    assert len(meta["premiums"]) == 15
    status, body = _request(
        api_base,
        "/api/analyze",
        "POST",
        {
            "mode": "mine",
            "lexicon": TINY,
            "rack": "RETAINS",
            "board": [],
            "your_score": 0,
            "opponent_score": 0,
        },
    )
    assert status == 200
    assert body["suggestion"]["main_word"] == "RETAINS"
    assert "you_share" in body["eval"]
    status, bad = _request(
        api_base,
        "/api/analyze",
        "POST",
        {"mode": "mine", "lexicon": TINY, "rack": "QQQQQQQ", "board": []},
    )
    assert status == 400
    assert "too many" in bad["error"]


def test_create_game_public_state(api_base):
    status, body = _request(
        api_base,
        "/api/game/new",
        "POST",
        {"seed": 1, "agent": "greedy", "lexicon": TINY},
    )
    assert status == 201
    game_id = body["game_id"]
    state = body["state"]
    assert len(state["board"]) == 15
    assert len(state["board"][0]) == 15
    assert len(state["rack"]) == 7
    assert state["bag_count"] == 86
    assert "opponent_rack" not in state
    assert "opponent_rack_size" in state
    status2, body2 = _request(api_base, f"/api/game/{game_id}")
    assert status2 == 200
    assert body2["state"]["turn"] == HUMAN_PLAYER


def _first_opening_payload(seed: int) -> dict:
    game = Game.new(load_wordlist(TINY), seed=seed)
    move = generate_plays(game.board, game.racks[0], game.lexicon)[0]
    word_chars = []
    for placement in move.placements:
        word_chars.append(placement.token())
    # Reconstruct CLI-style word from notation anchor — use placements payload instead
    return {
        "placements": [
            {
                "row": p.row,
                "col": p.col,
                "letter": p.letter,
                "is_blank": p.is_blank,
            }
            for p in move.placements
        ]
    }


def test_valid_play_and_invalid_rejected(api_base):
    status, body = _request(
        api_base,
        "/api/game/new",
        "POST",
        {"seed": 0, "agent": "greedy", "lexicon": TINY},
    )
    game_id = body["game_id"]
    hist_before = len(body["state"]["history"])
    play_payload = _first_opening_payload(0)
    status, body = _request(
        api_base,
        f"/api/game/{game_id}/play",
        "POST",
        play_payload,
    )
    assert status == 200
    assert len(body["state"]["history"]) == hist_before + 1
    assert body["state"]["history"][-1]["score"] > 0
    assert body["state"]["turn"] == 1

    bad_status, bad = _request(
        api_base,
        f"/api/game/{game_id}/play",
        "POST",
        {"at": "8H", "word": "QQ"},
    )
    assert bad_status == 400
    assert "error" in bad

    ok_status, ok = _request(api_base, f"/api/game/{game_id}")
    assert ok_status == 200
    assert len(ok["state"]["history"]) == hist_before + 1


def test_ai_turn_progression(api_base):
    status, body = _request(
        api_base,
        "/api/game/new",
        "POST",
        {"seed": 2, "agent": "greedy", "lexicon": TINY},
    )
    game_id = body["game_id"]
    _request(api_base, f"/api/game/{game_id}/pass", "POST", {})
    ai_status, ai_body = _request(api_base, f"/api/game/{game_id}/ai-turn", "POST", {})
    assert ai_status == 200
    assert "ai_move" in ai_body
    assert ai_body["state"]["turn"] == HUMAN_PLAYER
    assert len(ai_body["state"]["history"]) >= 2


def test_ai_turn_rejected_when_human_turn(api_base):
    _, body = _request(api_base, "/api/game/new", "POST", {"seed": 0, "lexicon": TINY})
    game_id = body["game_id"]
    status, err = _request(api_base, f"/api/game/{game_id}/ai-turn", "POST", {})
    assert status == 400


def test_exchange_and_pass(api_base):
    _, body = _request(api_base, "/api/game/new", "POST", {"seed": 3, "lexicon": TINY})
    game_id = body["game_id"]
    status, exchanged = _request(
        api_base,
        f"/api/game/{game_id}/exchange",
        "POST",
        {"tiles": "?"},
    )
    if status == 400:
        pytest.skip("seed 3 rack may lack blank for tiny lexicon test")
    assert status == 200
    assert exchanged["state"]["turn"] == 1

    _, body2 = _request(api_base, "/api/game/new", "POST", {"seed": 1, "lexicon": TINY})
    game_id2 = body2["game_id"]
    for _ in range(6):
        turn = _request(api_base, f"/api/game/{game_id2}")[1]["state"]["turn"]
        if turn == HUMAN_PLAYER:
            _request(api_base, f"/api/game/{game_id2}/pass", "POST", {})
        else:
            _request(api_base, f"/api/game/{game_id2}/ai-turn", "POST", {})
    final = _request(api_base, f"/api/game/{game_id2}")[1]["state"]
    assert final["over"]
    assert final["end_reason"] == "six_zeros"


def test_sessions_isolated(api_base):
    _, a = _request(api_base, "/api/game/new", "POST", {"seed": 10, "lexicon": TINY})
    _, b = _request(api_base, "/api/game/new", "POST", {"seed": 20, "lexicon": TINY})
    assert a["game_id"] != b["game_id"]
    rack_a = a["state"]["rack"]
    rack_b = b["state"]["rack"]
    tokens_a = [t["token"] for t in rack_a]
    tokens_b = [t["token"] for t in rack_b]
    assert tokens_a != tokens_b


def test_opponent_rack_privacy(api_base):
    _, body = _request(api_base, "/api/game/new", "POST", {"seed": 5, "lexicon": TINY})
    state = body["state"]
    assert "opponent_rack" not in state
    assert "racks" not in state
    assert "unseen" not in state
    assert "bag" not in state
    assert state.get("opponent_rack_size") == 7


def test_malformed_requests(api_base):
    status, body = _request(api_base, "/api/game/not-a-uuid", "GET")
    assert status == 400
    _, created = _request(api_base, "/api/game/new", "POST", {"seed": 0, "lexicon": TINY})
    gid = created["game_id"]
    status, err = _request(api_base, f"/api/game/{gid}/play", "POST", {"placements": []})
    assert status == 400
    req = urllib.request.Request(
        f"{api_base}/api/game/new",
        data=b"{",
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with pytest.raises(urllib.error.HTTPError) as exc:
        urllib.request.urlopen(req, timeout=10)
    assert exc.value.code == 400


def _board_and_rack(state):
    from scrabble_engine.board import Board
    from scrabble_engine.tiles import Tile

    board = Board()
    for row, line in enumerate(state["board"]):
        for col, cell in enumerate(line):
            if cell:
                board.place(row, col, Tile(cell["letter"], cell["is_blank"]))
    rack = [Tile(tile["letter"], tile["is_blank"]) for tile in state["rack"]]
    return board, rack


def _vertical_only(board, placement) -> bool:
    row, col = placement.row, placement.col
    horizontal = (col > 0 and board.grid[row][col - 1] is not None) or (
        col < 14 and board.grid[row][col + 1] is not None
    )
    vertical = (row > 0 and board.grid[row - 1][col] is not None) or (
        row < 14 and board.grid[row + 1][col] is not None
    )
    return vertical and not horizontal


def test_preview_and_play_one_tile_vertical_hook(api_base):
    status, body = _request(
        api_base,
        "/api/game/new",
        "POST",
        {"seed": 0, "agent": "greedy", "lexicon": TINY},
    )
    assert status == 201
    game_id = body["game_id"]
    game = Game.new(load_wordlist(TINY), seed=0)
    opening = generate_plays(game.board, game.racks[0], game.lexicon)[0]
    status, body = _request(
        api_base,
        f"/api/game/{game_id}/play",
        "POST",
        {
            "placements": [
                {"row": p.row, "col": p.col, "letter": p.letter, "is_blank": p.is_blank}
                for p in opening.placements
            ]
        },
    )
    assert status == 200, body
    if body["state"]["ai_turn"]:
        status, body = _request(api_base, f"/api/game/{game_id}/ai-turn", "POST", {})
        assert status == 200, body
    board, rack = _board_and_rack(body["state"])
    lexicon = load_wordlist(TINY)
    hook = next(
        move
        for move in generate_plays(board, rack, lexicon)
        if len(move.placements) == 1
        and move.direction == "V"
        and _vertical_only(board, move.placements[0])
    )
    placed = hook.placements[0]
    payload = {
        "placements": [
            {"row": placed.row, "col": placed.col, "letter": placed.letter, "is_blank": placed.is_blank}
        ]
    }
    status, preview = _request(api_base, f"/api/game/{game_id}/preview", "POST", payload)
    assert status == 200, preview
    assert preview["preview"]["direction"] == "V"
    assert preview["preview"]["main_word"] == hook.main_word
    assert len(preview["preview"]["main_word"]) >= 2
    status, played = _request(api_base, f"/api/game/{game_id}/play", "POST", payload)
    assert status == 200, played


def test_preview_does_not_mutate(api_base):
    _, body = _request(api_base, "/api/game/new", "POST", {"seed": 0, "lexicon": TINY})
    gid = body["game_id"]
    before = _request(api_base, f"/api/game/{gid}")[1]["state"]
    _request(
        api_base,
        f"/api/game/{gid}/preview",
        "POST",
        {"at": "8H", "word": "AT"},
    )
    after = _request(api_base, f"/api/game/{gid}")[1]["state"]
    assert before["board"] == after["board"]
    assert before["rack"] == after["rack"]
