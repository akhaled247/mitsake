"""Seeded, seat-swapped local feasibility games against pinned MAGPIE v0.2.0."""
from __future__ import annotations

import argparse
import hashlib
import json
import queue
import re
import subprocess
import sys
import threading
import time
from collections import Counter
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.macondo_match import _search_agent
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.m692_public_data import FORBIDDEN_FIELDS, VIEW_FIELDS, deserialize_view, serialize_view
from scrabble_engine.moves import Move, notation, pass_move
from scrabble_engine.tiles import Tile, rack_token

MAGPIE_HOME = REPO / ".tools" / "magpie-v0.2.0"
MAGPIE_EXE = MAGPIE_HOME / "magpie-0.2.0-windows-x64.exe"
MAGPIE_DATA = MAGPIE_HOME / "data"
LEXICON_FILE = ROOT / "lexicons" / "nwl23.txt"
EXPECTED_MAGPIE_SHA256 = "265bab7140c1d3a36e2260f4f3a19b236926a61557611f59d73532c93cbad40c"
SEARCH_TLIM_SECONDS = 1.2
SEARCH_PLIES = 7
ENDGAME_TLIM_SECONDS = 3.0
WORKERS = 4
GAME_CLOCK_MS = 60_000.0
MAX_TURNS = 160
STARTUP_HANDSHAKE_TIMEOUT_SECONDS = 10.0
STARTUP_MAX_ATTEMPTS = 2


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _encode_row(row: list[Tile | None]) -> str:
    out: list[str] = []
    empty = 0
    for tile in row:
        if tile is None:
            empty += 1
            continue
        if empty:
            out.append(str(empty))
            empty = 0
        out.append(tile.token())
    if empty:
        out.append(str(empty))
    return "".join(out)


def _tokens_from_unseen(view) -> list[str]:
    tokens: list[str] = []
    for token, count in view.unseen.items():
        if token not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ?" or int(count) < 0:
            raise ValueError("public unseen multiset has an invalid tile")
        tokens.extend([str(token)] * int(count))
    if len(tokens) != view.opponent_rack_size + view.bag_count:
        raise ValueError("public unseen multiset does not match rack plus bag size")
    return tokens


def build_public_cgp(view) -> tuple[str, str]:
    """Return a current-player-first CGP and permitted hidden-rack policy.

    With a nonempty bag, MAGPIE receives no opponent rack and `simulate -`
    samples it natively from all public unseen tiles. With an empty bag, the
    opponent rack is exactly the public unseen multiset and may be supplied.
    """
    unseen = _tokens_from_unseen(view)
    own = rack_token(view.rack)
    if view.bag_count == 0:
        if len(unseen) != view.opponent_rack_size or len(unseen) > 7:
            raise ValueError("empty-bag unseen tiles do not uniquely determine opponent rack")
        opponent = "".join(sorted(unseen))
        rack_policy = "publicly_deduced_empty_bag"
    else:
        if view.opponent_rack_size != 7 or len(view.rack) != 7:
            raise ValueError("nonempty-bag position must have full racks")
        opponent = ""
        rack_policy = "magpie_native_random_unseen"
    board = "/".join(_encode_row(row) for row in view.board.grid)
    first, second = view.scores[view.player], view.scores[1 - view.player]
    cgp = f"{board} {own}/{opponent} {first}/{second} {view.consecutive_zeros}"
    return cgp, rack_policy


_RANK_MARKER = re.compile(r"(?<!\S)(\d+):\s*")
_PLAY = re.compile(r"^([0-9]+[A-Oa-o]|[A-Oa-o][0-9]+)\s+([A-Za-z.?()]+)")
_EXCHANGE = re.compile(r"^\(exch\s+([A-Z?]+)\)", re.IGNORECASE)
_ENDGAME_STATUS = re.compile(
    r"Endgame\s+\(depth:\s*(\d+),\s*time:\s*([0-9.]+)s,\s*status:\s*(\w+)\)",
    re.IGNORECASE,
)


def parse_rank_one(output: str, view) -> tuple[Move, str]:
    rows: list[str] = []
    for line in output.splitlines():
        markers = list(_RANK_MARKER.finditer(line))
        for index, marker in enumerate(markers):
            if marker.group(1) != "1":
                continue
            end = markers[index + 1].start() if index + 1 < len(markers) else len(line)
            rows.append(line[marker.end() : end].strip())
    if not rows:
        raise ValueError(f"MAGPIE emitted no rank-one action row: {output[-1000:]!r}")
    row = rows[-1]
    if row.lower().startswith("pass"):
        return pass_move(), "PASS"
    exchange = _EXCHANGE.match(row)
    if exchange:
        move = Move(kind="exchange", exchange=tuple(exchange.group(1).upper()))
        return move, row[: exchange.end()]
    play = _PLAY.match(row)
    if not play:
        raise ValueError(f"unrecognized MAGPIE rank-one row: {row!r}")
    action = f"{play.group(1)} {play.group(2)}"
    return parse_macondo_play_line(view.board, action, view.lexicon), action


def parse_endgame_choice(output: str, view) -> tuple[Move, str, dict]:
    status = _ENDGAME_STATUS.search(output)
    if not status:
        raise ValueError("MAGPIE endgame output lacks depth/time/status provenance")
    provenance = {
        "endgame_depth": int(status.group(1)),
        "reported_search_seconds": float(status.group(2)),
        "status": status.group(3).lower(),
    }
    for line in output[status.end() :].splitlines():
        text = line.strip()
        if not text or text.startswith("Play"):
            continue
        if text.lower().startswith("pass"):
            return pass_move(), "PASS", provenance
        exchange = _EXCHANGE.match(text)
        if exchange:
            return Move(kind="exchange", exchange=tuple(exchange.group(1).upper())), text[: exchange.end()], provenance
        play = _PLAY.match(text)
        if play:
            action = f"{play.group(1)} {play.group(2)}"
            return parse_macondo_play_line(view.board, action, view.lexicon), action, provenance
    raise ValueError("MAGPIE endgame output has no principal action")


class MagpieProcess:
    def __init__(
        self,
        seed: int,
        *,
        startup_timeout: float = STARTUP_HANDSHAKE_TIMEOUT_SECONDS,
        startup_attempts: int = STARTUP_MAX_ATTEMPTS,
        startup_event: Callable[[dict], None] | None = None,
    ) -> None:
        if startup_timeout <= 0.0:
            raise ValueError("startup_timeout must be positive")
        if startup_attempts < 1 or startup_attempts > STARTUP_MAX_ATTEMPTS:
            raise ValueError(f"startup_attempts must be between 1 and {STARTUP_MAX_ATTEMPTS}")
        actual = sha256(MAGPIE_EXE)
        if actual != EXPECTED_MAGPIE_SHA256:
            raise RuntimeError(f"MAGPIE executable hash mismatch: {actual}")
        if not (MAGPIE_DATA / "strategy" / "winpct_english.csv").is_file():
            raise RuntimeError("local feasibility-only MAGPIE win% table is missing")
        self.seed = seed
        self.process: subprocess.Popen | None = None
        self.lines: queue.Queue[str | None] = queue.Queue()
        self.reader: threading.Thread | None = None
        self.startup_event = startup_event
        self.startup_attempts_used = 0
        for attempt in range(1, startup_attempts + 1):
            attempt_started = time.perf_counter()
            self._emit_startup_event({
                "phase": "attempt_started", "attempt": attempt,
                "timeout_seconds": startup_timeout,
            })
            process: subprocess.Popen | None = None
            try:
                process = subprocess.Popen(
                    [str(MAGPIE_EXE)], cwd=MAGPIE_HOME, stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, bufsize=1,
                    text=True, encoding="utf-8", errors="replace",
                )
                self.process = process
                self.lines = queue.Queue()
                self.reader = threading.Thread(target=self._read, daemon=True)
                self.reader.start()
                self._write(f"set -lex NWL23 -ld english -threads {WORKERS} -sinfer false")
                # This handshake is process setup and has its own timer. It is
                # never issued as a retry wrapper around a live game search.
                self._command("version", marker="0.2.0", timeout=startup_timeout)
                if process.poll() is not None:
                    raise RuntimeError("MAGPIE exited immediately after startup handshake")
            except (OSError, RuntimeError, TimeoutError) as error:
                exited = process is None or self._stop_and_reap(process)
                self.startup_attempts_used = attempt
                self._emit_startup_event({
                    "phase": "attempt_failed", "attempt": attempt,
                    "elapsed_ms": round((time.perf_counter() - attempt_started) * 1000.0, 3),
                    "exit_code": None if process is None else process.poll(),
                    "process_exited": exited,
                    "error_type": type(error).__name__, "error": str(error)[:300],
                })
                if attempt >= startup_attempts or not exited:
                    raise RuntimeError(
                        "MAGPIE startup handshake failed; retry requires a confirmed exited process"
                    ) from error
                continue
            self.startup_attempts_used = attempt
            try:
                self._emit_startup_event({
                    "phase": "ready", "attempt": attempt,
                    "elapsed_ms": round((time.perf_counter() - attempt_started) * 1000.0, 3),
                    "pid": process.pid, "process_exited": False,
                })
            except Exception:
                self._stop_and_reap(process)
                raise
            return
        raise RuntimeError("MAGPIE startup exhausted its bounded attempts")

    def _emit_startup_event(self, event: dict) -> None:
        if self.startup_event is not None:
            self.startup_event(event)

    def _read(self) -> None:
        assert self.process is not None and self.process.stdout is not None
        for line in self.process.stdout:
            self.lines.put(line.rstrip("\r\n"))
        self.lines.put(None)

    def _write(self, command: str) -> None:
        if self.process is None or self.process.poll() is not None or self.process.stdin is None:
            raise RuntimeError("MAGPIE process exited")
        self.process.stdin.write(command + "\n")
        self.process.stdin.flush()

    def _command(self, command: str, *, marker: str, timeout: float) -> str:
        self._write(command)
        out: list[str] = []
        deadline = time.perf_counter() + timeout
        while True:
            remaining = deadline - time.perf_counter()
            if remaining <= 0:
                raise TimeoutError(f"MAGPIE command timed out waiting for {marker!r}")
            try:
                line = self.lines.get(timeout=remaining)
            except queue.Empty as exc:
                raise TimeoutError(f"MAGPIE command timed out waiting for {marker!r}") from exc
            if line is None:
                raise RuntimeError("MAGPIE closed stdout before command completed")
            out.append(line)
            if marker in line:
                return "\n".join(out)

    def choose(self, view, decision_index: int) -> tuple[Move, dict]:
        cgp, rack_policy = build_public_cgp(view)
        self._write("cgp " + cgp)
        self._write(f"rg {rack_token(view.rack)} -seed {self.seed + decision_index}")
        exact = view.bag_count == 0
        if exact:
            command = f"endgame -etlim {ENDGAME_TLIM_SECONDS:.3f} -etopk 8 -seed {self.seed + decision_index}"
            mode = "exact_bag_empty"
            timeout = ENDGAME_TLIM_SECONDS + 5.0
        else:
            command = (
                f"simulate - -plies {SEARCH_PLIES} -tlim {SEARCH_TLIM_SECONDS:.3f} -threads {WORKERS} "
                f"-sinfer false -seed {self.seed + decision_index}"
            )
            mode = "monte_carlo_native_unseen"
            timeout = SEARCH_TLIM_SECONDS + 5.0
        output = self._command(command + "\nversion", marker="0.2.0", timeout=timeout)
        exact_meta: dict = {}
        if exact:
            try:
                move, action, exact_meta = parse_endgame_choice(output, view)
            except ValueError:
                move, action = parse_rank_one(output, view)
                mode = "exact_inconclusive_static_fallback"
            else:
                if exact_meta["status"] != "finished":
                    move, action = parse_rank_one(output, view)
                    mode = "exact_inconclusive_static_fallback"
        else:
            move, action = parse_rank_one(output, view)
        iteration_match = re.findall(r"\bIters:\s*(\d+)", output)
        time_match = re.findall(r"\bTime:\s*([0-9.]+)\s*seconds", output)
        status_match = re.findall(r"\bStatus:\s*(.+)", output)
        provenance = {
            "mode": mode,
            "rack_policy": rack_policy,
            "action": action,
            "iterations": int(iteration_match[-1]) if iteration_match else None,
            "reported_search_seconds": exact_meta.get("reported_search_seconds") if exact else float(time_match[-1]) if time_match else None,
            "status": exact_meta.get("status") if exact else status_match[-1].strip() if status_match else None,
            "exact_complete": bool(exact and mode == "exact_bag_empty" and exact_meta.get("status") == "finished"),
            "endgame_depth": exact_meta.get("endgame_depth"),
            "worker_threads": WORKERS,
            "winpct_sha256": sha256(MAGPIE_DATA / "strategy" / "winpct_english.csv"),
        }
        if not exact and (provenance["iterations"] is None or provenance["iterations"] <= 0):
            raise RuntimeError("MAGPIE simulation produced no completed iterations")
        return move, provenance

    @staticmethod
    def _stop_and_reap(process: subprocess.Popen) -> bool:
        if process.poll() is None:
            try:
                if process.stdin is not None:
                    process.stdin.write("quit\n")
                    process.stdin.flush()
                process.wait(timeout=1.0)
            except (OSError, subprocess.TimeoutExpired):
                try:
                    process.kill()
                    process.wait(timeout=2.0)
                except (OSError, subprocess.TimeoutExpired):
                    pass
        return process.poll() is not None

    def close(self) -> None:
        if self.process is not None:
            self._stop_and_reap(self.process)


def _forfeit(game: Game, player: int) -> dict:
    game.over = True
    game.end_reason = "clock_forfeit"
    return {"forfeit_player": player, "winner": 1 - player, "spread": None}


def _walk_keys_without_private_fields(value) -> None:
    if isinstance(value, dict):
        private = FORBIDDEN_FIELDS.intersection(value)
        if private:
            raise ValueError(f"trace contains forbidden hidden-state keys: {sorted(private)}")
        for nested in value.values():
            _walk_keys_without_private_fields(nested)
    elif isinstance(value, list):
        for nested in value:
            _walk_keys_without_private_fields(nested)


def audit_trace(path: Path, lexicon: Lexicon) -> dict:
    """Replay each recorded decision from public data only; never opens Game state."""
    groups: dict[tuple[int, int], dict] = {}
    magpie_rows = 0
    exact_rows = 0
    pass_rows = 0
    through_rows = 0
    blank_rows = 0
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        row = json.loads(line)
        _walk_keys_without_private_fields(row)
        if row["event_type"] == "game_start":
            key = (int(row["seed"]), int(row["magpie_seat"]))
            if key in groups:
                raise ValueError(f"duplicate game start for {key}")
            groups[key] = {"next_turn": 0, "board": None, "scores": None, "next_player": None,
                           "last_bag_after": None, "turns": 0, "game_end": None}
            continue
        if row["event_type"] == "completed_decision":
            key = (int(row["source_seed"]), int(row["magpie_seat"]))
            if key not in groups:
                raise ValueError(f"turn {line_number} has no corresponding game start")
            state = groups[key]
            if int(row["turn_index"]) != state["next_turn"]:
                raise ValueError(f"nonconsecutive turn at trace line {line_number}")
            view_data = row["public_view_before"]
            if set(view_data) != VIEW_FIELDS:
                raise ValueError(f"public view schema mismatch at trace line {line_number}")
            view = deserialize_view(view_data, lexicon)
            board_before = view.board.copy()
            if state["board"] is not None:
                now = [[None if tile is None else tile.token() for tile in line] for line in view.board.grid]
                if now != state["board"] or list(view.scores) != state["scores"]:
                    raise ValueError(f"public replay diverged at trace line {line_number}")
                if view.player != state["next_player"] or view.bag_count != state["last_bag_after"]:
                    raise ValueError(f"public replay turn/bag discontinuity at trace line {line_number}")
            move = parse_macondo_play_line(board_before, row["move"], lexicon)
            if move.kind != row["move_kind"] or move.score != int(row["move_score"]):
                raise ValueError(f"recorded action/score mismatch at trace line {line_number}")
            rack_counts = Counter("?" if tile.is_blank else tile.letter for tile in view.rack)
            if move.kind == "play":
                for placement in move.placements:
                    tile = "?" if placement.is_blank else placement.letter
                    if rack_counts[tile] <= 0:
                        raise ValueError(f"recorded play exceeds public rack at trace line {line_number}")
                    rack_counts[tile] -= 1
                for placement in move.placements:
                    view.board.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
            elif move.kind == "exchange":
                if view.bag_count < 7:
                    raise ValueError(f"recorded exchange below public bag minimum at trace line {line_number}")
                for tile in move.exchange:
                    if rack_counts[tile] <= 0:
                        raise ValueError(f"recorded exchange exceeds public rack at trace line {line_number}")
                    rack_counts[tile] -= 1
            scores = list(row["scores_after"])
            if row.get("game_over") and row.get("end_reason") in ("playout", "six_zeros"):
                pass  # End-of-game rack settlement is not reconstructed from hidden racks.
            elif scores != list(row["scores_before"]):
                expected_scores = list(row["scores_before"])
                expected_scores[view.player] += move.score
                if scores != expected_scores:
                    raise ValueError(f"score transition mismatch at trace line {line_number}")
            state.update({
                "next_turn": int(row["turn_index"]) + 1,
                "board": [[None if tile is None else tile.token() for tile in line] for line in view.board.grid],
                "scores": list(row["scores_after"]), "next_player": 1 - view.player,
                "last_bag_after": int(row["bag_count_after"]), "turns": state["turns"] + 1,
            })
            if row["actor"] == "MAGPIE":
                magpie_rows += 1
                provenance = row["search_provenance"]
                expected_policy = "publicly_deduced_empty_bag" if view.bag_count == 0 else "magpie_native_random_unseen"
                if provenance.get("rack_policy") != expected_policy:
                    raise ValueError(f"MAGPIE rack policy mismatch at trace line {line_number}")
                if view.bag_count == 0:
                    exact_rows += int(bool(provenance.get("exact_complete")))
                elif provenance.get("mode") != "monte_carlo_native_unseen":
                    raise ValueError(f"MAGPIE nonempty-bag search did not use native unseen sampling at line {line_number}")
                action_move = parse_macondo_play_line(board_before, provenance["action"], lexicon)
                same = (
                    action_move.kind == move.kind
                    and (action_move.placement_key() == move.placement_key() if move.kind == "play"
                         else action_move.exchange == move.exchange if move.kind == "exchange" else True)
                )
                if not same:
                    raise ValueError(f"MAGPIE selected action differs from applied move at line {line_number}")
                pass_rows += int(move.kind == "pass")
                through_rows += int("(" in provenance["action"] or ")" in provenance["action"])
                blank_rows += int(any(ch.islower() for ch in provenance["action"]))
            continue
        if row["event_type"] == "game_end":
            candidates = [candidate for candidate in groups if candidate[0] == int(row["source_seed"])
                          and candidate[1] == int(row["magpie_seat"])]
            if len(candidates) != 1:
                raise ValueError(f"game end at trace line {line_number} has no unique start")
            state = groups[candidates[0]]
            if not state["turns"]:
                raise ValueError(f"game at trace line {line_number} has no replayed turns")
            if state["scores"] != list(row["scores"]):
                raise ValueError(f"terminal score mismatch at trace line {line_number}")
            state["game_end"] = row
    if not groups or any(state["game_end"] is None for state in groups.values()):
        raise ValueError("trace does not contain terminal summaries for every started game")
    return {
        "games": len(groups), "completed_public_turns": sum(s["turns"] for s in groups.values()),
        "magpie_turns": magpie_rows, "bag_empty_exact_completions": exact_rows,
        "magpie_passes": pass_rows, "through_tile_actions": through_rows,
        "blank_actions": blank_rows, "hidden_state_fields": 0,
    }


def run_game(seed: int, magpie_seat: int, *, progress_path: Path, lexicon: Lexicon) -> dict:
    setup_started = time.perf_counter()
    game = Game.new(lexicon, seed=seed)
    def record_startup(event: dict) -> None:
        row = {
            "event_type": "opponent_startup", "source_seed": seed,
            "magpie_seat": magpie_seat, "clock_accounting": "resident setup excluded",
            **event,
        }
        with progress_path.open("a", encoding="utf-8", buffering=1) as startup_log:
            startup_log.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")

    magpie = MagpieProcess(seed * 1000 + magpie_seat, startup_event=record_startup)
    champion = _search_agent(seed)
    # Trie construction is process setup, not a decision. Warm it before the
    # cumulative game clock starts so the first actor turn is not charged setup.
    from scrabble_engine.native_bridge import _ensure_trie
    _ensure_trie(lexicon)
    setup_wall_ms = (time.perf_counter() - setup_started) * 1000.0
    clocks = [0.0, 0.0]
    events = 0
    result: dict | None = None
    with progress_path.open("a", encoding="utf-8", buffering=1) as progress:
        progress.write(json.dumps({
            "event_type": "game_start", "seed": seed, "magpie_seat": magpie_seat,
            "magpie_sha256": EXPECTED_MAGPIE_SHA256, "clock_cap_ms_per_side": GAME_CLOCK_MS,
            "search_tlim_seconds": SEARCH_TLIM_SECONDS, "search_plies": SEARCH_PLIES,
            "endgame_tlim_seconds": ENDGAME_TLIM_SECONDS,
        }, sort_keys=True) + "\n")
        try:
            for turn_index in range(MAX_TURNS):
                if game.over:
                    break
                player = game.turn
                view = game.public_view(player)
                public_before = serialize_view(view)
                if FORBIDDEN_FIELDS.intersection(public_before):
                    raise RuntimeError("public view contains a hidden rack field")
                progress.write(json.dumps({
                    "event_type": "decision_start", "source_seed": seed,
                    "turn_index": turn_index, "player": player, "actor":
                    "MAGPIE" if player == magpie_seat else "Mitsake champion",
                    "public_view_before": public_before,
                    "charged_game_wall_ms_before": round(clocks[player], 3),
                }, sort_keys=True, separators=(",", ":")) + "\n")
                started = time.perf_counter()
                provenance: dict
                if player == magpie_seat:
                    move, provenance = magpie.choose(view, turn_index)
                    actor = "MAGPIE"
                else:
                    # Pass the actual remaining side clock through exact search,
                    # root generation, and the legacy depth-1 native path.
                    champion.total_decision_deadline_ms = max(
                        1.0, GAME_CLOCK_MS - clocks[player] - 50.0
                    )
                    champion.search_cooperative_movegen_deadline = True
                    move = champion.choose(view)
                    actor = "Mitsake champion"
                    provenance = {"mode": "champion_default_clock_bounded", "depth": 1,
                                  "trials": 4, "candidates": 6,
                                  "decision_budget_ms": champion.total_decision_deadline_ms,
                                  "stats": None if champion.last_stats is None else champion.last_stats.to_dict()}
                elapsed = (time.perf_counter() - started) * 1000.0
                clocks[player] += elapsed
                if clocks[player] > GAME_CLOCK_MS:
                    result = _forfeit(game, player)
                    progress.write(json.dumps({
                        "event_type": "clock_forfeit", "turn_index": turn_index,
                        "player": player, "charged_turn_wall_ms": round(elapsed, 3),
                        "charged_game_wall_ms": round(clocks[player], 3),
                        "clock_cap_ms": GAME_CLOCK_MS,
                        "public_view_before": public_before,
                        "timeout_provenance": provenance,
                    }, sort_keys=True) + "\n")
                    break
                move_text = notation(game.board, move)
                scores_before = list(game.scores)
                bag_before = len(game.bag)
                game.apply(move)
                event = {
                    "event_type": "completed_decision", "source_seed": seed,
                    "turn_index": turn_index, "player": player, "magpie_seat": magpie_seat, "actor": actor,
                    "public_view_before": public_before, "move": move_text,
                    "move_kind": move.kind, "move_score": move.score,
                    "score_delta_total": game.scores[player] - scores_before[player],
                    "scores_before": scores_before, "scores_after": list(game.scores),
                    "bag_count_before": bag_before, "bag_count_after": len(game.bag),
                    "game_over": game.over, "end_reason": game.end_reason,
                    "decision_wall_ms": round(elapsed, 3),
                    "game_total_wall_ms_for_actor_ms": round(clocks[player], 3),
                    "search_provenance": provenance,
                }
                progress.write(json.dumps(event, sort_keys=True, separators=(",", ":")) + "\n")
                events += 1
            if result is None:
                if not game.over:
                    game.over = True
                    game.end_reason = "turn_limit"
                result = {
                    "winner": 0 if game.scores[0] > game.scores[1] else 1 if game.scores[1] > game.scores[0] else None,
                    "spread": game.scores[0] - game.scores[1],
                    "forfeit_player": None,
                }
            summary = {
                "event_type": "game_end", "source_seed": seed, "magpie_seat": magpie_seat,
                "scores": list(game.scores), "winner": result["winner"], "spread": result["spread"],
                "forfeit_player": result["forfeit_player"], "end_reason": game.end_reason,
                "completed_decisions": events, "charged_game_wall_ms_by_seat": [round(v, 3) for v in clocks],
                "charged_game_wall_ms_by_engine": {
                    "MAGPIE": round(clocks[magpie_seat], 3),
                    "Mitsake champion": round(clocks[1 - magpie_seat], 3),
                },
                "clock_cap_ms_per_side": GAME_CLOCK_MS,
                "decision_clock_definition": "wall from choose entry through selected-action parse; agent and MAGPIE helper are resident before game clock starts",
                "resident_setup_wall_ms_excluded": round(setup_wall_ms, 3),
            }
            progress.write(json.dumps(summary, sort_keys=True) + "\n")
            return summary
        finally:
            magpie.close()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--progress", type=Path, required=True)
    parser.add_argument("--summary", type=Path, required=True)
    parser.add_argument("--games", type=int, default=2)
    args = parser.parse_args()
    if args.games != 2:
        parser.error("this feasibility runner requires exactly two seat-swapped games")
    if sha256(MAGPIE_EXE) != EXPECTED_MAGPIE_SHA256:
        raise SystemExit("pinned MAGPIE executable hash mismatch")
    if args.progress.exists() or args.summary.exists():
        raise SystemExit("refusing to overwrite feasibility artifacts")
    args.progress.parent.mkdir(parents=True, exist_ok=True)
    args.summary.parent.mkdir(parents=True, exist_ok=True)
    args.progress.open("x", encoding="utf-8").close()
    lexicon = Lexicon(LEXICON_FILE.read_text(encoding="utf-8").splitlines(), name="NWL23", path=str(LEXICON_FILE))
    outputs = []
    for offset, magpie_seat in enumerate((1, 0)):
        outputs.append(run_game(args.seed, magpie_seat, progress_path=args.progress, lexicon=lexicon))
    trace_audit = audit_trace(args.progress, lexicon)
    results = [row["winner"] for row in outputs]
    summary = {
        "experiment": "M1083 MAGPIE seat-swapped feasibility pair",
        "source_seed": args.seed,
        "games": outputs,
        "trace_audit": trace_audit,
        "seat_swapped_coverage": len(outputs) == 2 and {g["magpie_seat"] for g in outputs} == {0, 1},
        "all_games_completed": all(g["end_reason"] in ("playout", "six_zeros") and g["forfeit_player"] is None for g in outputs),
        "magpie_wins": sum(g["winner"] == g["magpie_seat"] for g in outputs),
        "magpie_draws": sum(g["winner"] is None for g in outputs),
        "clock_cap_ms_per_side": GAME_CLOCK_MS,
        "decision_sim_cap_seconds": SEARCH_TLIM_SECONDS,
        "empty_bag_search_cap_seconds": ENDGAME_TLIM_SECONDS,
        "magpie_workers": WORKERS,
        "champion": {"depth": 1, "candidates": 6, "trials": 4, "rollout": "legacy/max_score", "native_workers": 4},
        "magpie_sha256": EXPECTED_MAGPIE_SHA256,
        "winpct_sha256": sha256(MAGPIE_DATA / "strategy" / "winpct_english.csv"),
        "winpct_use": "20-game sparse development table, feasibility only; no strength inference",
        "progress_path": str(args.progress),
        "runner_sha256": sha256(Path(__file__).resolve()),
    }
    args.summary.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, sort_keys=True))
    return 0 if summary["seat_swapped_coverage"] and summary["all_games_completed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
