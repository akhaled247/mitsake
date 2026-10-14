"""Localhost HTTP server for human vs engine play."""

from __future__ import annotations

import json
import re
import sys
import threading
import uuid
from dataclasses import dataclass, field
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from .agents import make_agent
from .analysis import analyze_position
from .game import Game
from .lexicon import default_lexicon_path, get_cached_lexicon, load_wordlist
from .moves import Move, pass_move, placements_from_word
from .rules import IllegalMove, Placement, score_placements
from .tiles import LETTER_VALUES
from .web_state import AI_PLAYER, HUMAN_PLAYER, premium_map_json, public_state

_WEB_ROOT = Path(__file__).resolve().parent.parent / "web"
_GAME_ID_RE = re.compile(r"^[0-9a-f]{32}$")
_MAX_BODY = 64_000


@dataclass
class GameSession:
    game: Game
    agent_name: str
    agent_seed: int
    candidates: int
    trials: int
    last_ai_move: dict | None = field(default=None)


class GameStore:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._sessions: dict[str, GameSession] = {}

    def create(
        self,
        lexicon_path: str,
        *,
        seed: int = 0,
        endgame_mode: str = "wespa_double",
        agent: str = "heuristic",
        agent_seed: int | None = None,
        candidates: int = 6,
        trials: int = 4,
    ) -> tuple[str, GameSession]:
        lexicon = get_cached_lexicon(lexicon_path)
        game = Game.new(lexicon, seed=seed, endgame_mode=endgame_mode)
        session = GameSession(
            game=game,
            agent_name=agent,
            agent_seed=agent_seed if agent_seed is not None else seed,
            candidates=candidates,
            trials=trials,
        )
        game_id = uuid.uuid4().hex
        with self._lock:
            self._sessions[game_id] = session
        return game_id, session

    def get(self, game_id: str) -> GameSession | None:
        with self._lock:
            return self._sessions.get(game_id)

    def delete(self, game_id: str) -> bool:
        with self._lock:
            return self._sessions.pop(game_id, None) is not None


STORE = GameStore()
_DEFAULT_LEXICON = str(default_lexicon_path())


def _agent_for_session(session: GameSession):
    move_index = len(session.game.history)
    return make_agent(
        session.agent_name,
        seed=session.agent_seed + move_index,
        candidates=session.candidates,
        trials=session.trials,
    )


def _placements_from_payload(game: Game, payload: dict) -> tuple[str | None, tuple[Placement, ...]]:
    if "at" in payload and "word" in payload:
        direction, raw = placements_from_word(game.board, str(payload["at"]), str(payload["word"]))
        return direction, tuple(raw)
    placements = payload.get("placements")
    if not isinstance(placements, list) or not placements:
        raise IllegalMove("play needs at, word or a non-empty placements list")
    parsed: list[Placement] = []
    for item in placements:
        if not isinstance(item, dict):
            raise IllegalMove("each placement must be an object")
        try:
            row = int(item["row"])
            col = int(item["col"])
            letter = str(item["letter"]).upper()
            is_blank = bool(item.get("is_blank", False))
        except (KeyError, TypeError, ValueError) as error:
            raise IllegalMove(f"bad placement: {error}") from error
        parsed.append(Placement(row, col, letter, is_blank))
    direction = payload.get("direction")
    if direction is not None:
        direction = str(direction).upper()
        if direction not in ("H", "V"):
            raise IllegalMove("direction must be H or V")
    else:
        direction = None
    return direction, tuple(parsed)


def _score_preview(game: Game, payload: dict) -> dict:
    direction, placements = _placements_from_payload(game, payload)
    scored = score_placements(game.board, placements, game.lexicon, direction=direction)
    return {
        "score": scored.score,
        "words": list(scored.words),
        "main_word": scored.main_word,
        "direction": scored.direction,
        "row": scored.row,
        "col": scored.col,
    }


def _apply_human_play(session: GameSession, payload: dict) -> None:
    game = session.game
    if game.over:
        raise IllegalMove("the game is over")
    if game.turn != HUMAN_PLAYER:
        raise IllegalMove("not your turn")
    direction, placements = _placements_from_payload(game, payload)
    game.apply(Move(kind="play", placements=placements, direction=direction))


def _apply_exchange(session: GameSession, payload: dict) -> None:
    game = session.game
    if game.over:
        raise IllegalMove("the game is over")
    if game.turn != HUMAN_PLAYER:
        raise IllegalMove("not your turn")
    tiles = payload.get("tiles")
    if tiles is None:
        raise IllegalMove("exchange needs tiles")
    if isinstance(tiles, str):
        letters = tuple(tiles.upper())
    elif isinstance(tiles, list):
        letters = tuple(str(item).upper() for item in tiles)
    else:
        raise IllegalMove("tiles must be a string or list")
    game.apply(Move(kind="exchange", exchange=letters))


def _apply_pass(session: GameSession) -> None:
    game = session.game
    if game.over:
        raise IllegalMove("the game is over")
    if game.turn != HUMAN_PLAYER:
        raise IllegalMove("not your turn")
    game.apply(pass_move())


def _run_ai_turn(session: GameSession) -> dict:
    game = session.game
    if game.over:
        raise IllegalMove("the game is over")
    if game.turn != AI_PLAYER:
        raise IllegalMove("AI cannot move now")
    agent = _agent_for_session(session)
    move = agent.choose(game.public_view(AI_PLAYER))
    before_scores = list(game.scores)
    game.apply(move)
    event = game.history[-1]
    info = {
        "notation": event["notation"],
        "score": event["score"],
        "scores": event["scores"],
        "delta": event["scores"][AI_PLAYER] - before_scores[AI_PLAYER],
    }
    session.last_ai_move = info
    return info


def _json_response(handler: BaseHTTPRequestHandler, status: int, payload: Any) -> None:
    body = json.dumps(payload).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def _read_json(handler: BaseHTTPRequestHandler) -> dict:
    length = int(handler.headers.get("Content-Length", "0") or "0")
    if length > _MAX_BODY:
        raise ValueError("request body too large")
    raw = handler.rfile.read(length) if length else b"{}"
    try:
        data = json.loads(raw.decode("utf-8") or "{}")
    except json.JSONDecodeError as error:
        raise ValueError("invalid JSON") from error
    if not isinstance(data, dict):
        raise ValueError("JSON body must be an object")
    return data


def _static_path(url_path: str) -> Path | None:
    if url_path in ("/", "/index.html"):
        return _WEB_ROOT / "index.html"
    if url_path.startswith("/"):
        candidate = (_WEB_ROOT / url_path.lstrip("/")).resolve()
        try:
            candidate.relative_to(_WEB_ROOT.resolve())
        except ValueError:
            return None
        if candidate.is_file():
            return candidate
    return None


_CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".svg": "image/svg+xml",
    ".ico": "image/x-icon",
}


class ScrabbleHandler(BaseHTTPRequestHandler):
    server_version = "scrabble-web/0.1"

    def log_message(self, format: str, *args) -> None:  # noqa: A003
        if self.server.log_requests:
            super().log_message(format, *args)

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = parsed.path
        try:
            if path == "/api/health":
                return _json_response(self, HTTPStatus.OK, {"ok": True})
            if path == "/api/board":
                return _json_response(
                    self,
                    HTTPStatus.OK,
                    {"premiums": premium_map_json(), "letter_values": LETTER_VALUES, "size": 15},
                )
            if path.startswith("/api/game/"):
                game_id = path[len("/api/game/") :].strip("/")
                if game_id and "/" not in game_id:
                    return self._handle_get_game(game_id)
            static = _static_path(path)
            if static is not None:
                return self._serve_file(static)
            _json_response(self, HTTPStatus.NOT_FOUND, {"error": "not found"})
        except (IllegalMove, ValueError) as error:
            _json_response(self, HTTPStatus.BAD_REQUEST, {"error": str(error)})

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = parsed.path
        try:
            if path == "/api/game/new":
                return self._handle_new_game()
            if path == "/api/analyze":
                return self._handle_analyze()
            if path.startswith("/api/game/"):
                remainder = path[len("/api/game/") :]
                parts = remainder.split("/")
                if len(parts) == 2 and _GAME_ID_RE.fullmatch(parts[0]):
                    game_id, action = parts[0], parts[1]
                    return self._handle_game_action(game_id, action)
            _json_response(self, HTTPStatus.NOT_FOUND, {"error": "not found"})
        except (IllegalMove, ValueError) as error:
            _json_response(self, HTTPStatus.BAD_REQUEST, {"error": str(error)})

    def _serve_file(self, path: Path) -> None:
        data = path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", _CONTENT_TYPES.get(path.suffix.lower(), "application/octet-stream"))
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _session_or_404(self, game_id: str) -> GameSession:
        if not _GAME_ID_RE.fullmatch(game_id):
            raise ValueError("invalid game id")
        session = STORE.get(game_id)
        if session is None:
            raise ValueError("unknown game")
        return session

    def _handle_get_game(self, game_id: str) -> None:
        session = self._session_or_404(game_id)
        _json_response(
            self,
            HTTPStatus.OK,
            {"game_id": game_id, "state": public_state(session.game, last_ai_move=session.last_ai_move)},
        )

    def _handle_new_game(self) -> None:
        payload = _read_json(self)
        lexicon_path = str(payload.get("lexicon") or _DEFAULT_LEXICON)
        seed = int(payload.get("seed", 0))
        endgame = str(payload.get("endgame", "wespa_double"))
        if endgame not in ("wespa_double", "transfer"):
            raise ValueError("endgame must be wespa_double or transfer")
        agent = str(payload.get("agent", "heuristic"))
        if agent not in ("random", "uniform", "greedy", "heuristic", "search"):
            raise ValueError(f"unknown agent {agent}")
        agent_seed = payload.get("agent_seed")
        agent_seed = int(agent_seed) if agent_seed is not None else None
        candidates = int(payload.get("candidates", 6))
        trials = int(payload.get("trials", 4))
        if not Path(lexicon_path).is_file():
            load_wordlist(lexicon_path)
        game_id, session = STORE.create(
            lexicon_path,
            seed=seed,
            endgame_mode=endgame,
            agent=agent,
            agent_seed=agent_seed,
            candidates=candidates,
            trials=trials,
        )
        _json_response(
            self,
            HTTPStatus.CREATED,
            {
                "game_id": game_id,
                "agent": agent,
                "state": public_state(session.game),
            },
        )

    def _handle_game_action(self, game_id: str, action: str) -> None:
        session = self._session_or_404(game_id)
        payload = _read_json(self)
        if action == "preview":
            if session.game.turn != HUMAN_PLAYER or session.game.over:
                raise IllegalMove("cannot preview right now")
            preview = _score_preview(session.game, payload)
            _json_response(self, HTTPStatus.OK, {"preview": preview})
            return
        if action == "play":
            _apply_human_play(session, payload)
            _json_response(self, HTTPStatus.OK, {"state": public_state(session.game)})
            return
        if action == "exchange":
            _apply_exchange(session, payload)
            _json_response(self, HTTPStatus.OK, {"state": public_state(session.game)})
            return
        if action == "pass":
            _apply_pass(session)
            _json_response(self, HTTPStatus.OK, {"state": public_state(session.game)})
            return
        if action == "ai-turn":
            info = _run_ai_turn(session)
            _json_response(
                self,
                HTTPStatus.OK,
                {"ai_move": info, "state": public_state(session.game, last_ai_move=info)},
            )
            return
        if action == "reset":
            lexicon_path = session.game.lexicon.path or _DEFAULT_LEXICON
            new_id, new_session = STORE.create(
                lexicon_path,
                seed=int(payload.get("seed", session.game.seed)),
                endgame_mode=session.game.endgame_mode,
                agent=session.agent_name,
                agent_seed=session.agent_seed,
                candidates=session.candidates,
                trials=session.trials,
            )
            STORE.delete(game_id)
            _json_response(
                self,
                HTTPStatus.OK,
                {"game_id": new_id, "state": public_state(new_session.game)},
            )
            return
        raise ValueError(f"unknown action {action}")

    def _handle_analyze(self) -> None:
        payload = _read_json(self)
        lexicon_path = str(payload.get("lexicon") or _DEFAULT_LEXICON)
        if not Path(lexicon_path).is_file():
            load_wordlist(lexicon_path)
        lexicon = get_cached_lexicon(lexicon_path)
        mode = str(payload.get("mode", "mine"))
        result = analyze_position(
            lexicon,
            mode=mode,
            board_cells=payload.get("board") or [],
            rack_text=str(payload.get("rack", "")),
            opponent_rack_text=str(payload.get("opponent_rack", "")),
            turn=int(payload.get("turn", 0)),
            your_score=int(payload.get("your_score", 0)),
            opponent_score=int(payload.get("opponent_score", 0)),
            opponent_rack_size=(
                int(payload["opponent_rack_size"])
                if payload.get("opponent_rack_size") is not None
                else None
            ),
            agent=str(payload.get("agent", "heuristic")),
            top=int(payload.get("top", 8)),
            search_candidates=int(payload.get("candidates", 6)),
            search_trials=int(payload.get("trials", 4)),
            search_seed=int(payload.get("seed", 0)),
        )
        _json_response(self, HTTPStatus.OK, result)


def make_server(host: str = "127.0.0.1", port: int = 8765, *, log_requests: bool = True) -> ThreadingHTTPServer:
    if not _WEB_ROOT.is_dir():
        raise FileNotFoundError(f"web UI directory missing: {_WEB_ROOT}")
    server = ThreadingHTTPServer((host, port), ScrabbleHandler)
    server.log_requests = log_requests
    return server


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Play Scrabble in the browser against the engine")
    parser.add_argument("--host", default="127.0.0.1", help="bind address (default localhost only)")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--lexicon", default=_DEFAULT_LEXICON, help="warm lexicon cache at startup")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args(argv)
    if args.host not in ("127.0.0.1", "localhost", "::1"):
        print("warning: binding outside loopback exposes the game on your network", file=sys.stderr)
    get_cached_lexicon(args.lexicon)
    server = make_server(args.host, args.port, log_requests=not args.quiet)
    url = f"http://{args.host}:{args.port}/"
    print(f"Scrabble UI at {url}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
