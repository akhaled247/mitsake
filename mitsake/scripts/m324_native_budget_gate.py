"""Frozen-state native cost and decision-agreement gate for M-324 worlds=8."""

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
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine import agents
from scrabble_engine.agents import SearchAgent
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.opponent_belief import update_rack_posterior
from scripts.m312_posterior_phase_audit import _prior_move, _view
from scripts.m310_candidate_audit import _with_zero_streaks
from scripts.m315_ex279_timing_gate import _seed

PARTICLE_BUDGET = 8


def _tv(left, right) -> float:
    a, b = dict(left.particles), dict(right.particles)
    return 0.5 * sum(abs(a.get(k, 0.0) - b.get(k, 0.0)) for k in a.keys() | b.keys())


def audit(trace_path: Path, output_path: Path, lexicon_path: str) -> dict:
    games: dict[tuple[int, int], list[dict]] = defaultdict(list)
    for line in trace_path.open("r", encoding="utf-8"):
        row = json.loads(line)
        games[(int(row["seed"]), int(row["game_index"]))].append(row)
    lexicon = get_cached_lexicon(lexicon_path)
    selected = []
    for (seed, game_index), raw in sorted(games.items()):
        rows = _with_zero_streaks(sorted(raw, key=lambda x: int(x["turn_index"])))
        for i, row in enumerate(rows):
            if (row.get("agent_id") == "macondo-simming" and row.get("move_kind") == "play"
                    and i > 0 and rows[i-1].get("agent_id") == "search"
                    and i+1 < len(rows) and rows[i+1].get("agent_id") == "search"):
                selected.append((seed, game_index, row, rows[i-1], rows[i+1]))
                break

    results, errors, times_treatment, times64 = [], [], [], []
    original_updater = agents.update_rack_posterior
    try:
        for pos, (seed, game_index, reply, previous_row, current_row) in enumerate(selected):
            try:
                previous_view = _view(previous_row, lexicon)
                current_view = _view(current_row, lexicon)
                previous_move = _prior_move(previous_row, previous_view, lexicon)
                turn = int(reply["turn_index"])
                inference_seed = _seed(seed, game_index, turn)

                def run(budget: int):
                    def configured(*args, **kwargs):
                        kwargs.update(particle_budget=budget, temperature=3.0,
                                      normalized_softmax=True, batch_normalized_softmax=True)
                        return update_rack_posterior(*args, **kwargs)
                    agents.update_rack_posterior = configured
                    agent = SearchAgent(
                        seed=inference_seed, candidates=12, trials=64,
                        opponent_rack_model="observed_play_softmax_posterior",
                        rollout_depth=2, rollout_depth_ms_cap=6000.0,
                        candidate_pool="equity_score_union",
                    )
                    agent._belief_previous_view = previous_view
                    agent._belief_previous_move = previous_move
                    started = time.perf_counter()
                    move = agent.choose(current_view)
                    elapsed = (time.perf_counter() - started) * 1000.0
                    posterior = agent._current_rack_posterior
                    return move, posterior, elapsed

                # Alternate order to reduce systematic warm-cache/order effects.
                if pos % 2 == 0:
                    move8, post8, elapsed8 = run(PARTICLE_BUDGET)
                    move64, post64, elapsed64 = run(64)
                else:
                    move64, post64, elapsed64 = run(64)
                    move8, post8, elapsed8 = run(PARTICLE_BUDGET)
                times_treatment.append(post8.sampling_seconds * 1000.0)
                times64.append(post64.sampling_seconds * 1000.0)
                results.append({
                    "seed": seed, "game_index": game_index, "reply_turn_index": turn,
                    "order": "8_then_64" if pos % 2 == 0 else "64_then_8",
                    "native_update_ms_treatment": post8.sampling_seconds * 1000.0,
                    "native_update_ms_64": post64.sampling_seconds * 1000.0,
                    "fallback_8": post8.fallback_reason, "fallback_64": post64.fallback_reason,
                    "ess_treatment": post8.effective_sample_size, "ess_64": post64.effective_sample_size,
                    "tv_treatment_vs_64": _tv(post8, post64),
                    "root_action_treatment": repr(move8), "root_action_64": repr(move64),
                    "root_action_agreement": move8 == move64,
                    "decision_elapsed_ms_8": elapsed8, "decision_elapsed_ms_64": elapsed64,
                })
            except Exception as exc:
                errors.append({"seed": seed, "game_index": game_index,
                               "error": f"{type(exc).__name__}: {exc}"})
    finally:
        agents.update_rack_posterior = original_updater

    def stats(values):
        ordered = sorted(values)
        return {"median": statistics.median(ordered) if ordered else None,
                "p90": ordered[min(len(ordered)-1, int(.9*len(ordered)))] if ordered else None,
                "max": max(ordered) if ordered else None}
    complete = len(selected) == 20 and len(results) == 20 and not errors
    report = {
        "schema_version": 1, "experiment_id": f"M-324-native-budget-{PARTICLE_BUDGET}-vs-64",
        "purpose": "Frozen-state native cost, posterior distance, and root-action agreement; no strength claim",
        "trace_path": str(trace_path), "selected_positions": len(selected),
        "completed_pairs": len(results), "errors": errors,
        "treatment_worlds": PARTICLE_BUDGET,
        "treatment_native_update_ms": stats(times_treatment),
        "worlds_64_native_update_ms": stats(times64),
        "median_tv_treatment_vs_64": statistics.median([r["tv_treatment_vs_64"] for r in results]) if results else None,
        "mean_ess_treatment": statistics.mean([r["ess_treatment"] for r in results]) if results else None,
        "mean_ess_64": statistics.mean([r["ess_64"] for r in results]) if results else None,
        "root_action_agreements": sum(r["root_action_agreement"] for r in results),
        "complete": complete,
        "screen_passed": complete and all(r["fallback_8"] is None and r["fallback_64"] is None for r in results)
            and stats(times_treatment)["median"] <= 40.0 and stats(times_treatment)["p90"] <= 100.0
            and sum(r["root_action_agreement"] for r in results) >= 16,
        "positions": results,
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
    report = audit(args.turn_jsonl, args.output_json, args.lexicon)
    print(json.dumps({k: v for k, v in report.items() if k != "positions"}, indent=2))
    return 0 if report["screen_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
