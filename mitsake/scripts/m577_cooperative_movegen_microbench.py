"""Paired capped-work screen for cooperative movegen deadline checks (M577)."""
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
from scrabble_engine.moves import generate_plays
from scripts.m312_posterior_phase_audit import _view
from scripts.m333_adaptive_posterior import _eligible

TRACE = REPO / "ai-vault-scrabble/AI_Vault/experiments/traces/M-335_local_softmax_states_333040.jsonl"
PRIOR = REPO / "ai-vault-scrabble/AI_Vault/experiments/M-341_post_reply_substage.json"
PROFILE = REPO / "ai-vault-scrabble/AI_Vault/experiments/M-576_capped_native_stage_attribution.json"
CAP_MS = 1200.0
TOTAL_MS = 1200.0
RESERVE_MS = 300.0
REPEATS = 5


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


def run(agent: SearchAgent, view, seed: int, legal_keys: set[tuple]) -> dict:
    agent.rng.seed(seed)
    started = time.perf_counter()
    move = agent.choose(view)
    wall_ms = (time.perf_counter() - started) * 1000.0
    stats = agent.last_stats
    action = action_key(move)
    legal = action in legal_keys or (move.kind == "pass" and not legal_keys)
    return {
        "wall_ms": wall_ms,
        "native_call_ms": float(stats.root_gen_seconds) * 1000.0,
        "completed_trials": int(stats.depth2_trials_full),
        "cap_hit": bool(stats.depth2_cap_hit),
        "movegen_interrupted": bool(stats.movegen_deadline_interrupted),
        "action": action,
        "action_legal": legal,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--trace", type=Path, default=TRACE)
    parser.add_argument("--prior", type=Path, default=PRIOR)
    parser.add_argument("--profile", type=Path, default=PROFILE)
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    args = parser.parse_args()

    profile = json.loads(args.profile.read_text(encoding="utf-8"))
    chosen_keys = list(profile["selected_state_keys"])
    if len(chosen_keys) != 8 or profile["status"] != "COMPLETE":
        raise RuntimeError("M576 profile is not complete or does not contain eight frozen states")
    prior = json.loads(args.prior.read_text(encoding="utf-8"))
    prior_by_key = {str(row["key"]): row for row in prior["states"]}
    chosen_order = [str(row["key"]) for row in sorted(
        prior["states"], key=lambda row: float(row["median_response_ms"]), reverse=True
    )[:8]]
    if set(chosen_keys) != set(chosen_order):
        raise RuntimeError("M576 selected states do not match the frozen M341 selection rule")

    states = {}
    for seed, game, _reply, _previous, current in _eligible(args.trace):
        key = f'{seed}:{game}:{current["turn_index"]}'
        if key in chosen_keys:
            states[key] = (int(seed), current)
    if set(states) != set(chosen_keys):
        raise RuntimeError(f"selected source states missing: {sorted(set(chosen_keys) - set(states))}")

    lexicon = get_cached_lexicon(args.lexicon)
    state_rows = []
    errors = []
    started_all = time.perf_counter()
    for state_index, key in enumerate(chosen_order):
        seed, state = states[key]
        view = _view(state, lexicon)
        legal_keys = {action_key(move) for move in generate_plays(view.board, view.rack, lexicon)}
        agents = {}
        for label, cooperative in (("off", False), ("on", True)):
            agents[label] = SearchAgent(
                seed=seed + 909090,
                candidates=12,
                trials=8,
                rollout_depth=2,
                rollout_depth_ms_cap=CAP_MS,
                total_decision_deadline_ms=TOTAL_MS,
                search_decision_deadline_reserve_ms=RESERVE_MS,
                candidate_pool="equity_score_union",
                search_cooperative_movegen_deadline=cooperative,
            )
            agents[label].diagnostic_depth2_stage_timing = False
        try:
            # Warm both configurations; warmup results are excluded.
            run(agents["off"], view, seed + 909090, legal_keys)
            run(agents["on"], view, seed + 909090, legal_keys)
            pairs = []
            for repetition in range(REPEATS):
                order = ("off", "on") if (state_index + repetition) % 2 == 0 else ("on", "off")
                observed = {label: run(agents[label], view, seed + 909090, legal_keys) for label in order}
                pairs.append({"off": observed["off"], "on": observed["on"]})
            med_off = statistics.median(pair["off"]["completed_trials"] for pair in pairs)
            med_on = statistics.median(pair["on"]["completed_trials"] for pair in pairs)
            delta_fraction = (med_on - med_off) / med_off if med_off else None
            state_rows.append({
                "key": key,
                "prior_median_response_ms": float(prior_by_key[key]["median_response_ms"]),
                "pairs": pairs,
                "median_off_completed_trials": med_off,
                "median_on_completed_trials": med_on,
                "median_trial_delta_fraction": delta_fraction,
                "off_interruptions": sum(pair["off"]["movegen_interrupted"] for pair in pairs),
                "on_interruptions": sum(pair["on"]["movegen_interrupted"] for pair in pairs),
                "all_actions_legal": all(pair[label]["action_legal"] for pair in pairs for label in ("off", "on")),
                "max_wall_ms": max(pair[label]["wall_ms"] for pair in pairs for label in ("off", "on")),
                "off_median_wall_ms": statistics.median(pair["off"]["wall_ms"] for pair in pairs),
                "on_median_wall_ms": statistics.median(pair["on"]["wall_ms"] for pair in pairs),
            })
            print(f"state {len(state_rows)}/8 {key}: trials {med_off:g}->{med_on:g}, interruptions {state_rows[-1]['on_interruptions']}/5", flush=True)
        except Exception as exc:
            errors.append({"key": key, "error": f"{type(exc).__name__}: {exc}"})

    complete = len(state_rows) == 8 and not errors
    all_pairs = [pair for row in state_rows for pair in row["pairs"]]
    all_legal = complete and all(row["all_actions_legal"] for row in state_rows)
    max_wall = max((row["max_wall_ms"] for row in state_rows), default=None)
    no_overrun = complete and all(pair[label]["wall_ms"] <= TOTAL_MS for pair in all_pairs for label in ("off", "on"))
    quality = bool(complete and all_legal and no_overrun)
    interrupted_states = sum(row["on_interruptions"] > 0 for row in state_rows)
    gains = sum((row["median_trial_delta_fraction"] or 0.0) >= 0.10 for row in state_rows)
    losses = sum((row["median_trial_delta_fraction"] or 0.0) < -0.10 for row in state_rows)
    falsified = interrupted_states >= 4 and (gains <= 2 or losses >= 5)
    supported = interrupted_states >= 4 and gains >= 5 and losses <= 2
    result = {
        "schema_version": 1,
        "experiment_id": "M-577",
        "purpose": "paired cooperative movegen work-efficiency screen; diagnostic only, no strength claim",
        "status": "COMPLETE" if complete else "INCOMPLETE",
        "quality_gate_passed": quality,
        "trace_sha256": sha256(args.trace),
        "prior_sha256": sha256(args.prior),
        "m576_profile_sha256": sha256(args.profile),
        "selected_state_keys": chosen_order,
        "candidate_pool": "equity_score_union",
        "rollout_depth_ms_cap": CAP_MS,
        "total_decision_deadline_ms": TOTAL_MS,
        "reserve_ms": RESERVE_MS,
        "repeats_per_state": REPEATS,
        "completed_states": len(state_rows),
        "paired_decisions_per_condition": len(all_pairs),
        "errors": errors,
        "wall_seconds": time.perf_counter() - started_all,
        "all_actions_legal": bool(all_legal),
        "zero_overruns": bool(no_overrun),
        "max_decision_wall_ms": max_wall,
        "states_with_movegen_interruption": interrupted_states,
        "states_with_at_least_10pct_more_completed_trials": gains,
        "states_with_more_than_10pct_fewer_completed_trials": losses,
        "mechanism_supported": bool(quality and supported),
        "mechanism_falsified": bool(quality and falsified),
        "interpretation": (
            "quality gate failed" if not quality else
            "mechanism supported on this state set" if supported else
            "mechanism falsified on this state set" if falsified else
            "inconclusive; registered exposure or effect threshold not met"
        ),
        "states": state_rows,
    }
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "states"}, indent=2))
    return 0 if quality else 1


if __name__ == "__main__":
    raise SystemExit(main())
