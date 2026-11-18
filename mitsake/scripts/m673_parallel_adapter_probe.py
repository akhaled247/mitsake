"""Pre-data deterministic parity and throughput gate for M673's four-worker evaluator."""
from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
sys.path.insert(0, str(ROOT))

from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.robust_reply_experiment import run_parallel, run_serial

PILOT_BUDGET = {"baseline_worlds": 8, "treatment_worlds": 4, "reference_worlds": 24}


def _task(game: Game, position_id: str) -> dict:
    view = game.public_view()
    return {
        "position_id": position_id,
        "source_game_id": "local-seed-31",
        "profile": "local_fixture",
        "split": "development",
        "state": {
            "board_rows": [
                "".join("." if tile is None else tile.token() for tile in row)
                for row in view.board.grid
            ],
            "rack": [tile.token() for tile in view.rack],
            "unseen": dict(view.unseen),
            "opponent_rack_size": view.opponent_rack_size,
            "bag_count": view.bag_count,
            "scores": list(view.scores),
            "player": view.player,
            "consecutive_zeros": view.consecutive_zeros,
            "endgame_mode": view.endgame_mode,
        },
        "budget": PILOT_BUDGET,
    }


def run(output: Path) -> dict:
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lexicon, seed=31)
    tasks = []
    targets = {0, 6, 12, 18}
    for ply in range(19):
        if ply in targets:
            tasks.append(_task(game, f"local-ply-{ply}"))
        view = game.public_view()
        plays = generate_plays(view.board, view.rack, lexicon)
        if not plays:
            break
        game.apply(plays[0])
    if len(tasks) != 4:
        raise RuntimeError(f"expected four timing roots, got {len(tasks)}")

    started = time.perf_counter()
    serial = run_serial(tasks, str(default_lexicon_path()))
    serial_wall = time.perf_counter() - started
    started = time.perf_counter()
    parallel = run_parallel(tasks, workers=4, lexicon_path=str(default_lexicon_path()))
    parallel_wall = time.perf_counter() - started
    result_fields = (
        "position_id", "root_action_ids", "baseline_action", "treatment_action",
        "baseline_reference_regret_by_model", "treatment_reference_regret_by_model",
        "baseline_worst_case_regret", "treatment_worst_case_regret", "paired_loss_delta",
        "calls", "expected_calls", "baseline_selection_means", "treatment_selection_means",
        "reference_means",
    )
    parity = all(
        all(serial_row[key] == parallel_row[key] for key in result_fields)
        for serial_row, parallel_row in zip(serial, parallel, strict=True)
    )
    speedup = serial_wall / parallel_wall
    result = {
        "experiment": "M673",
        "purpose": "pre-data four-worker result parity and throughput gate",
        "fixture": "four local NWL23 public states from one first-legal trajectory (plies 0, 6, 12, 18)",
        "fixture_seed": 31,
        "budget_per_root": PILOT_BUDGET,
        "workers": 4,
        "serial_wall_seconds": serial_wall,
        "four_worker_wall_seconds": parallel_wall,
        "throughput_speedup": speedup,
        "serial_process_cpu_seconds": sum(row["process_cpu_seconds"] for row in serial),
        "parallel_process_cpu_seconds_sum": sum(row["process_cpu_seconds"] for row in parallel),
        "serial_parallel_result_parity": parity,
        "pass": parity and speedup >= 1.5,
        "target_speedup": 1.5,
        "serial_rows": serial,
        "parallel_rows": parallel,
    }
    # Populate the exact arithmetic without relying on timer output.
    result["calls_per_root"] = (
        12 * PILOT_BUDGET["baseline_worlds"]
        + 12 * PILOT_BUDGET["treatment_worlds"] * 3
        + 12 * PILOT_BUDGET["reference_worlds"] * 3
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        default=REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-673_parallel_adapter_probe.json",
    )
    args = parser.parse_args()
    result = run(args.output)
    summary = {key: value for key, value in result.items() if not key.endswith("_rows")}
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
