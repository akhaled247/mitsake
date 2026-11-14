"""Profile capped native depth-2 stages on preregistered costly local states (M576)."""
from __future__ import annotations

import argparse
import hashlib
import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scripts.m312_posterior_phase_audit import _view
from scripts.m333_adaptive_posterior import _eligible


TRACE = REPO / "ai-vault-scrabble/AI_Vault/experiments/traces/M-335_local_softmax_states_333040.jsonl"
PRIOR = REPO / "ai-vault-scrabble/AI_Vault/experiments/M-341_post_reply_substage.json"
CAP_MS = 1200.0
TOTAL_MS = 1200.0
RESERVE_MS = 300.0
REPEATS = 3


def action_key(move):
    return (
        move.kind,
        tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements)),
        move.score,
        move.main_word,
        tuple(move.words),
    )


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(agent: SearchAgent, view, seed: int) -> dict:
    agent.rng.seed(seed)
    started = time.perf_counter()
    move = agent.choose(view)
    wall_ms = (time.perf_counter() - started) * 1000.0
    stats = agent.last_stats
    return {
        "wall_ms": wall_ms,
        "native_call_ms": float(stats.root_gen_seconds) * 1000.0,
        "action": action_key(move),
        "cap_hit": bool(stats.depth2_cap_hit),
        "trials_full": int(stats.depth2_trials_full),
        "trial_body_ms": float(getattr(stats, "diagnostic_trial_body_ms", -1.0)),
        "reply_generation_ms": float(getattr(stats, "diagnostic_reply_generation_ms", -1.0)),
        "trial_setup_ms": float(getattr(stats, "diagnostic_trial_setup_ms", -1.0)),
        "our_response_ms": float(getattr(stats, "diagnostic_our_response_ms", -1.0)),
        "refill_draw_ms": float(getattr(stats, "diagnostic_refill_draw_ms", -1.0)),
        "cross_mask_ms": float(getattr(stats, "diagnostic_cross_mask_ms", -1.0)),
        "movegen_ms": float(getattr(stats, "diagnostic_movegen_ms", -1.0)),
        "ranking_ms": float(getattr(stats, "diagnostic_ranking_ms", -1.0)),
        "decision_overrun_ms": float(getattr(stats, "decision_deadline_overrun_ms", 0.0)),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--trace", type=Path, default=TRACE)
    parser.add_argument("--prior", type=Path, default=PRIOR)
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    args = parser.parse_args()

    prior = json.loads(args.prior.read_text(encoding="utf-8"))
    chosen = sorted(prior["states"], key=lambda row: float(row["median_response_ms"]), reverse=True)[:8]
    chosen_keys = {str(row["key"]) for row in chosen}
    states = {}
    for seed, game, _reply, _previous, current in _eligible(args.trace):
        key = f'{seed}:{game}:{current["turn_index"]}'
        if key in chosen_keys:
            states[key] = (int(seed), int(game), current)
    if set(states) != chosen_keys:
        raise RuntimeError(f"selected states missing from source trace: {sorted(chosen_keys - set(states))}")

    lexicon = get_cached_lexicon(args.lexicon)
    result_rows = []
    errors = []
    started = time.perf_counter()
    for index, row in enumerate(chosen):
        key = str(row["key"])
        seed, _game, state = states[key]
        view = _view(state, lexicon)
        agent_seed = seed + 909090
        agent = SearchAgent(
            seed=agent_seed,
            candidates=12,
            trials=8,
            rollout_depth=2,
            rollout_depth_ms_cap=CAP_MS,
            total_decision_deadline_ms=TOTAL_MS,
            search_decision_deadline_reserve_ms=RESERVE_MS,
            candidate_pool="equity_score_union",
            search_cooperative_movegen_deadline=False,
        )
        agent.diagnostic_depth2_stage_timing = True
        try:
            # Warm the native lexicon and state path, then reset RNG for each sample.
            run(agent, view, agent_seed)
            samples = [run(agent, view, agent_seed) for _ in range(REPEATS)]
            med = lambda name: statistics.median(float(sample[name]) for sample in samples)
            body = med("trial_body_ms")
            stages = {name: med(name) for name in (
                "reply_generation_ms", "trial_setup_ms", "our_response_ms",
                "refill_draw_ms", "cross_mask_ms",
            )}
            stage_valid = all(value >= 0.0 for value in [body, *stages.values()])
            stage_valid = stage_valid and stages["reply_generation_ms"] <= body + 3.0
            stage_valid = stage_valid and sum(stages.values()) <= body + 5.0
            result_rows.append({
                "key": key,
                "prior_median_response_ms": float(row["median_response_ms"]),
                "prior_median_post_reply_ms": float(row["median_post_reply_ms"]),
                "samples": samples,
                "median_native_call_ms": med("native_call_ms"),
                "median_wall_ms": med("wall_ms"),
                "median_trial_body_ms": body,
                "median_stages_ms": stages,
                "response_fraction_of_trial": stages["our_response_ms"] / body if body > 0 else None,
                "reply_fraction_of_trial": stages["reply_generation_ms"] / body if body > 0 else None,
                "stage_timing_sanity": stage_valid,
                "all_actions_stable": len({repr(sample["action"]) for sample in samples}) == 1,
                "all_samples_profiled": all(sample["trial_body_ms"] >= 0 for sample in samples),
                "any_cap_hit": any(sample["cap_hit"] for sample in samples),
            })
            print(f"state {len(result_rows)}/8 {key}: trial={body:.1f}ms response={stages['our_response_ms']:.1f}ms cap={result_rows[-1]['any_cap_hit']}", flush=True)
        except Exception as exc:
            errors.append({"key": key, "error": f"{type(exc).__name__}: {exc}"})

    response_fractions = [row["response_fraction_of_trial"] for row in result_rows if row["response_fraction_of_trial"] is not None]
    all_samples = [sample for row in result_rows for sample in row["samples"]]
    complete = len(result_rows) == 8 and not errors
    sanity = complete and all(row["stage_timing_sanity"] for row in result_rows)
    response_dominant = sum(value >= 0.60 for value in response_fractions)
    nonresponse_dominant = sum(value < 0.30 for value in response_fractions)
    result = {
        "schema_version": 1,
        "experiment_id": "M-576",
        "purpose": "capped native stage attribution on reused local states; diagnostic only, no strength claim",
        "status": "COMPLETE" if complete else "INCOMPLETE",
        "trace_path": str(args.trace),
        "trace_sha256": sha256(args.trace),
        "prior_path": str(args.prior),
        "prior_sha256": sha256(args.prior),
        "selected_state_keys": sorted(chosen_keys),
        "selection_rule": "eight highest prior M341 median_response_ms, descending",
        "cooperative_movegen_deadline": False,
        "profile_timing": True,
        "cap_ms": CAP_MS,
        "total_deadline_ms": TOTAL_MS,
        "reserve_ms": RESERVE_MS,
        "repeats_per_state": REPEATS,
        "completed_states": len(result_rows),
        "errors": errors,
        "wall_seconds": time.perf_counter() - started,
        "sample_count": len(all_samples),
        "sample_decision_overruns": sum(sample["decision_overrun_ms"] > 0 for sample in all_samples),
        "sample_timing_sanity_passed": bool(sanity),
        "states_response_at_least_60pct_of_trial": response_dominant,
        "states_response_below_30pct_of_trial": nonresponse_dominant,
        "median_response_fraction_of_trial": statistics.median(response_fractions) if response_fractions else None,
        "median_native_call_ms": statistics.median(row["median_native_call_ms"] for row in result_rows) if result_rows else None,
        "median_trial_body_ms": statistics.median(row["median_trial_body_ms"] for row in result_rows) if result_rows else None,
        "all_root_actions_stable_within_state": bool(complete and all(row["all_actions_stable"] for row in result_rows)),
        "states": result_rows,
    }
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "states"}, indent=2))
    return 0 if complete and sanity else 1


if __name__ == "__main__":
    raise SystemExit(main())
