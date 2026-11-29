"""M847 local cohort capture and exact-key transfer comparison worker."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
os.environ.setdefault("SCRABBLE_ENGINE", "rust")


def _load_engine():
    sys.path.insert(0, str(ROOT / "mitsake"))
    from scrabble_engine.agents import GreedyAgent
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.moves import generate_plays, pass_move
    from scrabble_engine.native_bridge import (
        _ensure_trie,
        _normalize_rng_state,
        pack_board_cells,
        scored_tuple_to_move,
    )

    return (
        GreedyAgent,
        Game,
        default_lexicon_path,
        get_cached_lexicon,
        generate_plays,
        pass_move,
        _ensure_trie,
        _normalize_rng_state,
        pack_board_cells,
        scored_tuple_to_move,
    )


(
    GreedyAgent,
    Game,
    default_lexicon_path,
    get_cached_lexicon,
    generate_plays,
    pass_move,
    _ensure_trie,
    _normalize_rng_state,
    pack_board_cells,
    scored_tuple_to_move,
) = _load_engine()

SEEDS = tuple(range(8471001, 8471033))
TARGET_POSITIONS = 8
CAPTURE_SECONDS = 570.0


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def write_json(path: Path, payload: object) -> None:
    if path.exists():
        raise FileExistsError(f"refusing to overwrite M847 artifact: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def emit_progress(stream, **fields) -> None:
    stream.write(json.dumps(fields, sort_keys=True) + "\n")
    stream.flush()
    print(json.dumps(fields, sort_keys=True), flush=True)


def rack_total(game: Game) -> int:
    return len(game.racks[0]) + len(game.racks[1])


def capture(output_dir: Path) -> int:
    output_dir.mkdir(parents=True, exist_ok=True)
    progress_path = output_dir / "capture_progress.jsonl"
    positions_path = output_dir / "positions.json"
    result_path = output_dir / "capture_result.json"
    if any(path.exists() for path in (progress_path, positions_path, result_path)):
        raise FileExistsError("M847 capture output already exists; never overwrite a cohort")

    lexicon_path = default_lexicon_path().resolve(strict=True)
    lexicon = get_cached_lexicon(str(lexicon_path))
    greedy = GreedyAgent()
    positions: list[dict] = []
    attempts: list[dict] = []
    started = time.perf_counter()

    with progress_path.open("x", encoding="utf-8", newline="\n") as progress:
        emit_progress(
            progress,
            phase="capture_start",
            local_seed_first=SEEDS[0],
            local_seed_last=SEEDS[-1],
            lexicon_path=str(lexicon_path),
            lexicon_sha256=sha256(lexicon_path),
        )
        for seed in SEEDS:
            elapsed = time.perf_counter() - started
            if elapsed >= CAPTURE_SECONDS:
                break
            game = Game.new(lexicon, seed=seed)
            attempt = {"seed": seed, "status": "RUNNING", "turns": 0}
            emit_progress(progress, phase="game_start", seed=seed, elapsed_seconds=elapsed)
            for turn_index in range(160):
                if time.perf_counter() - started >= CAPTURE_SECONDS:
                    attempt.update(status="CAPTURE_TIME_CAP", turns=turn_index)
                    break
                if game.over:
                    attempt.update(status="GAME_ENDED", turns=turn_index)
                    break
                total = rack_total(game)
                if not game.bag and total <= 6:
                    game.assert_tile_invariant()
                    state = game.to_dict()
                    view = game.public_view(game.turn)
                    if sum(view.unseen.values()) != view.opponent_rack_size:
                        raise RuntimeError(f"public tile accounting failed for seed {seed}")
                    legal_root_plays = len(generate_plays(view.board, view.rack, lexicon))
                    positions.append(
                        {
                            "index": len(positions),
                            "seed": seed,
                            "turn_index": turn_index,
                            "rack_total": total,
                            "legal_root_plays": legal_root_plays,
                            "state": state,
                            "state_sha256": hashlib.sha256(
                                json.dumps(state, sort_keys=True, separators=(",", ":")).encode("utf-8")
                            ).hexdigest(),
                        }
                    )
                    attempt.update(
                        status="CAPTURED",
                        turns=turn_index,
                        position_index=len(positions) - 1,
                        rack_total=total,
                        legal_root_plays=legal_root_plays,
                    )
                    emit_progress(progress, phase="position_captured", **attempt)
                    break

                move = greedy.choose(game.public_view(game.turn))
                game.apply(move)
                game.assert_tile_invariant()
            else:
                attempt.update(status="TURN_LIMIT", turns=160)
            if attempt["status"] == "RUNNING":
                attempt.update(status="GAME_ENDED", turns=160)
            attempts.append(attempt)
            if attempt["status"] != "CAPTURED":
                emit_progress(progress, phase="game_finished", **attempt)
            if attempt["status"] == "CAPTURE_TIME_CAP":
                break
            if len(positions) >= TARGET_POSITIONS:
                break

        cohort = {
            "experiment_id": "M-847",
            "status": "CAPTURE_TARGET_MET" if len(positions) == TARGET_POSITIONS else "COHORT_INFEASIBLE",
            "seed_range": [SEEDS[0], SEEDS[-1]],
            "target_positions": TARGET_POSITIONS,
            "positions": positions,
            "attempts": attempts,
            "elapsed_seconds": time.perf_counter() - started,
            "lexicon_path": str(lexicon_path),
            "lexicon_sha256": sha256(lexicon_path),
            "macondo_invocations": 0,
            "official_seeds": False,
            "cloud_processing": False,
        }
        write_json(positions_path, cohort)
        summary = {
            "experiment_id": "M-847",
            "status": cohort["status"],
            "positions": len(positions),
            "distinct_seed_count": len({position["seed"] for position in positions}),
            "elapsed_seconds": cohort["elapsed_seconds"],
            "positions_path": str(positions_path),
            "positions_sha256": sha256(positions_path),
        }
        write_json(result_path, summary)
        emit_progress(progress, phase="capture_complete", **summary)
    return 0 if len(positions) == TARGET_POSITIONS else 2


def action_key(raw, is_pass: bool) -> tuple:
    if is_pass or raw is None:
        return ("pass",)
    score, main_word, row, col, direction, placements, words = raw
    return (
        "play",
        int(score),
        str(main_word),
        int(row),
        int(col),
        str(direction),
        tuple(sorted((int(r), int(c), int(letter), bool(blank)) for r, c, letter, blank in placements)),
        tuple(words),
    )


def solver_args(game: Game) -> tuple:
    state = game.to_dict()
    return (
        game.endgame_mode,
        game.turn,
        (game.scores[0], game.scores[1]),
        game.consecutive_zeros,
        game.over,
        [tile.token() for tile in game.racks[0]],
        [tile.token() for tile in game.racks[1]],
        [tile.token() for tile in game.bag],
        pack_board_cells(game.board),
        _normalize_rng_state(state["rng_state"]),
        game.end_reason,
        game.turn,
        6,
        0,
        0,
    )


def run_arm(game: Game, scrabble_native, treatment: bool) -> dict:
    args = solver_args(game)
    cpu0 = time.process_time()
    wall0 = time.perf_counter()
    if treatment:
        score_diff, nodes, play_raw, is_pass = scrabble_native.solve_exact_endgame_main_diagonal_key(*args)
    else:
        score_diff, nodes, play_raw, is_pass = scrabble_native.solve_exact_endgame(*args)
    cpu_seconds = time.process_time() - cpu0
    wall_seconds = time.perf_counter() - wall0

    selected = pass_move() if is_pass or play_raw is None else scored_tuple_to_move(play_raw)
    witness = Game.from_dict(copy.deepcopy(game.to_dict()), game.lexicon)
    witness.apply(selected)
    witness.assert_tile_invariant()
    return {
        "score_diff": int(score_diff),
        "nodes": int(nodes),
        "action": action_key(play_raw, bool(is_pass)),
        "cpu_seconds": cpu_seconds,
        "wall_seconds": wall_seconds,
        "legal_transition_and_tile_invariant": True,
    }


def transpose_symmetric(game: Game) -> bool:
    for row in range(15):
        for col in range(15):
            left = game.board.grid[row][col]
            right = game.board.grid[col][row]
            if (None if left is None else left.token()) != (None if right is None else right.token()):
                return False
    return True


def compare(cohort_path: Path, cohort_freeze_path: Path, output_dir: Path) -> int:
    import scrabble_native

    output_dir.mkdir(parents=True, exist_ok=True)
    progress_path = output_dir / "compare_progress.jsonl"
    results_path = output_dir / "paired_results.json"
    summary_path = output_dir / "compare_result.json"
    if any(path.exists() for path in (progress_path, results_path, summary_path)):
        raise FileExistsError("M847 comparison output already exists; never overwrite results")
    cohort_bytes = cohort_path.read_bytes()
    cohort_digest = hashlib.sha256(cohort_bytes).hexdigest()
    cohort_freeze = json.loads(cohort_freeze_path.read_text(encoding="utf-8"))
    if cohort_digest != cohort_freeze["positions_sha256"]:
        raise RuntimeError("M847 cohort hash differs from frozen cohort")
    cohort = json.loads(cohort_bytes)
    if cohort.get("status") != "CAPTURE_TARGET_MET" or len(cohort.get("positions", [])) != TARGET_POSITIONS:
        raise RuntimeError("M847 requires the complete frozen 8-position cohort")

    lexicon_path = default_lexicon_path().resolve(strict=True)
    lexicon = get_cached_lexicon(str(lexicon_path))
    if sha256(lexicon_path) != cohort["lexicon_sha256"]:
        raise RuntimeError("local lexicon changed after cohort capture")
    _ensure_trie(lexicon)
    rows: list[dict] = []

    with progress_path.open("x", encoding="utf-8", newline="\n") as progress:
        emit_progress(progress, phase="compare_start", cohort_sha256=cohort_digest, lexicon_sha256=cohort["lexicon_sha256"])
        for index, position in enumerate(cohort["positions"]):
            game = Game.from_dict(copy.deepcopy(position["state"]), lexicon)
            if game.over or game.bag or rack_total(game) > 6:
                raise RuntimeError(f"frozen position {index} violates the exact-root domain")
            game.assert_tile_invariant()
            if game.to_dict() != position["state"]:
                raise RuntimeError(f"frozen position {index} failed deterministic state round-trip")
            order = ["control", "treatment"] if index % 2 == 0 else ["treatment", "control"]
            row = {
                "index": index,
                "seed": position["seed"],
                "turn_index": position["turn_index"],
                "rack_total": position["rack_total"],
                "board_symmetric_under_transpose": transpose_symmetric(game),
                "arm_order": order,
                "arms": {},
                "position_sha256": position["state_sha256"],
            }
            emit_progress(progress, phase="pair_start", index=index, seed=position["seed"], arm_order=order)
            for arm in order:
                emit_progress(progress, phase="arm_start", index=index, arm=arm)
                row["arms"][arm] = run_arm(game, scrabble_native, arm == "treatment")
                emit_progress(
                    progress,
                    phase="arm_done",
                    index=index,
                    arm=arm,
                    nodes=row["arms"][arm]["nodes"],
                    cpu_seconds=row["arms"][arm]["cpu_seconds"],
                )
            control = row["arms"]["control"]
            treatment = row["arms"]["treatment"]
            row["exact_value_equal"] = control["score_diff"] == treatment["score_diff"]
            row["action_equal"] = control["action"] == treatment["action"]
            row["node_ratio_treatment_over_control"] = treatment["nodes"] / max(1, control["nodes"])
            row["cpu_ratio_treatment_over_control"] = treatment["cpu_seconds"] / max(1e-12, control["cpu_seconds"])
            row["wall_ratio_treatment_over_control"] = treatment["wall_seconds"] / max(1e-12, control["wall_seconds"])
            rows.append(row)
            emit_progress(progress, phase="pair_done", **row)
            if not row["exact_value_equal"] or not row["action_equal"]:
                break

        if len(rows) != TARGET_POSITIONS:
            status = "CORRECTNESS_STOP" if rows else "NO_VALID_PAIRS"
        elif not all(row["exact_value_equal"] and row["action_equal"] for row in rows):
            status = "CORRECTNESS_STOP"
        else:
            node_wins = sum(row["node_ratio_treatment_over_control"] <= 0.90 for row in rows)
            cpu_ratio = math.exp(
                sum(math.log(max(1e-12, row["cpu_ratio_treatment_over_control"])) for row in rows)
                / len(rows)
            )
            cpu_regressions = sum(row["cpu_ratio_treatment_over_control"] > 1.10 for row in rows)
            passed = node_wins >= 4 and cpu_ratio <= 0.90 and cpu_regressions <= 1
            status = "TRANSFER_GATE_PASS" if passed else "TRANSFER_GATE_FAIL"
        write_json(results_path, {"experiment_id": "M-847", "rows": rows})
        summary = {
            "experiment_id": "M-847",
            "status": status,
            "complete_pairs": len(rows),
            "exact_value_and_action_parity": bool(rows) and all(row["exact_value_equal"] and row["action_equal"] for row in rows),
            "node_reductions_ge_10pct": sum(row["node_ratio_treatment_over_control"] <= 0.90 for row in rows),
            "geometric_cpu_ratio": (
                math.exp(sum(math.log(max(1e-12, row["cpu_ratio_treatment_over_control"])) for row in rows) / len(rows))
                if rows
                else None
            ),
            "cpu_regressions_over_10pct": sum(row["cpu_ratio_treatment_over_control"] > 1.10 for row in rows),
            "results_sha256": sha256(results_path),
            "cohort_sha256": cohort_digest,
        }
        write_json(summary_path, summary)
        emit_progress(progress, phase="compare_complete", **summary)
    return 0 if status == "TRANSFER_GATE_PASS" else 2


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=("capture", "compare"), required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--cohort", type=Path)
    parser.add_argument("--cohort-freeze", type=Path)
    args = parser.parse_args()
    if args.phase == "capture":
        exit_code = capture(args.output_dir)
    else:
        if args.cohort is None or args.cohort_freeze is None:
            parser.error("compare requires --cohort and --cohort-freeze")
        exit_code = compare(args.cohort, args.cohort_freeze, args.output_dir)
    raise SystemExit(exit_code)


if __name__ == "__main__":
    main()
