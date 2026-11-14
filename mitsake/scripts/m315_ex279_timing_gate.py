"""Run EX-279's frozen 64-particle posterior timing gate on M-314 replies."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.opponent_belief import update_rack_posterior
from scripts.m312_posterior_phase_audit import _prior_move, _view
from scripts.m310_candidate_audit import _with_zero_streaks


def _seed(seed: int, game_index: int, turn: int) -> int:
    raw = f"EX279:{seed}:{game_index}:{turn}".encode("ascii")
    return int.from_bytes(hashlib.sha256(raw).digest()[:8], "little")


def audit(trace_path: Path, output_path: Path, lexicon_path: str) -> dict:
    games: dict[tuple[int, int], list[dict]] = defaultdict(list)
    with trace_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            games[(int(row["seed"]), int(row["game_index"]))].append(row)
    lexicon = get_cached_lexicon(lexicon_path)
    selected = []
    errors = []
    for (seed, game_index), raw_rows in sorted(games.items()):
        rows = _with_zero_streaks(sorted(raw_rows, key=lambda item: int(item["turn_index"])))
        for index, row in enumerate(rows):
            if (
                row.get("agent_id") != "macondo-simming"
                or row.get("move_kind") != "play"
                or index == 0
                or rows[index - 1].get("agent_id") != "search"
                or index + 1 >= len(rows)
                or rows[index + 1].get("agent_id") != "search"
            ):
                continue
            selected.append((seed, game_index, row, rows[index - 1], rows[index + 1]))
            break

    results = []
    for seed, game_index, reply, previous_row, current_row in selected:
        try:
            previous_view = _view(previous_row, lexicon)
            current_view = _view(current_row, lexicon)
            previous_move = _prior_move(previous_row, previous_view, lexicon)
            started = time.perf_counter()
            posterior = update_rack_posterior(
                previous_view,
                previous_move,
                current_view,
                rng=random.Random(_seed(seed, game_index, int(reply["turn_index"]))),
                particle_budget=64,
                temperature=3.0,
                normalized_softmax=True,
            )
            wall_ms = (time.perf_counter() - started) * 1000.0
            results.append({
                "seed": seed,
                "game_index": game_index,
                "reply_turn_index": int(reply["turn_index"]),
                "previous_search_turn_index": int(previous_row["turn_index"]),
                "current_search_turn_index": int(current_row["turn_index"]),
                "updated": bool(posterior.updated),
                "fallback_reason": posterior.fallback_reason,
                "processed_particles": int(posterior.particle_count),
                "valid_particles": int(posterior.valid_particle_count),
                "ess": float(posterior.effective_sample_size),
                "sampling_seconds": float(posterior.sampling_seconds),
                "wall_ms": wall_ms,
            })
        except Exception as exc:
            errors.append({"seed": seed, "game_index": game_index, "error": f"{type(exc).__name__}: {exc}"})

    ordered = sorted(row["wall_ms"] for row in results)
    p90 = ordered[min(len(ordered) - 1, int(0.9 * len(ordered)))] if ordered else None
    report = {
        "schema_version": 1,
        "experiment_id": "M-315-EX279-TIMING",
        "purpose": "Frozen pre-panel 64-particle normalized posterior timing gate; no strength claim",
        "trace_path": str(trace_path),
        "temperature": 3.0,
        "particle_budget": 64,
        "normalized_all_legal_softmax": True,
        "selected_games": len(selected),
        "completed_updates": len(results),
        "errors": errors,
        "median_wall_ms": statistics.median(ordered) if ordered else None,
        "p90_wall_ms": p90,
        "maximum_wall_ms": max(ordered) if ordered else None,
        "timing_gate_passed": len(selected) == 20 and len(results) == 20 and not errors and p90 is not None and p90 <= 6000.0,
        "updates": results,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--turn-jsonl", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    args = parser.parse_args()
    result = audit(args.turn_jsonl, args.output_json, args.lexicon)
    print(json.dumps({key: value for key, value in result.items() if key != "updates"}, indent=2))
    return 0 if result["timing_gate_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
