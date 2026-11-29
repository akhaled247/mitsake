"""Paired same-process decision timing for vector vs stack KLV2 lookup."""

from __future__ import annotations

import argparse
import json
import os
import platform
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from profile_klv2_bridge_decision import _view_from_public_trace_row
from scrabble_engine import native_bridge
from scrabble_engine.agents import SearchAgent
from scrabble_engine.klv2_reader import configured_klv2_path
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import notation


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--public-turns-jsonl",
        type=Path,
        default=(
            ROOT.parent
            / "ai-vault-scrabble"
            / "AI_Vault"
            / "experiments"
            / "M-794_data"
            / "20297468"
            / "control"
            / "turns.jsonl"
        ),
    )
    parser.add_argument("--json-out", type=Path, required=True)
    parser.add_argument("--repetitions", type=int, default=5)
    parser.add_argument("--candidates", type=int, default=6)
    parser.add_argument("--trials", type=int, default=4)
    parser.add_argument("--candidate-pool", choices=("equity", "equity_score_union"), default="equity")
    args = parser.parse_args()

    if not configured_klv2_path().is_file():
        raise SystemExit("configured local NWL23 KLV2 table is required")
    os.environ["SCRABBLE_ENGINE"] = "rust"
    import scrabble_native

    if not hasattr(scrabble_native, "set_nwl23_stack_lookup"):
        raise SystemExit("build scrabble_native with the klv2-lookup-profile feature")

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    public_rows = [
        json.loads(line)
        for line in args.public_turns_jsonl.read_text(encoding="utf-8").splitlines()
        if line
    ]
    views = [(_view_from_public_trace_row(row, lexicon), row) for row in public_rows]
    native_bridge._ensure_trie(lexicon)

    rows: dict[str, list[list[dict]]] = {
        "vector": [[] for _ in views],
        "stack": [[] for _ in views],
    }
    try:
        for repetition in range(args.repetitions):
            for position_index, (view, _row) in enumerate(views):
                order = (
                    ("vector", "stack")
                    if (repetition + position_index) % 2 == 0
                    else ("stack", "vector")
                )
                for mode in order:
                    scrabble_native.set_nwl23_stack_lookup(mode == "stack")
                    agent = SearchAgent(
                        seed=0,
                        candidates=args.candidates,
                        trials=args.trials,
                        candidate_pool=args.candidate_pool,
                        exact_endgame=False,
                    )
                    wall_start = time.perf_counter()
                    move = agent.choose(view)
                    wall_seconds = time.perf_counter() - wall_start
                    stats = agent.last_stats
                    if stats is None:
                        raise RuntimeError("missing SearchStats")
                    rows[mode][position_index].append(
                        {
                            "wall_seconds": wall_seconds,
                            "move": notation(view.board, move),
                            "candidates": stats.candidates,
                            "trials": stats.trials,
                        }
                    )
    finally:
        scrabble_native.set_nwl23_stack_lookup(True)

    position_rows = []
    for position_index, (view, row) in enumerate(views):
        vector_rows = rows["vector"][position_index]
        stack_rows = rows["stack"][position_index]
        if len({r["move"] for r in vector_rows + stack_rows}) != 1:
            raise RuntimeError(f"lookup variants selected different actions at position {position_index}")
        for vector, stack in zip(vector_rows, stack_rows):
            if (vector["candidates"], vector["trials"]) != (
                stack["candidates"],
                stack["trials"],
            ):
                raise RuntimeError(f"search work differed at position {position_index}")
        position_rows.append(
            {
                "position_index": position_index,
                "bag_count": view.bag_count,
                "board_tiles": sum(
                    tile is not None for board_row in view.board.grid for tile in board_row
                ),
                "scores": view.scores,
                "rack_size": len(view.rack),
                "move": vector_rows[0]["move"],
                "vector_wall_median_seconds": statistics.median(
                    r["wall_seconds"] for r in vector_rows
                ),
                "stack_wall_median_seconds": statistics.median(
                    r["wall_seconds"] for r in stack_rows
                ),
            }
        )

    paired_totals = {
        mode: [
            sum(rows[mode][position][repeat]["wall_seconds"] for position in range(len(views)))
            for repeat in range(args.repetitions)
        ]
        for mode in ("vector", "stack")
    }
    medians = {mode: statistics.median(values) for mode, values in paired_totals.items()}
    artifact = {
        "classification": "same-process paired local decision timing; no strength inference",
        "build": "release with diagnostic klv2-lookup-profile feature",
        "source_use": "public predecision board, scores, bag, player, rack sizes only",
        "rack_source": "synthetic inventory-valid racks",
        "position_source": str(args.public_turns_jsonl),
        "positions": len(views),
        "repetitions_per_mode_per_position": args.repetitions,
        "order": "alternating vector/stack by repetition and position parity",
        "search": {
            "candidates": args.candidates,
            "trials": args.trials,
            "candidate_pool": args.candidate_pool,
            "engine": "rust",
            "decision_seed": 0,
        },
        "paired_total_wall_seconds": paired_totals,
        "median_paired_total_wall_seconds": medians,
        "stack_over_vector_ratio": medians["stack"] / medians["vector"],
        "positions_detail": position_rows,
        "platform": platform.platform(),
    }
    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    args.json_out.write_text(json.dumps(artifact, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "json": str(args.json_out),
                "median_paired_total_wall_seconds": medians,
                "stack_over_vector_ratio": artifact["stack_over_vector_ratio"],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
