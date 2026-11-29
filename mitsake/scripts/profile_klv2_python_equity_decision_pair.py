"""Pair old and single-lookup equity paths across fixed public decisions."""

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

from profile_klv2_bridge_decision import _phase_views, _view_from_public_trace_row
from scrabble_engine import agents, klv2_reader
from scrabble_engine.agents import SearchAgent
from scrabble_engine.evaluate import exposure_penalty, leave_value, remaining_letters
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import notation


def _prior_equity(board, rack, move, *, lexicon_name=None) -> float:
    """Reproduce the pre-optimization evaluator for paired timing."""
    if move.kind != "play":
        return -1_000_000.0
    leave = remaining_letters(rack, move.placements)
    exposure = 0.0
    if not klv2_reader.lexicon_uses_klv2(lexicon_name):
        exposure = exposure_penalty(board, move.placements)
    return move.score + leave_value(leave, lexicon_name=lexicon_name) - exposure


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--public-turns-jsonl", type=Path)
    parser.add_argument("--all-public-turns", action="store_true")
    parser.add_argument("--json-out", type=Path, required=True)
    parser.add_argument("--repetitions", type=int, default=6)
    parser.add_argument("--candidates", type=int, default=6)
    parser.add_argument("--trials", type=int, default=4)
    args = parser.parse_args()

    os.environ["SCRABBLE_ENGINE"] = "python"
    if not klv2_reader.configured_klv2_path().is_file():
        raise SystemExit("configured local NWL23 KLV2 table is required")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    trace_path = args.public_turns_jsonl or (
        ROOT.parent
        / "ai-vault-scrabble"
        / "AI_Vault"
        / "experiments"
        / "M-794_data"
        / "20297468"
        / "control"
        / "turns.jsonl"
    )
    if args.all_public_turns:
        rows = [
            json.loads(line)
            for line in trace_path.read_text(encoding="utf-8").splitlines()
            if line
        ]
        views = {
            f"turn_{index:02d}_bag_{int(row['bag_count_before']):02d}":
                _view_from_public_trace_row(row, lexicon)
            for index, row in enumerate(rows)
        }
    else:
        views = _phase_views(trace_path, lexicon)
    if not klv2_reader._default_klv2():
        raise SystemExit("failed to load configured local NWL23 KLV2 table")

    results: dict[str, dict[str, list[dict]]] = {
        name: {"prior": [], "current": []} for name in views
    }
    current_equity = agents.equity
    try:
        for phase_index, (phase, view) in enumerate(views.items()):
            for repetition in range(args.repetitions):
                order = (
                    ("prior", "current")
                    if (repetition + phase_index) % 2 == 0
                    else ("current", "prior")
                )
                for arm in order:
                    agents.equity = _prior_equity if arm == "prior" else current_equity
                    agent = SearchAgent(
                        seed=0,
                        candidates=args.candidates,
                        trials=args.trials,
                        exact_endgame=False,
                    )
                    started = time.perf_counter()
                    move = agent.choose(view)
                    elapsed = time.perf_counter() - started
                    stats = agent.last_stats
                    if stats is None:
                        raise RuntimeError("missing SearchStats")
                    results[phase][arm].append(
                        {
                            "wall_seconds": elapsed,
                            "move": notation(view.board, move),
                            "candidates": stats.candidates,
                            "trials": stats.trials,
                            "simulations": stats.simulations,
                        }
                    )
            if args.all_public_turns:
                print(json.dumps({"completed_position": phase}), flush=True)
    finally:
        agents.equity = current_equity

    phase_summary = {}
    for phase, arms in results.items():
        moves = {row["move"] for arm_rows in arms.values() for row in arm_rows}
        if len(moves) != 1:
            raise RuntimeError(f"old and current equity paths selected different moves in {phase}")
        for prior, current in zip(arms["prior"], arms["current"]):
            if (prior["candidates"], prior["trials"], prior["simulations"]) != (
                current["candidates"], current["trials"], current["simulations"]
            ):
                raise RuntimeError(f"search work differed between arms in {phase}")
        medians = {
            arm: statistics.median(row["wall_seconds"] for row in arm_rows)
            for arm, arm_rows in arms.items()
        }
        phase_summary[phase] = {
            "move": next(iter(moves)),
            "median_wall_seconds": medians,
            "current_over_prior_ratio": medians["current"] / medians["prior"],
        }

    totals = {
        arm: [
            sum(results[phase][arm][repetition]["wall_seconds"] for phase in views)
            for repetition in range(args.repetitions)
        ]
        for arm in ("prior", "current")
    }
    total_medians = {arm: statistics.median(values) for arm, values in totals.items()}
    artifact = {
        "classification": "paired Python-engine decision timing; local diagnostic only",
        "source_use": "public predecision board, scores, bag, player and rack sizes only",
        "rack_source": "synthetic inventory-valid racks",
        "position_source": str(trace_path),
        "positions": len(views),
        "trajectory_mode": "all public predecision states" if args.all_public_turns else "four phase fixtures",
        "repetitions_per_arm_per_position": args.repetitions,
        "search": {
            "engine": "python",
            "seed": 0,
            "candidates": args.candidates,
            "trials": args.trials,
        },
        "phase_summary": phase_summary,
        "paired_total_wall_seconds": totals,
        "median_paired_total_wall_seconds": total_medians,
        "current_over_prior_ratio": total_medians["current"] / total_medians["prior"],
        "platform": platform.platform(),
    }
    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    args.json_out.write_text(json.dumps(artifact, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "json": str(args.json_out),
                "median_paired_total_wall_seconds": total_medians,
                "current_over_prior_ratio": artifact["current_over_prior_ratio"],
                "positions": len(views),
                "phase_ratios": {
                    phase: row["current_over_prior_ratio"]
                    for phase, row in phase_summary.items()
                },
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
