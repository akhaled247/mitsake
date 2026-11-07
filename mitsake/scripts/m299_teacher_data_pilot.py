"""Collect public-state candidate slates with a frozen high-compute teacher.

This is a data collection utility, not a strength benchmark. Rows contain only
the acting player's PublicView and a chosen-action imitation label.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import _rank_search_candidates
from scrabble_engine.benchmark_seeds import panel_game_seeds, validate_panel_seeds
from scrabble_engine.cgp_parity_audit import default_macondo_paths, simming_opponent_setup
from scrabble_engine.evaluate import equity, exposure_penalty, leave_value, remaining_letters
from scrabble_engine.game import Game, play_match
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_match import _MacondoAgent, _search_agent
from scrabble_engine.macondo_opponents import require_cgp_bot_helper
from scrabble_engine.moves import Move, generate_plays, notation

COLLECTION_ID = "M-299"
SCHEMA_VERSION = 1
TEACHER_CONFIG = {
    "engine": "rust",
    "search_rollout_depth": 2,
    "search_rollout_depth_ms_cap": 5750.0,
    "search_total_decision_deadline_ms": 6000.0,
    "search_cooperative_movegen_deadline": True,
    "search_decision_deadline_reserve_ms": 250.0,
    "search_candidates": 12,
    "search_trials": 8,
    "search_candidate_pool": "equity_score_union",
    "search_reply_eval": "max_score",
    "search_rollout_utility": "legacy",
    "search_opponent_rack_model": "uniform",
    "search_depth2_objective": "spread",
    "search_exact_endgame": True,
    "search_exact_endgame_tile_threshold": 6,
}
FORBIDDEN_KEYS = {
    "opponent_rack",
    "opponent_rack_tiles",
    "hidden_rack",
    "private_rack",
    "racks",
    "rack0",
    "rack1",
    "actual_racks",
    "actual_bag",
    "future_bag",
    "future_tiles",
    "future_draw",
    "bag_order",
    "tile_order",
    "oracle_rack",
}


class CollectionWallCapReached(RuntimeError):
    pass


def _git_revision() -> str:
    return subprocess.check_output(
        ["git", "rev-parse", "--short", "HEAD"], cwd=REPO, text=True
    ).strip()


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _board_rows(view) -> list[str]:
    return [
        "".join(
            "." if tile is None else tile.letter.lower() if tile.is_blank else tile.letter
            for tile in row
        )
        for row in view.board.grid
    ]


def _move_id(move: Move) -> str:
    if move.kind != "play":
        return f"{move.kind}:{','.join(move.exchange)}"
    placements = [
        [row, col, letter, bool(is_blank)]
        for row, col, letter, is_blank in move.placement_key()
    ]
    return "play:" + json.dumps(placements, separators=(",", ":"))


def _candidate_record(view, move: Move) -> dict[str, Any]:
    leave = remaining_letters(view.rack, move.placements) if move.kind == "play" else []
    leave_score = leave_value(leave, lexicon_name=view.lexicon.name)
    exposure = exposure_penalty(view.board, move.placements) if move.kind == "play" else 0.0
    return {
        "candidate_id": _move_id(move),
        "notation": notation(view.board, move),
        "score": int(move.score),
        "static_equity": round(float(equity(view.board, view.rack, move, lexicon_name=view.lexicon.name)), 6),
        "leave_value": round(float(leave_score), 6),
        "exposure_penalty": round(float(exposure), 6),
        "tiles_used": len(move.placements),
        "bingo": len(move.placements) == 7,
        "main_word_length": len(move.main_word),
        "direction": move.direction,
        "row": int(move.row),
        "column": int(move.col),
        "leave": sorted(leave),
        "placements": [
            {
                "row": int(placement.row),
                "column": int(placement.col),
                "letter": placement.letter,
                "blank": bool(placement.is_blank),
            }
            for placement in move.placements
        ],
    }


def build_decision_record(
    view,
    move: Move,
    *,
    seed: int,
    game_index: int,
    turn_index: int,
    decision_elapsed_ms: float,
    search_stats: Any,
) -> dict[str, Any]:
    plays = generate_plays(view.board, view.rack, view.lexicon)
    ranked = _rank_search_candidates(
        plays,
        view,
        candidates=TEACHER_CONFIG["search_candidates"],
        candidate_pool=TEACHER_CONFIG["search_candidate_pool"],
    )
    candidates = [_candidate_record(view, candidate) for candidate in ranked]
    candidate_ids = [candidate["candidate_id"] for candidate in candidates]
    teacher_action_id = _move_id(move)
    row = {
        "schema_version": SCHEMA_VERSION,
        "collection_id": COLLECTION_ID,
        "seed": seed,
        "game_index": game_index,
        "turn_index": turn_index,
        "search_seat": view.player,
        "teacher_config": TEACHER_CONFIG.copy(),
        "public_state": {
            "board": _board_rows(view),
            "own_rack": sorted(tile.token() for tile in view.rack),
            "unseen_counts": dict(sorted(view.unseen.items())),
            "opponent_rack_size": int(view.opponent_rack_size),
            "bag_count": int(view.bag_count),
            "scores": list(view.scores),
            "player": int(view.player),
            "endgame_mode": view.endgame_mode,
            "consecutive_zeros": int(view.consecutive_zeros),
            "lexicon": view.lexicon.name,
        },
        "candidates": candidates,
        "teacher_action_id": teacher_action_id,
        "teacher_action_in_pool": teacher_action_id in candidate_ids,
        "decision_elapsed_ms": round(float(decision_elapsed_ms), 3),
        "search_diagnostics": {
            "depth2_cap_hit": bool(getattr(search_stats, "depth2_cap_hit", False)),
            "depth2_trials_full": int(getattr(search_stats, "depth2_trials_full", 0)),
            "depth2_trials_fallback_depth1": int(
                getattr(search_stats, "depth2_trials_fallback_depth1", 0)
            ),
            "decision_deadline_overrun_ms": round(
                float(getattr(search_stats, "decision_deadline_overrun_ms", 0.0)), 3
            ),
        },
    }
    validate_decision_record(row)
    return row


def validate_decision_record(row: dict[str, Any]) -> None:
    """Fail closed on private-state keys and ambiguous candidate identities."""

    def visit(value: Any, path: str = "") -> None:
        if isinstance(value, dict):
            for key, child in value.items():
                normalized = str(key).strip().lower()
                if normalized in FORBIDDEN_KEYS:
                    raise ValueError(f"forbidden hidden-information field: {path}{key}")
                visit(child, f"{path}{key}.")
        elif isinstance(value, list):
            for index, child in enumerate(value):
                visit(child, f"{path}[{index}].")

    visit(row)
    if row.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("unsupported M-299 data schema")
    ids = [candidate.get("candidate_id") for candidate in row.get("candidates", [])]
    if len(ids) != len(set(ids)):
        raise ValueError("candidate identities must be unique within a decision")
    in_pool = row.get("teacher_action_id") in ids
    if bool(row.get("teacher_action_in_pool")) != in_pool:
        raise ValueError("teacher action pool flag does not match candidate identities")
    own_rack = row.get("public_state", {}).get("own_rack")
    if not isinstance(own_rack, list) or len(own_rack) > 7:
        raise ValueError("public state must contain only the acting player's rack")


def _search_agent(seed: int):
    from scrabble_engine.macondo_match import _search_agent as make_search_agent

    return make_search_agent(
        seed,
        candidates=12,
        trials=8,
        rollout_depth=2,
        rollout_depth_ms_cap=5750.0,
        total_decision_deadline_ms=6000.0,
        cooperative_movegen_deadline=True,
        decision_deadline_reserve_ms=250.0,
        exact_endgame_tile_threshold=6,
        opponent_rack_model="uniform",
        reply_eval="max_score",
        rollout_utility="legacy",
        candidate_pool="equity_score_union",
        depth2_inner_eval="score",
        depth2_objective="spread",
        depth2_transition="legacy",
    )


def collect(
    *,
    base_seed: int,
    games: int,
    data_out: Path,
    manifest_out: Path,
    macondo_dir: Path,
    max_wall_seconds: float = 7200.0,
    overwrite: bool = False,
) -> dict[str, Any]:
    if games < 1 or max_wall_seconds <= 0:
        raise ValueError("games and wall cap must be positive")
    if base_seed != 20265916 or games != 5:
        raise ValueError("M-299 pilot is preregistered only for five games at seeds 20265916-20265920")
    if os.environ.get("SCRABBLE_ENGINE", "rust").strip().lower() != "rust":
        raise ValueError("M-299 pilot requires SCRABBLE_ENGINE=rust")
    if data_out.exists() and not overwrite:
        raise FileExistsError(f"data output already exists: {data_out}")
    if manifest_out.exists() and not overwrite:
        raise FileExistsError(f"manifest output already exists: {manifest_out}")
    seed_error = validate_panel_seeds(base_seed, games)
    if seed_error:
        raise ValueError(seed_error)
    seeds = panel_game_seeds(base_seed, games)
    lexicon = get_cached_lexicon(default_lexicon_path())
    macondo_exe, macondo_cwd, lua_script = default_macondo_paths(REPO)
    default_macondo_dir = (REPO / ".tools" / "macondo-v0.13.8").resolve()
    if macondo_dir.resolve() != default_macondo_dir:
        macondo_exe = macondo_dir / "macondo.exe"
        macondo_cwd = macondo_dir
    if not macondo_exe.exists():
        raise FileNotFoundError(f"Macondo executable not found: {macondo_exe}")
    spec, _, cgp_bot = simming_opponent_setup(macondo_cwd)
    cgp_bot = cgp_bot or require_cgp_bot_helper(macondo_cwd)
    data_out.parent.mkdir(parents=True, exist_ok=True)
    manifest_out.parent.mkdir(parents=True, exist_ok=True)
    if overwrite:
        data_out.unlink(missing_ok=True)
        manifest_out.unlink(missing_ok=True)

    started = time.perf_counter()
    records = 0
    games_completed: list[dict[str, Any]] = []
    aborted: str | None = None
    with data_out.open("w", encoding="utf-8", newline="\n") as output:
        for game_index, seed in enumerate(seeds):
            game = Game.new(lexicon, seed=seed)
            search_seat = game_index % 2
            teacher = _search_agent(seed)
            turn_index = 0

            class CapturingTeacher:
                def choose(self, view):
                    nonlocal records, turn_index
                    if time.perf_counter() - started >= max_wall_seconds:
                        raise CollectionWallCapReached("M-299 wall cap reached")
                    decision_started = time.perf_counter()
                    move = teacher.choose(view)
                    elapsed = (time.perf_counter() - decision_started) * 1000.0
                    row = build_decision_record(
                        view,
                        move,
                        seed=seed,
                        game_index=game_index,
                        turn_index=turn_index,
                        decision_elapsed_ms=elapsed,
                        search_stats=teacher.last_stats,
                    )
                    output.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
                    output.flush()
                    records += 1
                    turn_index += 1
                    return move

            capture = CapturingTeacher()

            def agent_for_turn(player: int):
                if time.perf_counter() - started >= max_wall_seconds:
                    raise CollectionWallCapReached("M-299 wall cap reached")
                if player == search_seat:
                    return capture
                return _MacondoAgent(
                    game,
                    spec=spec,
                    macondo_exe=macondo_exe,
                    macondo_cwd=macondo_cwd,
                    lua_script=lua_script,
                    cgp_bot_exe=cgp_bot,
                )

            try:
                play_match(game, agent_for_turn, max_turns=120)
            except CollectionWallCapReached:
                aborted = "wall_cap"
            games_completed.append(
                {
                    "seed": seed,
                    "game_index": game_index,
                    "turns": turn_index,
                    "complete": bool(game.over and game.end_reason != "turn_limit"),
                    "end_reason": game.end_reason,
                    "score_search": int(game.scores[search_seat]),
                    "score_macondo": int(game.scores[1 - search_seat]),
                }
            )
            if aborted:
                break

    elapsed_seconds = time.perf_counter() - started
    payload = {
        "collection_id": COLLECTION_ID,
        "schema_version": SCHEMA_VERSION,
        "status": "complete" if len(games_completed) == games else "incomplete",
        "abort_reason": aborted,
        "git_revision": _git_revision(),
        "worktree_dirty": bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=REPO, text=True).strip()),
        "collector_sha256": _sha256(Path(__file__)),
        "teacher_config": TEACHER_CONFIG,
        "opponent_id": spec.opponent_id,
        "opponent_version": "macondo-v0.13.8",
        "lexicon": lexicon.name,
        "base_seed": base_seed,
        "seeds": seeds,
        "games_requested": games,
        "games_started": len(games_completed),
        "games_completed": sum(game["complete"] for game in games_completed),
        "decision_rows": records,
        "elapsed_seconds": round(elapsed_seconds, 3),
        "data_out": str(data_out.resolve()),
        "data_sha256": _sha256(data_out),
        "games": games_completed,
        "validation": "collection pilot only; not model evaluation or strength evidence",
    }
    manifest_out.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-seed", type=int, required=True)
    parser.add_argument("--games", type=int, default=5)
    parser.add_argument("--data-out", type=Path, required=True)
    parser.add_argument("--manifest-out", type=Path, required=True)
    parser.add_argument("--macondo-dir", type=Path, default=REPO / ".tools" / "macondo-v0.13.8")
    parser.add_argument("--max-wall-seconds", type=float, default=7200.0)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args(argv)
    os.environ["SCRABBLE_ENGINE"] = "rust"
    payload = collect(
        base_seed=args.base_seed,
        games=args.games,
        data_out=args.data_out,
        manifest_out=args.manifest_out,
        macondo_dir=args.macondo_dir,
        max_wall_seconds=args.max_wall_seconds,
        overwrite=args.overwrite,
    )
    print(json.dumps({key: payload[key] for key in (
        "status", "games_requested", "games_started", "games_completed", "decision_rows", "elapsed_seconds"
    )}, sort_keys=True))
    return 0 if payload["status"] == "complete" else 2


if __name__ == "__main__":
    raise SystemExit(main())
