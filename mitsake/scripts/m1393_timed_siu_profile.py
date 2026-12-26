from __future__ import annotations

import argparse
import copy
import json
import time
from pathlib import Path

from scrabble_engine.agents import GreedyAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_cgp import game_to_cgp
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.macondo_siu import MacondoSiuClient, SiuAutoOptions
from scrabble_engine.moves import generate_plays, notation


SEEDS = (13960001, 13960002, 13960003, 13960004, 13960005)
MAX_TURNS = 160


def collect_seed_positions(lexicon, seed):
    game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
    agents = [GreedyAgent(), GreedyAgent()]
    found: dict[str, tuple[str, Game, int] | None] = {
        "middle": None,
        "preend": None,
        "endgame": None,
    }
    ply = 0
    while not game.over and ply < MAX_TURNS and (
        found["middle"] is None or found["endgame"] is None
    ):
        bag = len(game.bag)
        if 8 < bag <= 60 and found["middle"] is None:
            found["middle"] = (
                game_to_cgp(game, on_turn=game.turn, lexicon="NWL23"),
                copy.deepcopy(game),
                bag,
            )
        elif bag == 2 and found["preend"] is None:
            single_tile_moves = [
                move
                for move in generate_plays(game.board, game.racks[game.turn], lexicon)
                if len(move.placements) == 1
            ]
            if single_tile_moves:
                branch = copy.deepcopy(game)
                selected = min(single_tile_moves, key=lambda move: notation(game.board, move))
                branch.apply(selected)
                if len(branch.bag) == 1 and not branch.over:
                    found["preend"] = (
                        game_to_cgp(branch, on_turn=branch.turn, lexicon="NWL23"),
                        branch,
                        1,
                    )
        elif bag == 0 and found["endgame"] is None:
            found["endgame"] = (
                game_to_cgp(game, on_turn=game.turn, lexicon="NWL23"),
                copy.deepcopy(game),
                0,
            )
        move = agents[game.turn].choose(game.public_view())
        game.apply(move)
        ply += 1
    missing = [phase for phase, row in found.items() if row is None]
    if missing:
        raise RuntimeError(f"fresh trajectory {seed} did not yield all phases: {missing}")
    return [(phase, *found[phase], seed) for phase in ("middle", "preend", "endgame")]


def search_arm(client, cgp, options, arm, seed):
    started = time.perf_counter()
    result = client.search(
        cgp,
        mode="auto",
        movetime_ms=2000,
        seed=seed,
        hard_deadline_at=time.perf_counter() + 1.980,
        stop_reserve_ms=0,
        stop_grace_ms=100,
        auto_options=options if arm == "explicit_no_inference" else None,
    )
    return result, (time.perf_counter() - started) * 1000


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--macondo", type=Path, required=True)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    positions = []
    fixture_attempts = []
    for seed in SEEDS:
        try:
            rows = collect_seed_positions(lexicon, seed)
        except RuntimeError as exc:
            fixture_attempts.append({"seed": seed, "complete": False, "reason": str(exc)})
            continue
        fixture_attempts.append({"seed": seed, "complete": True})
        positions.extend(rows)
        if len(fixture_attempts) == SEEDS.index(seed) + 1 and len(positions) >= 6:
            break
    if len(positions) < 6:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps({"experiment": "M1396", "fixture_attempts": fixture_attempts, "positions": []}, indent=2) + "\n",
            encoding="utf-8",
        )
        raise SystemExit("M1396 fixture activation failed before SIU calls")
    positions = positions[:6]
    output = {
        "experiment": "M1396",
        "trajectory_seeds": [row["seed"] for row in fixture_attempts if row["complete"]][:2],
        "fixture_attempts": fixture_attempts,
        "identity": "pinned Macondo v1.0.8 SIU go auto; timed no-inference SIMMING-policy profile",
        "options": SiuAutoOptions().command_suffix(),
        "positions": [],
    }
    with MacondoSiuClient(args.macondo, data_path=args.data, threads=1, onnx_threads=1) as client:
        output["engine"] = client.engine_name
        output["protocol"] = client.protocol
        for phase, cgp, game, bag_count, seed in positions:
            position_id = f"seed-{seed}-{phase}"
            for arm in ("default", "explicit_no_inference"):
                result, host_ms = search_arm(client, cgp, SiuAutoOptions(), arm, seed)
                error = None
                try:
                    move = parse_macondo_play_line(game.board, result.bestmove, lexicon)
                    copy.deepcopy(game).apply(move)
                    legal = True
                except Exception as exc:  # Persist any parse/rule mismatch as a failed row.
                    legal = False
                    error = f"{type(exc).__name__}: {exc}"
                lines = list(result.lines)
                phase_lines = [
                    line
                    for line in lines
                    if line.startswith("info")
                ]
                row = {
                    "position_id": position_id,
                    "trajectory_seed": seed,
                    "phase": phase,
                    "bag_count": bag_count,
                    "arm": arm,
                    "issued_command": (
                        "go auto movetime 2000"
                        + (" " + SiuAutoOptions().command_suffix() if arm == "explicit_no_inference" else "")
                    ),
                    "bestmove": result.bestmove,
                    "legal": legal,
                    "error": error,
                    "native_stop_requested": result.stop_requested,
                    "wrapper_elapsed_ms": round(result.elapsed_ms, 3),
                    "host_elapsed_ms": round(host_ms, 3),
                    "phase_status_lines": phase_lines,
                    "provenance_lines": [line for line in lines if "provenance" in line],
                    "native_info_lines": phase_lines,
                    "native_timing_lines": [
                        line for line in lines if " time " in line or line.startswith("info progress")
                    ],
                }
                output["positions"].append(row)
                args.output.parent.mkdir(parents=True, exist_ok=True)
                args.output.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
                print(
                    json.dumps(
                        {
                            key: row[key]
                            for key in (
                                "position_id",
                                "arm",
                                "legal",
                                "native_stop_requested",
                                "wrapper_elapsed_ms",
                                "host_elapsed_ms",
                            )
                        }
                    ),
                    flush=True,
                )
    args.output.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    def phase_observed(row):
        info = row["native_info_lines"]
        if row["phase"] == "middle":
            return any(line.startswith("info sim status") for line in info)
        if row["phase"] == "preend":
            return any(line.startswith("info peg status") for line in info)
        return any(
            line.startswith("info endgame") or (line.startswith("info progress") and "depth" in line)
            for line in info
        )

    if (
        len(output["positions"]) != 12
        or not all(row["legal"] for row in output["positions"])
        or not all(row["host_elapsed_ms"] <= 2080 for row in output["positions"])
        or not all(phase_observed(row) for row in output["positions"])
    ):
        raise SystemExit("M1396 feasibility screen failed; inspect durable partial results")


if __name__ == "__main__":
    main()
