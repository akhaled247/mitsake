"""Frozen label-free local runtime gate for M695's live reply selector."""
from __future__ import annotations

import argparse
import copy
import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.endgame import public_view_exact_eligible  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.moves import generate_plays_best  # noqa: E402


SEEDS = tuple(range(6951051, 6951055))
PHASE_PLIES = (0, 6, 12, 18, 24)
DECISION_CAP_MS = 6000.0
PILOT_WALL_CAP_SECONDS = 600.0


def run(output: Path) -> dict:
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    rows: list[dict] = []
    started = time.perf_counter()
    excluded_exact = 0
    excluded_no_play = 0
    eligible_roots = 0
    rows_path = output.with_suffix(".jsonl")
    rows_path.parent.mkdir(parents=True, exist_ok=True)
    rows_path.write_text("", encoding="utf-8")
    for game_seed in SEEDS:
        game = Game.new(lexicon, seed=game_seed)
        for ply in range(max(PHASE_PLIES) + 1):
            if time.perf_counter() - started >= PILOT_WALL_CAP_SECONDS:
                break
            if ply in PHASE_PLIES and not game.over:
                view = game.public_view()
                legal_probe = generate_plays_best(view.board, view.rack, lexicon)
                if legal_probe.best is None:
                    excluded_no_play += 1
                elif public_view_exact_eligible(view, 6):
                    excluded_exact += 1
                else:
                    eligible_roots += 1
                    for mode in ("max_score", "minimax_regret"):
                        agent = SearchAgent(
                            seed=game_seed * 100 + ply,
                            candidates=12,
                            trials=8,
                            exact_endgame=True,
                            exact_endgame_tile_threshold=6,
                            reply_eval=mode,
                            rollout_utility="legacy",
                            rollout_depth=2,
                            rollout_depth_ms_cap=DECISION_CAP_MS,
                            candidate_pool="equity",
                        )
                        before = time.perf_counter()
                        move = agent.choose(view)
                        wall_ms = (time.perf_counter() - before) * 1000.0
                        # Applying to a copy validates legality without advancing the
                        # random trajectory from which later pilot roots are drawn.
                        verifier = copy.deepcopy(game)
                        verifier.apply(move)
                        policy = dict(agent.last_m695_stats)
                        rows.append({
                            "game_seed": game_seed,
                            "ply": ply,
                            "policy": mode,
                            "legal_move": True,
                            "wall_ms": wall_ms,
                            "policy_stats": policy,
                        })
                        with rows_path.open("a", encoding="utf-8") as row_stream:
                            row_stream.write(json.dumps(rows[-1], separators=(",", ":")) + "\n")
                            row_stream.flush()
            if game.over:
                break
            trajectory_view = game.public_view()
            result = generate_plays_best(
                trajectory_view.board, trajectory_view.rack, lexicon
            )
            move = result.best
            if move is None:
                break
            game.apply(move)

    treatment = [row for row in rows if row["policy"] == "minimax_regret"]
    control = [row for row in rows if row["policy"] == "max_score"]
    overrun = [float(row["policy_stats"].get("deadline_overrun_ms", 0.0)) for row in treatment]
    complete = [int(row["policy_stats"].get("completed_batches", 0)) for row in treatment]
    elapsed = time.perf_counter() - started
    report = {
        "experiment": "M695",
        "stage": "label_free_local_runtime_feasibility",
        "seed_frame": list(SEEDS),
        "seed_policy": "four independent NWL23 reachable trajectories advanced by Rust generate_plays_best; inspect plies 0,6,12,18,24; require at least one legal root play and skip exact-endgame-eligible states; only public views passed to search",
        "exact_endgame_eligible_states_skipped": excluded_exact,
        "no_legal_play_states_skipped": excluded_no_play,
        "sampled_plies": list(PHASE_PLIES),
        "decision_cap_ms": DECISION_CAP_MS,
        "control_decisions": len(control),
        "treatment_decisions": len(treatment),
        "all_moves_legal": all(bool(row["legal_move"]) for row in rows),
        "treatment_full_batch_fraction": (
            sum(value >= 1 for value in complete) / len(complete) if complete else None
        ),
        "treatment_batches": complete,
        "treatment_p99_overrun_ms": (
            sorted(overrun)[min(len(overrun) - 1, int(0.99 * (len(overrun) - 1)))]
            if overrun else None
        ),
        "treatment_max_overrun_ms": max(overrun, default=None),
        "control_wall_median_ms": statistics.median(row["wall_ms"] for row in control) if control else None,
        "treatment_wall_median_ms": statistics.median(row["wall_ms"] for row in treatment) if treatment else None,
        "elapsed_seconds": elapsed,
        "wall_cap_seconds": PILOT_WALL_CAP_SECONDS,
        "eligible_roots": eligible_roots,
        "complete": len(control) == eligible_roots and len(treatment) == eligible_roots,
        "row_checkpoint": str(rows_path),
        "rows": rows,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = run(args.output)
    print(json.dumps({key: value for key, value in report.items() if key != "rows"}, indent=2))
    if report["treatment_decisions"] == 0 or not report["all_moves_legal"]:
        return 2
    if not report["complete"]:
        return 5
    if (report["treatment_full_batch_fraction"] or 0.0) < 0.90:
        return 3
    if (report["treatment_p99_overrun_ms"] or 0.0) > 250.0:
        return 4
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
