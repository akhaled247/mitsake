"""Profile repeated KLV2 installation in one fixed NWL23 decision position."""

from __future__ import annotations

import argparse
import json
import os
import platform
import statistics
import time
from collections import Counter
from pathlib import Path

from scrabble_engine import klv2_reader, native_bridge
from scrabble_engine.agents import SearchAgent
from scrabble_engine.board import Board
from scrabble_engine.game import ENDGAME_DOUBLE, PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.tiles import DISTRIBUTION, Tile


def _view_from_public_trace_row(row: dict, lexicon) -> PublicView:
    board = Board()
    remaining = Counter(DISTRIBUTION)
    for r, line in enumerate(row["board_before"]):
        for c, token in enumerate(line):
            if token == ".":
                continue
            is_blank = token.islower()
            letter = token.upper()
            remaining["?" if is_blank else letter] -= 1
            if remaining["?" if is_blank else letter] < 0:
                raise ValueError("trace board exceeds the standard tile distribution")
            board.place(r, c, Tile(letter, is_blank))

    player = int(row["player"])
    rack_size = int(row["rack_sizes_before"][player])
    preferred = "AEINRST?BCDFGHJKLMOPQUVWXYZ"
    rack: list[Tile] = []
    # Deal one copy of each preferred tile per pass. Draining a letter's full
    # supply before moving on produced pathological all-A racks while still
    # satisfying the aggregate inventory check.
    while len(rack) < rack_size:
        added = False
        for token in preferred:
            key = "?" if token == "?" else token
            if remaining[key] <= 0:
                continue
            rack.append(Tile("?", True) if key == "?" else Tile(key))
            remaining[key] -= 1
            added = True
            if len(rack) == rack_size:
                break
        if not added:
            break
    if len(rack) != rack_size:
        raise ValueError("could not construct the synthetic public-profile rack")

    opponent_size = int(row["rack_sizes_before"][1 - player])
    bag_count = int(row["bag_count_before"])
    unseen = Counter({tile: count for tile, count in remaining.items() if count > 0})
    if sum(unseen.values()) != bag_count + opponent_size:
        raise ValueError("trace public tile inventory does not reconcile")
    return PublicView(
        board=board,
        rack=tuple(rack),
        unseen=unseen,
        opponent_rack_size=opponent_size,
        bag_count=bag_count,
        scores=tuple(row["scores_before"]),
        player=player,
        lexicon=lexicon,
        endgame_mode=ENDGAME_DOUBLE,
        consecutive_zeros=0,
    )


def _phase_views(trace_path: Path, lexicon) -> dict[str, PublicView]:
    rows = [json.loads(line) for line in trace_path.read_text(encoding="utf-8").splitlines() if line]
    # Read only public predecision fields. Move results, elapsed times, racks,
    # seeds, and all postdecision fields are not used by this profiler.
    mid = min(
        (row for row in rows if 20 <= int(row["bag_count_before"]) <= 50),
        key=lambda row: abs(int(row["bag_count_before"]) - 35),
    )
    late = min(
        (row for row in rows if 1 <= int(row["bag_count_before"]) <= 7),
        key=lambda row: abs(int(row["bag_count_before"]) - 5),
    )
    empty = next(row for row in rows if int(row["bag_count_before"]) == 0)
    opening_rack = tuple(Tile(ch) for ch in "AEINRST")
    opening_unseen = Counter(DISTRIBUTION)
    for tile in opening_rack:
        opening_unseen[tile.letter] -= 1
    opening_unseen = Counter(
        {tile: count for tile, count in opening_unseen.items() if count > 0}
    )
    opening = PublicView(
        board=Board(),
        rack=opening_rack,
        unseen=opening_unseen,
        opponent_rack_size=7,
        bag_count=86,
        scores=(0, 0),
        player=0,
        lexicon=lexicon,
        endgame_mode=ENDGAME_DOUBLE,
        consecutive_zeros=0,
    )
    return {
        "opening": opening,
        "midbag": _view_from_public_trace_row(mid, lexicon),
        "lowbag": _view_from_public_trace_row(late, lexicon),
        "bagless": _view_from_public_trace_row(empty, lexicon),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--public-turns-jsonl",
        type=Path,
        default=(
            Path(__file__).resolve().parents[2]
            / "ai-vault-scrabble"
            / "AI_Vault"
            / "experiments"
            / "M-794_data"
            / "20297468"
            / "control"
            / "turns.jsonl"
        ),
    )
    parser.add_argument(
        "--all-public-turns",
        action="store_true",
        help="profile every public predecision state in the supplied trace",
    )
    parser.add_argument("--json-out", type=Path)
    args = parser.parse_args()
    os.environ["SCRABBLE_ENGINE"] = "rust"
    if not klv2_reader.configured_klv2_path().is_file():
        raise SystemExit("configured local NWL23 KLV2 table is required")

    import scrabble_native

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    if args.all_public_turns:
        public_rows = [
            json.loads(line)
            for line in args.public_turns_jsonl.read_text(encoding="utf-8").splitlines()
            if line
        ]
        cases = {
            f"turn_{index:02d}_bag_{int(row['bag_count_before']):02d}":
                _view_from_public_trace_row(row, lexicon)
            for index, row in enumerate(public_rows)
        }
        repetitions = 3
    else:
        cases = _phase_views(args.public_turns_jsonl, lexicon)
        repetitions = 6
    native_bridge._ensure_trie(lexicon)
    original_ensure = klv2_reader.ensure_rust_klv2
    original_native_init = scrabble_native.init_nwl23_klv2

    original_counts = {"ensure_calls": 0, "table_installs": 0}
    reuse_counts = {"ensure_calls": 0, "table_installs": 0}
    active_arm: list[str | None] = [None]

    def counted_native_init(nodes, leaves):
        counts = original_counts if active_arm[0] == "original" else reuse_counts
        counts["table_installs"] += 1
        return original_native_init(nodes, leaves)

    scrabble_native.init_nwl23_klv2 = counted_native_init

    def original_path(lexicon_name: str | None) -> bool:
        original_counts["ensure_calls"] += 1
        payload = klv2_reader.export_klv2_for_native()
        if payload is None:
            return False
        nodes, leaves = payload
        scrabble_native.init_nwl23_klv2(nodes, leaves)
        return bool(scrabble_native.nwl23_klv2_loaded())

    def reuse_path(lexicon_name: str | None) -> bool:
        reuse_counts["ensure_calls"] += 1
        return original_ensure(lexicon_name)

    rows: dict[str, dict[str, list[dict]]] = {
        phase: {"original": [], "reuse": []} for phase in cases
    }
    for phase, view in cases.items():
        for pair in range(repetitions):
            order = ("original", "reuse") if pair % 2 == 0 else ("reuse", "original")
            for arm in order:
                active_arm[0] = arm
                klv2_reader.ensure_rust_klv2 = original_path if arm == "original" else reuse_path
                started = time.perf_counter()
                agent = SearchAgent(seed=0, candidates=6, trials=4, exact_endgame=False)
                move = agent.choose(view)
                elapsed_ms = (time.perf_counter() - started) * 1000.0
                stats = agent.last_stats
                rows[phase][arm].append(
                    {
                        "wall_ms": elapsed_ms,
                        "reported_wall_ms": stats.full_decision_wall_ms if stats else None,
                        "candidates": stats.candidates if stats else None,
                        "trials": stats.trials if stats else None,
                        "move": repr(move.placement_key()),
                    }
                )

    klv2_reader.ensure_rust_klv2 = original_ensure
    scrabble_native.init_nwl23_klv2 = original_native_init
    ratios = {}
    for phase, arms in rows.items():
        all_moves = {row["move"] for values in arms.values() for row in values}
        if len(all_moves) != 1:
            raise RuntimeError(f"original and reuse selected different actions in {phase}")
        for pair in range(repetitions):
            original_row = arms["original"][pair]
            reuse_row = arms["reuse"][pair]
            if (original_row["candidates"], original_row["trials"]) != (
                reuse_row["candidates"],
                reuse_row["trials"],
            ):
                raise RuntimeError(f"search work differed between arms in {phase}")
        medians = {
            arm: statistics.median(row["wall_ms"] for row in values)
            for arm, values in arms.items()
        }
        ratios[phase] = {
            "median_wall_ms": medians,
            "reuse_over_original_ratio": medians["reuse"] / medians["original"],
        }
    trajectory_summary = None
    if args.all_public_turns:
        original_totals = [
            sum(rows[phase]["original"][repeat]["wall_ms"] for phase in rows)
            for repeat in range(repetitions)
        ]
        reuse_totals = [
            sum(rows[phase]["reuse"][repeat]["wall_ms"] for phase in rows)
            for repeat in range(repetitions)
        ]
        original_median = statistics.median(original_totals)
        reuse_median = statistics.median(reuse_totals)
        trajectory_summary = {
            "scope": "sum of separate decision replays across one historical public trace; no game played",
            "synthetic_racks": True,
            "original_total_wall_ms": original_totals,
            "reuse_total_wall_ms": reuse_totals,
            "median_original_total_wall_ms": original_median,
            "median_reuse_total_wall_ms": reuse_median,
            "reuse_over_original_ratio": reuse_median / original_median,
        }
    result = json.dumps(
        {
            "profile": "fixed_public_decisions",
            "fixture_source": str(args.public_turns_jsonl),
            "source_use": "public predecision board, scores, bag, player, and rack sizes only",
            "lexicon": "NWL23",
            "platform": platform.platform(),
            "processor": platform.processor(),
            "logical_cpus": os.cpu_count(),
            "decision_rng_seed": 0,
            "search": {"engine": "rust", "candidates": 6, "trials": 4},
            "repetitions_per_arm_per_position": repetitions,
            "trajectory_replay_summary": trajectory_summary,
            "phase_inputs": {
                phase: {
                    "bag_count": view.bag_count,
                    "board_tiles": sum(
                        tile is not None for row in view.board.grid for tile in row
                    ),
                    "rack_size": len(view.rack),
                    "scores": view.scores,
                }
                for phase, view in cases.items()
            },
            "phase_summary": ratios,
            "ensure_counts": {
                "original": original_counts,
                "reuse": reuse_counts,
            },
            "rows": rows,
        },
        sort_keys=True,
    )
    print(result)
    if args.json_out is not None:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(result + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
