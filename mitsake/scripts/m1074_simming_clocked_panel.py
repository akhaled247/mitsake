"""Seedless preflight and bounded seat-swapped M1074 Macondo SIMMING panel."""
from __future__ import annotations

import hashlib
import json
import os
import random
import re
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine import game as game_module
from scrabble_engine import macondo_match
from scrabble_engine.agents import SearchAgent, rust_engine_enabled
from scrabble_engine.board import Board
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_client import macondo_bot_play
from scrabble_engine.macondo_match import play_search_vs_macondo
from scrabble_engine.macondo_move import macondo_paren_word_to_dots, parse_macondo_play_line
from scrabble_engine.macondo_opponents import get_macondo_opponent, require_cgp_bot_helper
from scrabble_engine.moves import generate_plays, notation, parse_at
from scrabble_engine.tiles import EXCHANGE_MIN_BAG, Tile

EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SEED_LEDGER = REPO / "docs" / "plan" / "benchmark-seeds.md"
PREREG = EXP / "M1074_simming_external_preregistration.md"
FREEZE = EXP / "M1074_source_freeze.json"
PILOT = EXP / "M1074_seedless_runner_preflight.json"
CORPUS_AUDIT = EXP / "M1074_macondo_notation_corpus_audit.json"
PROGRESS = EXP / "M1074_game_progress.jsonl"
TURNS = EXP / "M1074_turn_progress.jsonl"
SUMMARY = EXP / "M1074_panel_summary.json"
CLOSEOUT = EXP / "M1074_closeout.md"
SEEDS = tuple(range(20301603, 20301615))
CLOCK_MS = 60_000.0
MACONDO_DECISION_CAP_SEC = 2.5
BOOTSTRAP_REPLICATES = 20_000
BOOTSTRAP_SEED = 10740001
HELPER = REPO / ".tools" / "macondo-cgp-bot-v0.13.9-context-bound-m964.exe"
MACONDO_DIR = REPO / ".tools" / "macondo-v0.13.9-localdata"
MACONDO_EXE = MACONDO_DIR / "macondo.exe"
NWL_KWG = MACONDO_DIR / "data" / "lexica" / "gaddag" / "NWL23.kwg"
NWL_KLV2 = MACONDO_DIR / "data" / "lexica" / "gaddag" / "NWL23.klv2"
PINNED = {
    str(HELPER.relative_to(REPO)).replace("\\", "/"): "5fd165327903aefc617ace8c9d07820555e9a77ad222aad375589ed3fd898e54",
    str(MACONDO_EXE.relative_to(REPO)).replace("\\", "/"): "25d0cca69144b2f309fdb80ae1d56c311f6a996b06c41b1c1bd52d2c8220e070",
    str(NWL_KWG.relative_to(REPO)).replace("\\", "/"): "3e74af981fdd974e107283f686da0fe4b7ec84ad0d825d444330c338c33b91ba",
    str(NWL_KLV2.relative_to(REPO)).replace("\\", "/"): "37dea945c29c3773eb4cd5a4117f3d3256c8b548cd3bf3b5ce8a219cb5e0a3fa",
    str((MACONDO_DIR / "data" / "letterdistributions" / "english").relative_to(REPO)).replace("\\", "/"): "7e32b6d3bcb390417367944161ec3b454e4b18d5a5f10019b28604aa47ea32e6",
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _set_helper_env() -> None:
    os.environ.update({
        "MACONDO_DEFAULT_LEXICON": "NWL23",
        "MACONDO_BOT_DECISION_TIMEOUT_SEC": str(MACONDO_DECISION_CAP_SEC),
        "MACONDO_CGP_BOT_TIMEOUT_SIM": "10",
        "MACONDO_BOT_SIM_THREADS": "1",
        "GOMAXPROCS": "1",
        "SCRABBLE_ENGINE": "rust",
        "MITSAKE_SEARCH_PARALLEL_WORKERS": "1",
        "MITSAKE_NWL23_KLV2_PATH": str(NWL_KLV2.resolve()),
        "MACONDO_DIR": str(MACONDO_DIR.resolve()),
        "MACONDO_DATA_PATH": str((MACONDO_DIR / "data").resolve()),
        "MACONDO_CGP_BOT_EXE": str(HELPER.resolve()),
        "EX043_OPPONENT_VERSION": "v0.13.9+8a2a24b+NWL23.kwg+NWL23.klv2+cgp-bot-context-bound-m964+SIMMING_BOT",
    })
    os.environ.pop("MACONDO_BOT_SEED", None)
    os.environ.pop("MACONDO_BOT_MASTER_SEED", None)
    os.environ.pop("MITSAKE_MACONDO_HELPER_TRACE_JSONL", None)
    os.environ.pop("MITSAKE_MACONDO_HELPER_CPU_LIMIT_SEC", None)


def _verify_assets() -> dict:
    assets = {}
    for rel, expected in PINNED.items():
        path = REPO / rel
        actual = sha(path)
        if actual.lower() != expected.lower():
            raise RuntimeError(f"pinned asset hash mismatch: {rel} {actual}")
        assets[rel] = {"sha256": actual, "bytes": path.stat().st_size}
    resolved = require_cgp_bot_helper(MACONDO_DIR).resolve()
    if resolved != HELPER.resolve():
        raise RuntimeError(f"helper resolver mismatch: {resolved}")
    spec = get_macondo_opponent("macondo-elite")
    if spec.bot_code != "SIMMING_BOT":
        raise RuntimeError(f"wrong Macondo policy: {spec.bot_code}")
    return assets


def _board_from_view(view: dict) -> Board:
    board = Board()
    for row, cells in enumerate(view["board"]):
        for col, token in enumerate(cells):
            if token is not None:
                board.place(row, col, Tile(str(token).upper(), is_blank=str(token).islower()))
    return board


def _board_from_rows(rows: list[str]) -> Board:
    board = Board()
    for row, cells in enumerate(rows):
        for col, token in enumerate(cells):
            if token != ".":
                board.place(row, col, Tile(token.upper(), is_blank=token.islower()))
    return board


def _cgp_row(cells: list) -> str:
    parts: list[str] = []
    i = 0
    while i < len(cells):
        if cells[i] is None:
            j = i
            while j < len(cells) and cells[j] is None:
                j += 1
            parts.append(str(j - i))
            i = j
        else:
            token = str(cells[i])
            parts.append(token.lower() if token.islower() else token)
            i += 1
    return "".join(parts)


def _view_to_cgp(view: dict) -> str:
    player = int(view["player"])
    scores = view["scores"]
    on_turn = int(scores[player])
    opponent = int(scores[1 - player])
    board = "/".join(_cgp_row(row) for row in view["board"])
    rack = "".join(view["rack"])
    # Opponent rack and bag composition remain hidden; public unseen total is not serialized.
    return f"{board} {rack}/ {on_turn}/{opponent} {int(view['consecutive_zeros'])} lex NWL23; ld english;"


def _rank1_from_details(details: str) -> str | None:
    match = re.search(r"(?:^|\s)1\)\s*(.*?)\s*\([-+]?\d+(?:\.\d+)?%\)", details)
    return match.group(1).strip() if match else None


def _same_macondo_action(board: Board, lexicon, left: str | None, right: str | None) -> bool:
    """Compare semantic moves; Macondo varies blank spelling between details and PLAY."""
    if not left or not right:
        return False
    try:
        a = parse_macondo_play_line(board, left, lexicon)
        b = parse_macondo_play_line(board, right, lexicon)
    except Exception:
        return False
    return a.kind == b.kind and a.placement_key() == b.placement_key() and a.exchange == b.exchange


def _legal_macondo_action(board: Board, rack: tuple[Tile, ...], lexicon, bag_count: int, line: str):
    move = parse_macondo_play_line(board, line, lexicon)
    legal_plays = generate_plays(board, rack, lexicon)
    if move.kind == "play":
        return move, move.placement_key() in {play.placement_key() for play in legal_plays}
    if move.kind == "pass":
        return move, not legal_plays
    if move.kind == "exchange":
        available = Counter("?" if tile.is_blank else tile.letter for tile in rack)
        requested = Counter(move.exchange)
        return move, bag_count >= EXCHANGE_MIN_BAG and not (requested - available)
    return move, False


def _action_uses_through_tile(board: Board, line: str) -> bool:
    parts = line.strip().split()
    if len(parts) < 2:
        return False
    direction, row, col = parse_at(parts[0])
    word = macondo_paren_word_to_dots(parts[1])
    for offset in range(len(word)):
        r = row + (offset if direction == "V" else 0)
        c = col + (offset if direction == "H" else 0)
        if board.grid[r][c] is not None:
            return True
    return False


def _synthetic_view(*, rack: list[str], center_tile: str | None = None, bag_count: int = 86, opponent_rack_size: int = 7) -> dict:
    board = [[None for _ in range(15)] for _ in range(15)]
    if center_tile is not None:
        board[7][7] = center_tile
    return {
        "board": board, "rack": rack, "bag_count": bag_count,
        "opponent_rack_size": opponent_rack_size, "scores": [0, 0],
        "player": 0, "consecutive_zeros": 0, "endgame_mode": "wespa_double",
    }


def _semantic_fixture_checks(lexicon) -> dict:
    empty = Board()
    through_board = Board()
    through_board.place(7, 7, Tile("A"))
    through = _same_macondo_action(through_board, lexicon, "H8 (A)T", "H8 .T")
    blank_board = Board()
    blank_board.place(7, 7, Tile("A"))
    blank_same = _same_macondo_action(blank_board, lexicon, "H8 At", "H8 At")
    blank_distinct = not _same_macondo_action(blank_board, lexicon, "H8 At", "H8 AT")
    blank_rack = (Tile("?", is_blank=True),)
    _, blank_legal = _legal_macondo_action(blank_board, blank_rack, lexicon, 86, "H8 At")
    exchange = _same_macondo_action(empty, lexicon, "EXCH QZX", "(EXCH QZX)")
    exchange_rack = tuple(Tile(ch) for ch in "QZX")
    _, exchange_legal = _legal_macondo_action(empty, exchange_rack, lexicon, 86, "EXCH QZX")
    pass_equal = _same_macondo_action(empty, lexicon, "PASS", "(PASS)")
    return {
        "through_notation_equivalence": through,
        "blank_identity_equal_and_face_value_distinct": blank_same and blank_distinct,
        "blank_action_legal": blank_legal,
        "exchange_notation_and_legality": exchange and exchange_legal,
        "pass_notation_equivalence": pass_equal,
    }


def _iterations_from_details(details: str) -> int | None:
    match = re.search(r"\biters\s*=\s*(\d+)", details)
    return int(match.group(1)) if match else None


def _preflight_views() -> dict[str, tuple[dict, dict]]:
    path = EXP / "M-996_candidate_turns.jsonl"
    selected: dict[str, tuple[dict, dict]] = {}
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            event = json.loads(line)
            view = event.get("public_view_before")
            if not view:
                continue
            if event.get("turn_index") == 0 and "ordinary" not in selected:
                selected["ordinary"] = (event, view)
            if view.get("bag_count") == 0 and event.get("move_kind") == "play" and "bag_empty_play" not in selected:
                selected["bag_empty_play"] = (event, view)
            if event.get("move_kind") == "pass" and "pass" not in selected:
                selected["pass"] = (event, view)
            if len(selected) == 3:
                break
    if set(selected) != {"ordinary", "bag_empty_play", "pass"}:
        raise RuntimeError("M996 archive lacks required public seedless preflight views")
    return selected


def _probe_simming_policy() -> dict:
    _set_helper_env()
    assets = _verify_assets()
    lexicon = get_cached_lexicon(default_lexicon_path())
    spec = get_macondo_opponent("macondo-elite")
    cases = []
    probe_views = _preflight_views()
    probe_views["blank_through"] = (
        {"seed": None, "turn_index": None},
        _synthetic_view(rack=["?"], center_tile="A"),
    )
    probe_views["exchange"] = (
        {"seed": None, "turn_index": None},
        _synthetic_view(rack=list("QZXJVWK")),
    )
    for name, (event, view) in probe_views.items():
        cgp = _view_to_cgp(view)
        metrics = []
        err_text = None
        helper_started = time.perf_counter()
        try:
            lines = macondo_bot_play(
                cgp,
                bot_code=spec.bot_code,
                cgp_bot_exe=HELPER,
                macondo_data_dir=MACONDO_DIR,
                timeout=10.0,
                on_bestplay_metrics=metrics.append,
            )
        except Exception as exc:
            lines = []
            err_text = f"{type(exc).__name__}: {exc}"
        helper_outer_ms = (time.perf_counter() - helper_started) * 1000.0
        if len(metrics) != 1:
            raise RuntimeError(f"{name}: expected one BestPlay metric, got {len(metrics)}; {err_text}")
        metric = metrics[0]
        mode = "exact_endgame" if int(view["bag_count"]) + int(view["opponent_rack_size"]) <= 7 else (
            "preendgame" if int(view["bag_count"]) + int(view["opponent_rack_size"]) == 8 else "simming"
        )
        record = {
            "class": name,
            "source_seed": event["seed"],
            "source_turn": event["turn_index"],
            "mode": mode,
            "metric_count": len(metrics),
            "bestplay_elapsed_ns": metric["bestplay_elapsed_ns"],
            "context_error": metric["context_error"],
            "details": metric["details"],
            "helper_error": err_text,
            "candidate_lines": lines,
            "helper_outer_wall_ms": helper_outer_ms,
            "public_only_cgp": cgp.split()[1].endswith("/"),
        }
        if mode == "simming" and metric["context_error"] == "context deadline exceeded":
            rank1 = _rank1_from_details(metric["details"])
            iterations = _iterations_from_details(metric["details"])
            board = _board_from_view(view)
            if len(lines) != 1 or not _same_macondo_action(board, lexicon, rank1, lines[0]) or not iterations or iterations < 1:
                raise RuntimeError(f"{name}: capped SIMMING output is not a verified rank-1 completed-work choice")
            record.update({"rank1": rank1, "completed_iterations": iterations, "decision_policy": "deadline_best_so_far"})
        elif len(lines) == 1 and not metric["context_error"]:
            record["decision_policy"] = "completed_without_deadline"
        elif metric["context_error"] == "context deadline exceeded" and mode in {"exact_endgame", "preendgame"}:
            # A cancelled proof/search result is not accepted, even if a line was emitted.
            record["decision_policy"] = "decision_cap_forfeit_unproven_exact"
        else:
            raise RuntimeError(f"{name}: unclassified Macondo result")

        board = _board_from_view(view)
        rack = tuple(
            Tile("?" if str(token) == "?" else str(token).upper(), is_blank=str(token) == "?" or str(token).islower())
            for token in view["rack"]
        )
        legal = generate_plays(board, rack, lexicon)
        if lines:
            parsed, legal_action = _legal_macondo_action(board, rack, lexicon, int(view["bag_count"]), lines[0])
            if not legal_action:
                raise RuntimeError(f"{name}: Macondo action failed legal-move generation")
        else:
            legal_action = None
        record["legal"] = legal_action
        record["legal_move_count"] = len(legal)
        record["action_kind"] = parsed.kind if lines else None
        record["uses_blank"] = bool(parsed.kind == "play" and any(p.is_blank for p in parsed.placements)) if lines else False
        record["uses_through_tile"] = bool(lines and parsed.kind == "play" and _action_uses_through_tile(board, lines[0]))
        if name == "ordinary" and record["decision_policy"] != "deadline_best_so_far":
            raise RuntimeError("ordinary SIMMING did not exercise the registered best-so-far cap")
        cases.append(record)

    # No seed or new game is used: only frozen archived public views and the current public rack.
    check_fixture = _semantic_fixture_checks(lexicon)
    checks = {
        "pinned_v0139_simming_resolved": spec.bot_code == "SIMMING_BOT",
        "one_metric_each": all(c["metric_count"] == 1 for c in cases),
        "ordinary_rank1_completed_iterations_legal": next(c for c in cases if c["class"] == "ordinary")["decision_policy"] == "deadline_best_so_far" and next(c for c in cases if c["class"] == "ordinary")["legal"] is True,
        "exact_endgame_rule_classified": any(c["mode"] == "exact_endgame" and c["decision_policy"] in {"completed_without_deadline", "decision_cap_forfeit_unproven_exact"} for c in cases),
        "pass_rule_classified": any(c["action_kind"] == "pass" and c["legal"] is True for c in cases) or any(c["decision_policy"] == "decision_cap_forfeit_unproven_exact" and c["class"] == "pass" for c in cases),
        "public_cgp_hides_opponent_rack": all(c["public_only_cgp"] for c in cases),
        "semantic_action_fixtures": all(check_fixture.values()),
        "blank_through_helper_choice_legal": any(c["uses_blank"] and c["uses_through_tile"] and c["legal"] is True for c in cases),
        "exchange_helper_choice_legal": any(c["action_kind"] == "exchange" and c["legal"] is True for c in cases),
        "pass_helper_choice_legal": any(c["action_kind"] == "pass" and c["legal"] is True for c in cases),
        "exact_helper_completed_without_cap": any(c["mode"] == "exact_endgame" and c["decision_policy"] == "completed_without_deadline" and c["legal"] is True for c in cases),
    }
    return {"status": "PASS" if all(checks.values()) else "FAIL", "assets": assets, "checks": checks, "semantic_fixtures": check_fixture, "cases": cases}


def _make_search_agent(arm: str, seed: int) -> SearchAgent:
    treatment = arm == "budget96"
    return SearchAgent(
        seed=seed,
        candidates=12 if treatment else 6,
        trials=8 if treatment else 4,
        rollout_depth=2 if treatment else 1,
        rollout_depth_ms_cap=1200.0,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        reply_eval="max_score",
        rollout_utility="legacy",
        candidate_pool="equity4_score8_budget96" if treatment else "equity",
        reject_score_sacrifice_override=True,
    )


def _source_files() -> list[Path]:
    # Keep the source freeze compact while covering every path that defines play and telemetry.
    rels = [
        "scripts/m1074_simming_clocked_panel.py",
        "tests/test_macondo_move_notation.py",
        "scrabble_engine/agents.py", "scrabble_engine/game.py", "scrabble_engine/board.py",
        "scrabble_engine/moves.py", "scrabble_engine/tiles.py", "scrabble_engine/lexicon.py",
        "scrabble_engine/macondo_match.py", "scrabble_engine/macondo_client.py",
        "scrabble_engine/macondo_cgp.py", "scrabble_engine/macondo_move.py",
        "scrabble_engine/macondo_opponents.py", "scrabble_engine/search_diagnostics.py",
        "scrabble_engine/native_bridge.py", "scrabble_engine/search_stats.py",
        "scrabble_engine/search_sampling.py", "scrabble_engine/m692_public_data.py",
        "lexicons/nwl23.txt",
    ]
    files = [ROOT / rel for rel in rels]
    files += sorted((ROOT / "scrabble_native" / "src").glob("*.rs"))
    return files


def _make_freeze(pilot: dict) -> dict:
    import scrabble_native

    source = {str(path.relative_to(REPO)).replace("\\", "/"): {"sha256": sha(path), "bytes": path.stat().st_size} for path in _source_files()}
    native = Path(scrabble_native.__file__).resolve()
    source[str(native.relative_to(REPO)).replace("\\", "/")] = {"sha256": sha(native), "bytes": native.stat().st_size}
    for rel in PINNED:
        source[rel] = pilot["assets"][rel]
    data_manifest = {}
    for path in sorted(p for p in (MACONDO_DIR / "data").rglob("*") if p.is_file()):
        rel = str(path.relative_to(REPO)).replace("\\", "/")
        data_manifest[rel] = {"sha256": sha(path), "bytes": path.stat().st_size}
        source[rel] = data_manifest[rel]
    helper_source = Path(r"C:\GitHub\scrabble-wt-m964-helper-deadline\mitsake\cmd\macondo-cgp-bot-v0.13.9-context-bound\main.go")
    macondo_source = Path(r"C:\Users\abdul\go\pkg\mod\github.com\domino14\macondo@v0.13.9\montecarlo\montecarlo.go")
    pinned_source = {
        str(helper_source): {"sha256": sha(helper_source), "bytes": helper_source.stat().st_size},
        str(macondo_source): {"sha256": sha(macondo_source), "bytes": macondo_source.stat().st_size},
    }
    return {
        "experiment_id": "M1074",
        "status": "FROZEN_AFTER_SEEDLESS_PREFLIGHT_BEFORE_GAMES",
        "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip(),
        "dirty_worktree": True,
        "seed_block": [SEEDS[0], SEEDS[-1]],
        "seedless_preflight": str(PILOT.relative_to(REPO)).replace("\\", "/"),
        "seedless_preflight_sha256": sha(PILOT),
        "notation_corpus_audit": str(CORPUS_AUDIT.relative_to(REPO)).replace("\\", "/"),
        "notation_corpus_audit_sha256": sha(CORPUS_AUDIT),
        "preregistration_sha256": sha(PREREG),
        "assets": source,
        "pinned_runtime_source": pinned_source,
        "go_version_metadata": subprocess.run(["go", "version", "-m", str(HELPER)], capture_output=True, text=True, check=True).stdout,
        "config": {
            "opponent": "Macondo v0.13.9 SIMMING_BOT/macondo-elite",
            "opponent_decision_timeout_sec": MACONDO_DECISION_CAP_SEC,
            "helper_workers": 1,
        "helper_process_timeout_sec": 10,
        "helper_internal_hard_timeout_sec": 10,
            "candidate": {"depth":2,"roots":12,"trials":8,"pool":"equity4_score8_budget96","rollout_cap_ms":1200,"reply":"max_score","utility":"legacy","exact_endgame_threshold":6},
            "champion": {"depth":1,"roots":6,"trials":4,"pool":"equity","rollout_cap_ms":1200,"reply":"max_score","utility":"legacy","exact_endgame_threshold":6},
            "per_side_cumulative_game_clock_ms": CLOCK_MS,
            "clock_boundary": "same perf_counter interval around each wrapped agent.choose; includes helper process start/IPC/parse for Macondo",
            "clock_forfeit": "charge the full choose wall; if elapsed >= remaining, do not apply selected move and award the game to the other actor",
            "exact_endgame": "helper cap with context error and no proven result is a per-decision forfeit; do not convert it to a pass or static fallback",
            "simming_deadline": "accept best-so-far only with one metric, positive completed iteration count, emitted PLAY equal to details rank 1, and legal move",
        },
    }


class _PanelForfeit(RuntimeError):
    def __init__(self, player: int, reason: str, elapsed_ms: float, move=None):
        super().__init__(reason)
        self.player = player
        self.reason = reason
        self.elapsed_ms = elapsed_ms
        self.move = move


class _ClockedAgent:
    def __init__(self, agent, player: int, clock_state: dict):
        self.agent = agent
        self.player = player
        self.state = clock_state
        self.last_charge = None

    @property
    def last_turn_provenance(self):
        return getattr(self.agent, "last_turn_provenance", None)

    def choose(self, view):
        before = self.state["remaining"][self.player]
        started = time.perf_counter()
        try:
            move = self.agent.choose(view)
        except Exception as exc:
            elapsed = (time.perf_counter() - started) * 1000.0
            prov = self.last_turn_provenance or {}
            self.state["used"][self.player] += elapsed
            self.state["remaining"][self.player] = max(0.0, before - elapsed)
            reason = prov.get("fallback_reason")
            if elapsed >= before:
                reason = "cumulative_game_clock"
                self.last_charge = {"clock_before_ms": before, "clock_after_ms": 0.0, "charged_ms": elapsed, "forfeit_reason": reason, "selected_move_not_applied": None}
                raise _PanelForfeit(self.player, reason, elapsed) from exc
            if reason == "helper_timeout":
                mode = prov.get("bestplay_mode", "unknown")
                reason = f"{mode}_helper_watchdog_forfeit"
                self.last_charge = {"clock_before_ms": before, "clock_after_ms": max(0.0, before - elapsed), "charged_ms": elapsed, "forfeit_reason": reason, "selected_move_not_applied": None}
                raise _PanelForfeit(self.player, reason, elapsed) from exc
            if reason == "bestplay_context_deadline_no_result":
                reason = (
                    "exact_endgame_no_result" if prov.get("bestplay_mode") == "exact_endgame"
                    else "preendgame_no_result" if prov.get("bestplay_mode") == "preendgame"
                    else "decision_cap_no_result"
                )
                self.last_charge = {"clock_before_ms": before, "clock_after_ms": max(0.0, before - elapsed), "charged_ms": elapsed, "forfeit_reason": reason, "selected_move_not_applied": None}
                raise _PanelForfeit(self.player, reason, elapsed) from exc
            self.last_charge = {"clock_before_ms": before, "clock_after_ms": max(0.0, before - elapsed), "charged_ms": elapsed, "error": f"{type(exc).__name__}: {exc}"}
            raise

        elapsed = (time.perf_counter() - started) * 1000.0
        prov = self.last_turn_provenance or {}
        self.state["used"][self.player] += elapsed
        after = max(0.0, before - elapsed)
        self.state["remaining"][self.player] = after
        self.last_charge = {"clock_before_ms": before, "clock_after_ms": after, "charged_ms": elapsed}
        selected_notation = notation(view.board, move)
        if elapsed >= before:
            self.last_charge["forfeit_reason"] = "cumulative_game_clock"
            self.last_charge["selected_move_not_applied"] = selected_notation
            raise _PanelForfeit(self.player, "cumulative_game_clock", elapsed, move)
        if prov.get("bestplay_mode") in {"exact_endgame", "preendgame"} and prov.get("helper_context_error") == "context deadline exceeded":
            self.last_charge["forfeit_reason"] = f"{prov.get('bestplay_mode')}_no_proven_result"
            self.last_charge["selected_move_not_applied"] = selected_notation
            raise _PanelForfeit(self.player, self.last_charge["forfeit_reason"], elapsed, move)
        if prov.get("helper_context_error") == "context deadline exceeded":
            details = prov.get("helper_bestplay_details") or ""
            rank1 = _rank1_from_details(details)
            iterations = _iterations_from_details(details)
            if not iterations or iterations < 1 or not _same_macondo_action(
                view.board, view.lexicon, rank1,
                prov.get("selected_candidate_line"),
            ):
                raise RuntimeError("capped SIMMING choice lacked positive completed work or rank-1 match")
            self.last_charge["decision_policy"] = "deadline_best_so_far"
            self.last_charge["completed_iterations"] = iterations
            self.last_charge["rank1_match"] = True
        return move


def _play_game(arm: str, seed: int, game_index: int, turn_observer) -> dict:
    lexicon = get_cached_lexicon(default_lexicon_path())
    clock = {"remaining": [CLOCK_MS, CLOCK_MS], "used": [0.0, 0.0], "forfeit": None, "events": []}
    original_play_match = macondo_match.play_match

    def clocked_play_match(game, agent_for_turn, *, max_turns, turn_observer=None, rack_capture_player=None, public_view_capture_player=None):
        wrapped_agents: dict[int, _ClockedAgent] = {}
        pending = {"agent": None, "forfeit": None}

        def factory(player: int):
            agent = _ClockedAgent(agent_for_turn(player), player, clock)
            wrapped_agents[player] = agent
            pending["agent"] = agent
            return agent

        def observer(event: dict):
            agent = wrapped_agents.get(event.get("player"))
            charge = agent.last_charge if agent else None
            record = dict(event)
            if charge:
                record.update(charge)
                record["decision_elapsed_ms"] = charge["charged_ms"]
                if "forfeit_reason" in charge:
                    pending["forfeit"] = charge["forfeit_reason"]
                    record["decision_provenance"] = agent.last_turn_provenance if agent else None
                    record["action_applied"] = False
                    record["selected_move_not_applied"] = charge.get("selected_move_not_applied")
                else:
                    record["action_applied"] = event.get("event_type") != "decision_error"
            clock["events"].append(record)
            if turn_observer:
                turn_observer(record)

        try:
            return original_play_match(
                game,
                factory,
                max_turns=max_turns,
                turn_observer=observer if turn_observer is not None else None,
                rack_capture_player=rack_capture_player,
                public_view_capture_player=public_view_capture_player,
            )
        except _PanelForfeit as exc:
            clock["forfeit"] = {"player": exc.player, "reason": exc.reason, "elapsed_ms": exc.elapsed_ms}
            game.over = True
            game.end_reason = exc.reason
            return game

    macondo_match.play_match = clocked_play_match
    try:
        row = play_search_vs_macondo(
            lexicon,
            seed,
            game_index=game_index,
            macondo_exe=MACONDO_EXE,
            macondo_cwd=MACONDO_DIR,
            lua_script=None,
            opponent_id="macondo-elite",
            cgp_bot_exe=HELPER,
            search_candidates=12 if arm == "budget96" else 6,
            search_trials=8 if arm == "budget96" else 4,
            search_rollout_depth=2 if arm == "budget96" else 1,
            search_rollout_depth_ms_cap=1200.0,
            search_exact_endgame_tile_threshold=6,
            search_reply_eval="max_score",
            search_rollout_utility="legacy",
            search_candidate_pool="equity4_score8_budget96" if arm == "budget96" else "equity",
            collect_decision_wall=True,
            collect_macondo_bestplay_wall=True,
            turn_observer=turn_observer,
            turn_observer_capture_search_public_view=True,
        )
    finally:
        macondo_match.play_match = original_play_match

    row.update({
        "experiment_id": "M1074",
        "arm": arm,
        "game_index": game_index,
        "search_seat": 0 if game_index % 2 == 0 else 1,
        "clock_ms_per_side": CLOCK_MS,
        "clock_used_search_ms": clock["used"][0 if game_index % 2 == 0 else 1],
        "clock_used_macondo_ms": clock["used"][1 if game_index % 2 == 0 else 0],
        "clock_remaining_by_player_ms": clock["remaining"],
        "forfeit": clock["forfeit"],
        "turns": clock["events"],
    })
    search_seat = row["search_seat"]
    if clock["forfeit"]:
        row["candidate_points"] = 0.0 if clock["forfeit"]["player"] == search_seat else 1.0
        row["result"] = "L" if row["candidate_points"] == 0.0 else "W"
        row["spread_for_strength"] = None
    else:
        spread = int(row["spread_search"])
        row["candidate_points"] = 1.0 if spread > 0 else 0.5 if spread == 0 else 0.0
        row["result"] = "W" if spread > 0 else "D" if spread == 0 else "L"
        row["spread_for_strength"] = spread
    return row


def _bootstrap_delta(rows: list[dict]) -> dict:
    by_seed: dict[int, dict[str, list[float]]] = {}
    for row in rows:
        by_seed.setdefault(row["seed"], {}).setdefault(row["arm"], []).append(row["candidate_points"])
    clusters = []
    for seed in SEEDS:
        arms = by_seed.get(seed, {})
        if set(arms) != {"budget96", "champion"} or any(len(v) != 2 for v in arms.values()):
            raise RuntimeError(f"incomplete seat-swapped cluster {seed}")
        clusters.append({"seed": seed, "budget96_points": sum(arms["budget96"]) / 2, "champion_points": sum(arms["champion"]) / 2})
    deltas = [r["budget96_points"] - r["champion_points"] for r in clusters]
    rng = random.Random(BOOTSTRAP_SEED)
    draws = sorted(sum(rng.choice(deltas) for _ in deltas) / len(deltas) for _ in range(BOOTSTRAP_REPLICATES))
    return {
        "clusters": clusters,
        "mean_budget96_points": sum(r["budget96_points"] for r in clusters) / len(clusters),
        "mean_champion_points": sum(r["champion_points"] for r in clusters) / len(clusters),
        "mean_paired_delta": sum(deltas) / len(deltas),
        "paired_delta_bootstrap_95_ci": [draws[int(0.025 * len(draws))], draws[min(len(draws)-1, int(0.975 * len(draws))) ]],
        "bootstrap_replicates": BOOTSTRAP_REPLICATES,
        "bootstrap_seed": BOOTSTRAP_SEED,
    }


def _audit_completed_panel(rows: list[dict], turn_rows: list[dict]) -> dict:
    forbidden = {"opponent_rack", "bag_tiles", "hidden_rack", "future_state", "bag_order", "opponent_rack_tiles"}

    def walk(value) -> bool:
        if isinstance(value, dict):
            return not forbidden.intersection(value) and all(walk(child) for child in value.values())
        if isinstance(value, list):
            return all(walk(child) for child in value)
        return True

    checks = {
        "exact_48_game_seed_arm_seat_coverage": len(rows) == 48 and {(r["seed"], r["arm"], r["game_index"]) for r in rows} == {(s, a, i) for s in SEEDS for a in ("budget96", "champion") for i in (0, 1)},
        "all_games_terminal_or_adjudicated": all(r.get("forfeit") is not None or (r.get("end_reason") and r["end_reason"] != "turn_limit") for r in rows),
        "all_replay_views_public_only": all(walk(e.get("public_view_before", {})) for e in turn_rows),
        "all_search_decisions_have_public_view": all(e.get("public_view_before") for e in turn_rows if e.get("agent_id") == "search"),
        "all_completed_actions_transitioned": all(e.get("action_applied") is True for e in turn_rows if e.get("event_type") == "completed_decision"),
        "all_error_actions_unapplied": all(e.get("action_applied") is False for e in turn_rows if e.get("event_type") == "decision_error"),
    }
    by_key = {(r["arm"], r["seed"], r["game_index"]): r for r in rows}
    for key, row in by_key.items():
        events = [e for e in turn_rows if (e["arm"], e["seed"], e["game_index"]) == key]
        digest = hashlib.sha256("\n".join(json.dumps(e, sort_keys=True) for e in events).encode()).hexdigest()
        checks[f"turn_trace_digest_{key}"] = len(events) == row["turn_event_count"] and digest == row["turn_event_digest"]
        if row.get("forfeit") is None:
            checks[f"clock_within_allowance_{key}"] = (
                row["clock_used_search_ms"] < CLOCK_MS and row["clock_used_macondo_ms"] < CLOCK_MS
            )
        search_seat = row["search_seat"]
        search_wall = sum(float(e.get("charged_ms", 0.0)) for e in events if int(e["player"]) == search_seat)
        macondo_wall = sum(float(e.get("charged_ms", 0.0)) for e in events if int(e["player"]) != search_seat)
        checks[f"clock_totals_{key}"] = (
            abs(search_wall - row["clock_used_search_ms"]) < 0.1
            and abs(macondo_wall - row["clock_used_macondo_ms"]) < 0.1
        )
        metrics_count = len(row.get("macondo_bestplay_wall_ms_by_decision", []))
        emitted_metric_count = sum(
            bool((e.get("decision_provenance") or {}).get("helper_bestplay_metric_emitted"))
            for e in events if e.get("agent_id") == "macondo-elite"
        )
        checks[f"macondo_metric_call_coverage_{key}"] = metrics_count == emitted_metric_count
        for event in events:
            provenance = event.get("decision_provenance") or {}
            if provenance.get("decision_cap_status") == "deadline_best_so_far":
                details = provenance.get("helper_bestplay_details") or ""
                checks[f"rank1_deadline_choice_{key}_{event['turn_index']}"] = (
                    provenance.get("bestplay_mode") == "simming"
                    and (_iterations_from_details(details) or 0) > 0
                    and _same_macondo_action(
                        _board_from_rows(event["board_before"]),
                        get_cached_lexicon(default_lexicon_path()),
                        _rank1_from_details(details),
                        provenance.get("selected_candidate_line"),
                    )
                    and event.get("action_applied") is True
                )
    if not all(checks.values()):
        failed = [name for name, ok in checks.items() if not ok]
        raise RuntimeError(f"M1074 integrity audit failed: {failed[:10]}")
    return checks


def run_seedless_pilot() -> dict:
    if PILOT.exists() and (PROGRESS.exists() or TURNS.exists() or SUMMARY.exists()):
        raise RuntimeError("cannot replace preflight after panel outputs exist")
    if not PREREG.is_file():
        raise RuntimeError("prospective preregistration is required before seedless runner preflight")
    if not CORPUS_AUDIT.is_file():
        raise RuntimeError("captured Macondo notation audit is required before seedless runner preflight")
    corpus_audit = json.loads(CORPUS_AUDIT.read_text(encoding="utf-8"))
    if (
        corpus_audit.get("status") != "PASS"
        or corpus_audit.get("captured_rank_play_pairs") != corpus_audit.get("semantic_matches")
        or corpus_audit.get("captured_rank_play_pairs") != corpus_audit.get("canonical_notation_roundtrips")
        or corpus_audit.get("pair_failures")
        or corpus_audit.get("transition_failures")
    ):
        raise RuntimeError("captured Macondo notation corpus audit failed")
    _set_helper_env()
    assets = _verify_assets()
    policy = _probe_simming_policy()
    if policy["status"] != "PASS":
        raise RuntimeError("SIMMING policy probe failed")
    if not rust_engine_enabled():
        raise RuntimeError("native Rust engine is unavailable")
    lexicon = get_cached_lexicon(default_lexicon_path())
    game = Game.new(lexicon, seed=0, endgame_mode="wespa_double")
    view = game.public_view(0)
    for arm in ("budget96", "champion"):
        agent = _make_search_agent(arm, 1 if arm == "budget96" else 2)
        move = agent.choose(view)
        probe = Game.new(lexicon, seed=0, endgame_mode="wespa_double")
        probe.apply(move)
        if arm == "budget96" and sum(v > 0 for v in agent.last_stats.depth2_candidate_visits) < 2:
            raise RuntimeError("budget96 did not activate at least two roots on seedless opening")
        if arm == "champion":
            champion_move = move

    class SyntheticAgent:
        last_turn_provenance = None

        def choose(self, _view):
            time.sleep(0.002)
            return champion_move

    side_clock = {"remaining": [1000.0, 1000.0], "used": [0.0, 0.0]}
    charged = _ClockedAgent(SyntheticAgent(), 0, side_clock).choose(view)
    normal_clock_ok = (
        charged.placement_key() == champion_move.placement_key()
        and side_clock["used"][0] > 0
        and side_clock["remaining"][0] < 1000.0
        and side_clock["remaining"][1] == 1000.0
    )
    expired_clock = {"remaining": [0.0, 1000.0], "used": [0.0, 0.0]}
    expired_agent = _ClockedAgent(SyntheticAgent(), 0, expired_clock)
    try:
        expired_agent.choose(view)
        expiry_is_forfeit = False
    except _PanelForfeit as exc:
        expiry_is_forfeit = exc.reason == "cumulative_game_clock"

    class SyntheticExactTimeout:
        last_turn_provenance = {
            "bestplay_mode": "exact_endgame",
            "fallback_reason": "bestplay_context_deadline_no_result",
        }

        def choose(self, _view):
            raise RuntimeError("expected synthetic exact-endgame cap")

    exact_clock = {"remaining": [1000.0, 1000.0], "used": [0.0, 0.0]}
    try:
        _ClockedAgent(SyntheticExactTimeout(), 0, exact_clock).choose(view)
        exact_policy_ok = False
    except _PanelForfeit as exc:
        exact_policy_ok = exc.reason == "exact_endgame_no_result"

    # Clock boundary and adjudication are deterministic and seedless.
    checks = {
        "pinned_simming_policy": policy["status"] == "PASS",
        "native_candidate_and_champion_legal": True,
        "budget96_multi_root_active": True,
        "same_choose_wall_clock_charges_actor_only": normal_clock_ok,
        "cumulative_clock_expiry_forfeits_before_application": expiry_is_forfeit,
        "exact_endgame_no_result_is_distinct_forfeit": exact_policy_ok,
        "no_game_seed_used": True,
        "public_cgp_hides_opponent_rack": policy["checks"]["public_cgp_hides_opponent_rack"],
        "captured_corpus_audit_pass": corpus_audit["status"] == "PASS",
    }
    pilot = {
        "experiment_id": "M1074",
        "status": "PASS" if all(checks.values()) else "FAIL",
        "purpose": "seedless actual runner/policy/clock preflight; no match games or registered seeds",
        "checks": checks,
        "clock_ms_per_side": CLOCK_MS,
        "decision_cap_sec": MACONDO_DECISION_CAP_SEC,
        "simming_policy": policy,
        "assets": assets,
        "notation_corpus_audit": str(CORPUS_AUDIT.relative_to(REPO)).replace("\\", "/"),
        "notation_corpus_audit_sha256": sha(CORPUS_AUDIT),
        "no_game_seed_used": True,
    }
    PILOT.write_text(json.dumps(pilot, indent=2) + "\n", encoding="utf-8")
    freeze = _make_freeze(pilot)
    FREEZE.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"experiment_id":"M1074","status":pilot["status"],"checks":checks}, sort_keys=True), flush=True)
    return pilot


def _seed_status(status: str) -> None:
    text = SEED_LEDGER.read_text(encoding="utf-8")
    old = f"| {SEEDS[0]} | {len(SEEDS)} | {SEEDS[-1]} | RESERVED_NOT_INVOKED | M1074"
    new = f"| {SEEDS[0]} | {len(SEEDS)} | {SEEDS[-1]} | {status} | M1074"
    if text.count(old) == 1:
        SEED_LEDGER.write_text(text.replace(old, new, 1), encoding="utf-8")
    elif text.count(new) != 1:
        raise RuntimeError(f"seed registry row not in expected state for {status}")


def run_panel() -> None:
    if not PILOT.is_file() or json.loads(PILOT.read_text(encoding="utf-8"))["status"] != "PASS":
        raise RuntimeError("seedless runner preflight did not pass")
    if not FREEZE.is_file() or not PREREG.is_file():
        raise RuntimeError("frozen source and preregistration must exist")
    if PROGRESS.exists() or TURNS.exists() or SUMMARY.exists() or CLOSEOUT.exists():
        raise RuntimeError("M1074 output exists; one invocation only")
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    if sha(PREREG) != freeze["preregistration_sha256"]:
        raise RuntimeError("M1074 preregistration changed after freeze")
    if sha(PILOT) != freeze["seedless_preflight_sha256"]:
        raise RuntimeError("M1074 seedless runner preflight changed after freeze")
    if sha(CORPUS_AUDIT) != freeze["notation_corpus_audit_sha256"]:
        raise RuntimeError("M1074 captured notation audit changed after freeze")
    for rel, item in freeze["assets"].items():
        path = REPO / rel
        if not path.is_file() or path.stat().st_size != item["bytes"] or sha(path) != item["sha256"]:
            raise RuntimeError(f"frozen M1074 input changed: {rel}")
    for path_text, item in freeze["pinned_runtime_source"].items():
        path = Path(path_text)
        if not path.is_file() or path.stat().st_size != item["bytes"] or sha(path) != item["sha256"]:
            raise RuntimeError(f"pinned runtime source changed: {path_text}")
    # Retire the block immediately before the first arm/game; a failure never restores it.
    _seed_status("INVOKED_RETIRED")
    os.environ.update({"SCRABBLE_ENGINE":"rust","MITSAKE_SEARCH_PARALLEL_WORKERS":"1"})
    _set_helper_env()
    rows = []
    random_order = list(SEEDS)
    random.Random(10740002).shuffle(random_order)
    with PROGRESS.open("x", encoding="utf-8") as game_stream, TURNS.open("x", encoding="utf-8") as turn_stream:
        for seed in random_order:
            arms = ["budget96", "champion"]
            if seed % 2:
                arms.reverse()
            for arm in arms:
                for game_index in (0, 1):
                    # Each game writes events directly to the durable turn stream.
                    persisted_turns = []
                    def persist_turn(event):
                        record = {"experiment_id":"M1074","arm":arm,"seed":seed,"game_index":game_index,**event}
                        turn_stream.write(json.dumps(record, sort_keys=True) + "\n")
                        turn_stream.flush()
                        os.fsync(turn_stream.fileno())
                        persisted_turns.append(record)
                    row = _play_game(arm, seed, game_index, persist_turn)
                    # Avoid retaining the full turn replay twice in memory/progress rows.
                    row.pop("turns")
                    row["turn_event_count"] = len(persisted_turns)
                    row["turn_event_digest"] = hashlib.sha256("\n".join(json.dumps(e, sort_keys=True) for e in persisted_turns).encode()).hexdigest()
                    row["git_head"] = freeze["git_head"]
                    game_stream.write(json.dumps(row, sort_keys=True) + "\n")
                    game_stream.flush()
                    os.fsync(game_stream.fileno())
                    rows.append(row)
                    print(json.dumps({"seed":seed,"arm":arm,"game_index":game_index,"result":row["result"],"end_reason":row["end_reason"],"clock_used_search_ms":round(row["clock_used_search_ms"],1),"clock_used_macondo_ms":round(row["clock_used_macondo_ms"],1)}, sort_keys=True), flush=True)
    if len(rows) != len(SEEDS) * 4 or {(r["seed"],r["arm"],r["game_index"]) for r in rows} != {(s,a,i) for s in SEEDS for a in ("budget96","champion") for i in (0,1)}:
        raise RuntimeError("M1074 exact game coverage failed")
    analysis = _bootstrap_delta(rows)
    turn_rows = [json.loads(line) for line in TURNS.read_text(encoding="utf-8").splitlines() if line.strip()]
    audit_checks = _audit_completed_panel(rows, turn_rows)
    summary = {
        "experiment_id":"M1074","status":"COMPLETE","seed_block":[SEEDS[0],SEEDS[-1]],
        "games":len(rows),"clusters":len(SEEDS),"primary":"W/D points vs Macondo; paired budget96-minus-champion cluster bootstrap",
        "by_arm":{
            arm:{
                "wins":sum(r["result"]=="W" for r in rows if r["arm"]==arm),
                "draws":sum(r["result"]=="D" for r in rows if r["arm"]==arm),
                "losses":sum(r["result"]=="L" for r in rows if r["arm"]==arm),
                "mean_points":sum(r["candidate_points"] for r in rows if r["arm"]==arm)/(len(SEEDS)*2),
                "forfeits":sum(r["forfeit"] is not None for r in rows if r["arm"]==arm),
                "cumulative_clock_forfeits":sum(r.get("forfeit", {}).get("reason") == "cumulative_game_clock" for r in rows if r["arm"]==arm),
                "decision_cap_forfeits":sum(r.get("forfeit") is not None and r["forfeit"].get("reason") != "cumulative_game_clock" for r in rows if r["arm"]==arm),
                "spread_games":[r["spread_for_strength"] for r in rows if r["arm"]==arm and r["spread_for_strength"] is not None],
                "search_clock_ms":sum(r["clock_used_search_ms"] for r in rows if r["arm"]==arm),
                "macondo_clock_ms":sum(r["clock_used_macondo_ms"] for r in rows if r["arm"]==arm),
                "whole_game_wall_seconds":sum(r["wall_seconds"] for r in rows if r["arm"]==arm),
                "depth2_trials_full":sum(r.get("depth2_trials_full", 0) for r in rows if r["arm"]==arm),
                "depth2_trials_fallback_depth1":sum(r.get("depth2_trials_fallback_depth1", 0) for r in rows if r["arm"]==arm),
                "depth2_cap_hits":sum(r.get("depth2_cap_hits", 0) for r in rows if r["arm"]==arm),
        "bestplay_deadline_counts":0,
            } for arm in ("budget96","champion")
        },
        "paired_analysis":analysis,
        "integrity_audit":audit_checks,
        "macondo_outer_vs_bestplay_clock":"charged game clock is outer choose wall; internal Go BestPlay is diagnostic only",
        "startup_overhead_from_M996_median_ms_per_helper_call":75.53,
        "no_promotion":True,
    }
    for arm in ("budget96", "champion"):
        macondo_turns = [e for e in turn_rows if e["arm"] == arm and e.get("agent_id") == "macondo-elite"]
        summary["by_arm"][arm]["bestplay_deadline_counts"] = sum(
            e.get("decision_provenance", {}).get("helper_context_error") == "context deadline exceeded"
            for e in macondo_turns
        )
        summary["by_arm"][arm]["exact_endgame_no_result_forfeits"] = sum(
            e.get("forfeit_reason") in {"exact_endgame_no_result", "exact_endgame_no_proven_result", "exact_endgame_helper_watchdog_forfeit"}
            for e in macondo_turns
        )
        summary["by_arm"][arm]["preendgame_no_result_forfeits"] = sum(
            e.get("forfeit_reason") in {"preendgame_no_result", "preendgame_no_proven_result", "preendgame_helper_watchdog_forfeit"}
            for e in macondo_turns
        )
        summary["by_arm"][arm]["multi_root_candidate_visit_totals"] = [
            count for game in rows if game["arm"] == arm
            for count in game.get("depth2_candidate_visits", [])
        ]
        summary["by_arm"][arm]["unique_candidate_roots_visited"] = sum(
            count > 0 for game in rows if game["arm"] == arm
            for count in game.get("depth2_candidate_visits", [])
        )
    internal_bestplay_ms = sum(sum(r.get("macondo_bestplay_wall_ms_by_decision", [])) for r in rows)
    outer_macondo_ms = sum(r["clock_used_macondo_ms"] for r in rows)
    helper_calls = sum(len(r.get("macondo_bestplay_wall_ms_by_decision", [])) for r in rows)
    summary["macondo_clock_diagnostics"] = {
        "choose_outer_wall_ms": outer_macondo_ms,
        "go_bestplay_internal_wall_ms": internal_bestplay_ms,
        "outer_minus_internal_ms": outer_macondo_ms - internal_bestplay_ms,
        "helper_calls_with_metric": helper_calls,
        "outer_minus_internal_mean_ms_per_metric_call": (outer_macondo_ms - internal_bestplay_ms) / helper_calls if helper_calls else None,
        "note": "Only outer choose wall is charged; Go BestPlay duration is reported as diagnostic."
    }
    SUMMARY.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    CLOSEOUT.write_text(
        "# M1074 closeout\n\n" + json.dumps(summary, indent=2) + "\n\n" +
        "This is an exploratory local Macondo result, not a champion promotion. W/D points are primary; spread is supporting. "
        "The best-so-far context deadline is reported as the frozen per-decision cap; exact-endgame no-result is a separate decision-cap forfeit.\n",
        encoding="utf-8",
    )
    _seed_status("CONSUMED")
    print(json.dumps({"experiment_id":"M1074","status":"COMPLETE","paired_delta":analysis["mean_paired_delta"],"ci95":analysis["paired_delta_bootstrap_95_ci"]}, sort_keys=True), flush=True)


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--pilot":
        run_seedless_pilot()
    elif len(sys.argv) == 1:
        run_panel()
    else:
        raise SystemExit("usage: m1074_simming_clocked_panel.py [--pilot]")


