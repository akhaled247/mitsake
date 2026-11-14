"""Collect the preregistered M-434 fresh-group endgame corpus.

Each registered batch captures five fresh games under a one-hour cap. The --all
mode runs the nineteen fixed train/validation batches under a four-hour total cap.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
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

from scrabble_engine.benchmark_seeds import panel_game_seeds, validate_panel_seeds
from scrabble_engine.cgp_parity_audit import default_macondo_paths, simming_opponent_setup
from scrabble_engine.game import Game, play_match
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_match import _MacondoAgent, _search_agent
from scrabble_engine.macondo_opponents import require_cgp_bot_helper
from scrabble_engine.native_bridge import native_rank_search_candidates
from scripts.m299_teacher_data_pilot import (
    TEACHER_CONFIG,
    _move_id,
    build_decision_record,
    validate_decision_record,
)
from scrabble_engine.agents import _rank_search_candidates
from scrabble_engine.moves import generate_plays

COLLECTION_ID = "M-434"
BATCH_CAP_SECONDS = 3600.0
TOTAL_CAP_SECONDS = 4 * 60 * 60.0
BATCHES = (
    ("training-01", "training", 20267285, 5),
    ("validation-01", "validation", 20267290, 5),
    ("validation-02", "validation", 20267295, 5),
    ("validation-03", "validation", 20267300, 5),
    ("validation-04", "validation", 20267305, 5),
    ("validation-05", "validation", 20267310, 5),
    ("validation-06", "validation", 20267315, 5),
    ("validation-07", "validation", 20267320, 5),
    ("validation-08", "validation", 20267325, 5),
    ("validation-09", "validation", 20267330, 5),
    ("validation-10", "validation", 20267335, 5),
    ("validation-11", "validation", 20267340, 5),
    ("validation-12", "validation", 20267345, 5),
    ("validation-13", "validation", 20267350, 5),
    ("validation-14", "validation", 20267355, 5),
    ("validation-15", "validation", 20267360, 5),
    ("validation-16", "validation", 20267365, 5),
    ("validation-17", "validation", 20267370, 5),
    ("validation-18", "validation", 20267375, 5),
)
_BATCH_BY_ID = {batch[0]: batch for batch in BATCHES}


class CollectionDeadline(RuntimeError):
    pass


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _git_revision() -> str:
    return subprocess.check_output(
        ["git", "rev-parse", "--short", "HEAD"], cwd=REPO, text=True
    ).strip()


def validate_batch(batch_id: str) -> tuple[str, int, int]:
    try:
        _batch_id, split, base_seed, games = _BATCH_BY_ID[batch_id]
    except KeyError as exc:
        raise ValueError(f"unregistered M-434 batch: {batch_id}") from exc
    seed_error = validate_panel_seeds(base_seed, games)
    if seed_error:
        raise ValueError(seed_error)
    return split, base_seed, games


def _rank_ids(view) -> tuple[list[str], list[str]]:
    plays = generate_plays(view.board, view.rack, view.lexicon)
    python_ranked = _rank_search_candidates(
        plays, view, candidates=12, candidate_pool="equity_score_union"
    )
    rust_ranked = native_rank_search_candidates(
        view, candidates=12, candidate_pool="equity_score_union"
    )
    return ([_move_id(move) for move in python_ranked],
            [_move_id(move) for move in rust_ranked])


def verify_ranker_parity(python_ids: list[str], rust_ids: list[str]) -> None:
    if python_ids != rust_ids:
        raise ValueError("Rust/Python candidate rank parity failure")


def _collect_batch(
    batch_id: str,
    *,
    output_root: Path,
    macondo_dir: Path,
    total_deadline: float,
    overwrite: bool,
) -> dict[str, Any]:
    split, base_seed, games = validate_batch(batch_id)
    seeds = panel_game_seeds(base_seed, games)
    data_path = output_root / f"M-434_{batch_id}.jsonl"
    manifest_path = output_root.parent / f"M-434_{batch_id}_manifest.json"
    if not overwrite and (data_path.exists() or manifest_path.exists()):
        raise FileExistsError(f"M-434 batch output exists: {batch_id}")
    data_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    if overwrite:
        data_path.unlink(missing_ok=True)
        manifest_path.unlink(missing_ok=True)

    lexicon = get_cached_lexicon(default_lexicon_path())
    default_dir = (REPO / ".tools" / "macondo-v0.13.8").resolve()
    chosen_dir = macondo_dir.resolve()
    macondo_exe, macondo_cwd, lua_script = default_macondo_paths(REPO)
    if chosen_dir != default_dir:
        macondo_exe = chosen_dir / "macondo.exe"
        macondo_cwd = chosen_dir
    if not macondo_exe.exists():
        raise FileNotFoundError(f"Macondo executable not found: {macondo_exe}")
    spec, _, cgp_bot = simming_opponent_setup(macondo_cwd)
    cgp_bot = cgp_bot or require_cgp_bot_helper(macondo_cwd)

    batch_started = time.perf_counter()
    batch_deadline = min(batch_started + BATCH_CAP_SECONDS, total_deadline)
    rows_written = 0
    game_results: list[dict[str, Any]] = []
    abort_reason: str | None = None
    error_detail: str | None = None
    with data_path.open("w", encoding="utf-8", newline="\n") as output:
        for game_index, seed in enumerate(seeds):
            game = Game.new(lexicon, seed=seed)
            search_seat = game_index % 2
            teacher = _search_agent(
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
            turn_index = 0

            class CapturingTeacher:
                def choose(self, view):
                    nonlocal rows_written, turn_index
                    if time.perf_counter() >= batch_deadline:
                        raise CollectionDeadline("M-434 batch/total wall cap reached")
                    decision_started = time.perf_counter()
                    move = teacher.choose(view)
                    elapsed_ms = (time.perf_counter() - decision_started) * 1000.0
                    python_ids, rust_ids = _rank_ids(view)
                    try:
                        verify_ranker_parity(python_ids, rust_ids)
                    except ValueError as exc:
                        raise ValueError(
                            f"Rust/Python candidate parity failure at {seed}:{turn_index}"
                        ) from exc
                    row = build_decision_record(
                        view,
                        move,
                        seed=seed,
                        game_index=game_index,
                        turn_index=turn_index,
                        decision_elapsed_ms=elapsed_ms,
                        search_stats=teacher.last_stats,
                    )
                    if [candidate["candidate_id"] for candidate in row["candidates"]] != python_ids:
                        raise ValueError(
                            f"serialized candidate slate mismatch at {seed}:{turn_index}"
                        )
                    row["collection_id"] = COLLECTION_ID
                    row["data_split"] = split
                    row["batch_id"] = batch_id
                    for candidate in row["candidates"]:
                        candidate["teacher_chosen"] = (
                            candidate["candidate_id"] == row["teacher_action_id"]
                        )
                    validate_decision_record(row)
                    output.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
                    output.flush()
                    rows_written += 1
                    turn_index += 1
                    return move

            capture = CapturingTeacher()

            def agent_for_turn(player: int):
                now = time.perf_counter()
                if now >= batch_deadline:
                    raise CollectionDeadline("M-434 batch/total wall cap reached")
                if player == search_seat:
                    return capture
                remaining_seconds = max(1, math.floor(batch_deadline - now))
                os.environ["MACONDO_CGP_BOT_TIMEOUT_SIM"] = str(
                    min(1200, remaining_seconds)
                )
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
                if game.end_reason == "turn_limit":
                    abort_reason = "turn_limit"
            except CollectionDeadline:
                abort_reason = "wall_cap"
            except subprocess.TimeoutExpired as exc:
                abort_reason = "macondo_timeout"
                error_detail = str(exc)
            except Exception as exc:
                abort_reason = "collection_error"
                error_detail = f"{type(exc).__name__}: {exc}"

            game_results.append({
                "seed": seed,
                "game_index": game_index,
                "decisions": turn_index,
                "complete": bool(game.over and game.end_reason != "turn_limit"),
                "end_reason": game.end_reason,
                "score_search": int(game.scores[search_seat]),
                "score_macondo": int(game.scores[1 - search_seat]),
            })
            if abort_reason:
                break

    elapsed = time.perf_counter() - batch_started
    manifest = {
        "collection_id": COLLECTION_ID,
        "batch_id": batch_id,
        "split": split,
        "seed_start": base_seed,
        "seeds": seeds,
        "games_requested": games,
        "games_started": len(game_results),
        "games_completed": sum(bool(row["complete"]) for row in game_results),
        "decision_rows": rows_written,
        "status": "complete" if len(game_results) == games and not abort_reason else "incomplete",
        "abort_reason": abort_reason,
        "error_detail": error_detail,
        "batch_cap_seconds": BATCH_CAP_SECONDS,
        "elapsed_seconds": round(elapsed, 3),
        "teacher_config": TEACHER_CONFIG,
        "opponent_id": spec.opponent_id,
        "opponent_version": "macondo-v0.13.8",
        "lexicon": lexicon.name,
        "git_revision": _git_revision(),
        "worktree_dirty": bool(subprocess.check_output(
            ["git", "status", "--porcelain"], cwd=REPO, text=True
        ).strip()),
        "collector_sha256": _sha256(Path(__file__)),
        "data_path": str(data_path.resolve()),
        "data_sha256": _sha256(data_path),
        "games": game_results,
        "usage": "collection only; no model fitting, strength panel, or rung inference",
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")
    return manifest


def run_all(*, output_root: Path, macondo_dir: Path, overwrite: bool) -> dict[str, Any]:
    started = time.perf_counter()
    deadline = started + TOTAL_CAP_SECONDS
    results: list[dict[str, Any]] = []
    abort_reason: str | None = None
    for batch_id, _split, _base, _games in BATCHES:
        if time.perf_counter() >= deadline:
            abort_reason = "total_wall_cap"
            break
        result = _collect_batch(
            batch_id,
            output_root=output_root,
            macondo_dir=macondo_dir,
            total_deadline=deadline,
            overwrite=overwrite,
        )
        results.append(result)
        if result["status"] != "complete":
            abort_reason = result["abort_reason"] or "incomplete_batch"
            break
    payload = {
        "collection_id": COLLECTION_ID,
        "status": "complete" if len(results) == len(BATCHES) and not abort_reason else "incomplete",
        "abort_reason": abort_reason,
        "total_cap_seconds": TOTAL_CAP_SECONDS,
        "elapsed_seconds": round(time.perf_counter() - started, 3),
        "batches": [
            {"batch_id": r["batch_id"], "split": r["split"], "status": r["status"],
             "games_completed": r["games_completed"], "decision_rows": r["decision_rows"],
             "elapsed_seconds": r["elapsed_seconds"], "data_sha256": r["data_sha256"]}
            for r in results
        ],
        "seed_split": {"training": [20267285, 20267289], "validation": [20267290, 20267379]},
        "git_revision": _git_revision(),
        "collector_sha256": _sha256(Path(__file__)),
        "usage": "collection only; no model fitting, strength panel, or rung inference",
    }
    summary_path = output_root.parent / "M-434_collection_manifest.json"
    summary_path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true", help="run all registered batches serially")
    parser.add_argument("--batch-id", choices=tuple(_BATCH_BY_ID), help="run one registered batch")
    parser.add_argument("--output-root", type=Path, default=REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "traces")
    parser.add_argument("--macondo-dir", type=Path, default=REPO / ".tools" / "macondo-v0.13.8")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args(argv)
    if not args.all and not args.batch_id:
        parser.error("choose --all or a single --batch-id")
    os.environ["SCRABBLE_ENGINE"] = "rust"
    if args.all:
        result = run_all(output_root=args.output_root, macondo_dir=args.macondo_dir, overwrite=args.overwrite)
        print(json.dumps({"status": result["status"], "elapsed_seconds": result["elapsed_seconds"], "batches": len(result["batches"])}, sort_keys=True))
        return 0 if result["status"] == "complete" else 2
    result = _collect_batch(
        args.batch_id,
        output_root=args.output_root,
        macondo_dir=args.macondo_dir,
        total_deadline=time.perf_counter() + TOTAL_CAP_SECONDS,
        overwrite=args.overwrite,
    )
    print(json.dumps({key: result[key] for key in (
        "batch_id", "split", "status", "games_completed", "decision_rows", "elapsed_seconds", "abort_reason"
    )}, sort_keys=True))
    return 0 if result["status"] == "complete" else 2


if __name__ == "__main__":
    raise SystemExit(main())
