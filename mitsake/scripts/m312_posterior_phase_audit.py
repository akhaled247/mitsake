"""Descriptive M-312 phase-stratified audit of the existing rack posterior."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move, generate_plays
from scrabble_engine.opponent_belief import update_rack_posterior
from scrabble_engine.tiles import Tile
from scripts.m310_candidate_audit import (
    _actual_key,
    _board,
    _placements_key,
    _public_unseen,
    _rack,
    _with_zero_streaks,
)


def _position_seed(seed: int, turn_index: int) -> int:
    raw = f"M312:{seed}:{turn_index}".encode("ascii")
    return int.from_bytes(hashlib.sha256(raw).digest()[:8], "little")


def _view(row: dict, lexicon) -> PublicView:
    board = _board(row["board_before"])
    rack = _rack(row["acting_rack_before"])
    unseen = _public_unseen(row["board_before"], rack)
    opponent_size = int(row["rack_sizes_before"][1 - int(row["player"])])
    if sum(unseen.values()) != int(row["bag_count_before"]) + opponent_size:
        raise ValueError(f"unseen-count mismatch at {row['seed']}:{row['turn_index']}")
    return PublicView(
        board=board,
        rack=rack,
        unseen=unseen,
        opponent_rack_size=opponent_size,
        bag_count=int(row["bag_count_before"]),
        scores=tuple(int(score) for score in row["scores_before"]),
        player=int(row["player"]),
        lexicon=lexicon,
        endgame_mode="wespa_double",
        consecutive_zeros=int(row["consecutive_zeros_before"]),
    )


def _prior_move(row: dict, view: PublicView, lexicon) -> Move:
    if row["move_kind"] in ("pass", "exchange"):
        return Move(kind=row["move_kind"], score=int(row["move_score"]))
    actual = _actual_key(row)
    move = next(
        (candidate for candidate in generate_plays(view.board, view.rack, lexicon)
         if _placements_key(candidate) == actual),
        None,
    )
    if move is None:
        raise ValueError(f"could not reconstruct legal prior play at {row['seed']}:{row['turn_index']}")
    notation_score = re.search(r"\s(-?\d+)$", row["move_notation"])
    if notation_score is None or move.score != int(notation_score.group(1)):
        raise ValueError(f"prior play notation score mismatch at {row['seed']}:{row['turn_index']}")
    # Terminal telemetry move_score includes rack settlement; notation retains
    # the raw placement score. The public score delta remains an integrity check.
    score_delta = int(row["scores_after"][int(row["player"])]) - int(
        row["scores_before"][int(row["player"])]
    )
    if score_delta != int(row["move_score"]):
        raise ValueError(f"live score delta mismatch at {row['seed']}:{row['turn_index']}")
    return move


def _summarize(values: list[float]) -> dict:
    if not values:
        return {"count": 0, "median": None, "p90": None, "min": None, "max": None}
    ordered = sorted(values)
    return {
        "count": len(values),
        "median": statistics.median(values),
        "p90": ordered[min(len(ordered) - 1, int(0.9 * len(ordered)))],
        "min": min(values),
        "max": max(values),
    }


def audit(trace_path: Path, selected_path: Path, output_path: Path, lexicon_path: str) -> dict:
    selected_doc = json.loads(selected_path.read_text(encoding="utf-8"))
    selected = {
        (int(item["seed"]), int(item["turn_index"])): item
        for item in selected_doc["positions"]
    }
    all_rows: dict[tuple[int, int], list[dict]] = defaultdict(list)
    with trace_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            all_rows[(int(row["seed"]), int(row["game_index"]))].append(row)

    lexicon = get_cached_lexicon(lexicon_path)
    results = []
    errors = []
    for (seed, game_index), rows in all_rows.items():
        rows.sort(key=lambda item: int(item["turn_index"]))
        search_rows = [
            row for row in _with_zero_streaks(rows)
            if row.get("agent_id") == "search"
        ]
        previous_row = None
        previous_view = None
        previous_move = None
        for current_row in search_rows:
            key = (int(current_row["seed"]), int(current_row["turn_index"]))
            if key in selected:
                started = time.perf_counter()
                try:
                    current_view = _view(current_row, lexicon)
                    if previous_row is None:
                        posterior = update_rack_posterior(
                            None, None, current_view,
                            rng=random.Random(_position_seed(*key)),
                            particle_budget=256,
                            temperature=6.0,
                        )
                    else:
                        posterior = update_rack_posterior(
                            previous_view, previous_move, current_view,
                            rng=random.Random(_position_seed(*key)),
                            particle_budget=256,
                            temperature=6.0,
                        )
                    weights = [float(weight) for _, weight in posterior.particles]
                    results.append({
                        "seed": seed,
                        "game_index": game_index,
                        "turn_index": key[1],
                        "bag_bin": selected[key]["bag_bin"],
                        "bag_count": int(current_row["bag_count_before"]),
                        "updated": bool(posterior.updated),
                        "fallback_reason": posterior.fallback_reason,
                        "processed_particles": int(posterior.particle_count),
                        "unique_racks": len(weights),
                        "ess": float(posterior.effective_sample_size),
                        "ess_fraction": float(posterior.effective_sample_size) / 256.0,
                        "top_particle_mass": max(weights, default=0.0),
                        "sampling_seconds": float(posterior.sampling_seconds),
                        "wall_ms": (time.perf_counter() - started) * 1000.0,
                    })
                except Exception as exc:
                    errors.append({"seed": seed, "turn_index": key[1], "error": f"{type(exc).__name__}: {exc}"})
            previous_row = current_row
            previous_view = _view(current_row, lexicon)
            previous_move = _prior_move(current_row, previous_view, lexicon)

    summaries = {}
    for bag_bin in ("61+", "31-60", "15-30", "0-14"):
        group = [row for row in results if row["bag_bin"] == bag_bin]
        successful = [row for row in group if row["updated"]]
        reasons: dict[str, int] = {}
        for row in group:
            if row["fallback_reason"]:
                reasons[row["fallback_reason"]] = reasons.get(row["fallback_reason"], 0) + 1
        summaries[bag_bin] = {
            "positions": len(group),
            "successful_updates": len(successful),
            "success_rate": len(successful) / len(group) if group else None,
            "fallback_reasons": reasons,
            "ess": _summarize([row["ess"] for row in successful]),
            "ess_fraction": _summarize([row["ess_fraction"] for row in successful]),
            "unique_racks": _summarize([row["unique_racks"] for row in successful]),
            "top_particle_mass": _summarize([row["top_particle_mass"] for row in successful]),
            "sampling_seconds": _summarize([row["sampling_seconds"] for row in successful]),
            "wall_ms": _summarize([row["wall_ms"] for row in group]),
        }
    report = {
        "schema_version": 1,
        "experiment_id": "M-312",
        "purpose": "Exploratory phase-specific posterior feasibility; not a strength estimate",
        "trace_path": str(trace_path),
        "selected_positions_path": str(selected_path),
        "particle_budget": 256,
        "temperature": 6.0,
        "selected_positions": len(selected),
        "evaluated_positions": len(results),
        "reconstruction_errors": errors,
        "summaries_by_bag_bin": summaries,
        "positions": results,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--turn-jsonl", type=Path, required=True)
    parser.add_argument("--selected-positions-json", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    args = parser.parse_args()
    report = audit(args.turn_jsonl, args.selected_positions_json, args.output_json, args.lexicon)
    print(json.dumps({key: value for key, value in report.items() if key != "positions"}, indent=2))
    return 0 if not report["reconstruction_errors"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
