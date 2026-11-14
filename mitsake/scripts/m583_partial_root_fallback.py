"""Verify root-specific interruption and complete-list fallback (M583)."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent, _rank_search_candidates
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_exchanges, generate_plays
from scripts.m312_posterior_phase_audit import _view
from scripts.m333_adaptive_posterior import _eligible

TRACE = REPO / "ai-vault-scrabble/AI_Vault/experiments/traces/M-335_local_softmax_states_333040.jsonl"
BASELINE = REPO / "ai-vault-scrabble/AI_Vault/experiments/M-581_cooperative_empty_root_fallback.json"
PROFILE = REPO / "ai-vault-scrabble/AI_Vault/experiments/M-576_capped_native_stage_attribution.json"
CONDITIONS = (("stress", 1.0, 6000.0, 0.0), ("live", 1200.0, 1200.0, 300.0))


def action_key(move):
    return (
        move.kind,
        tuple(move.exchange),
        tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements)),
        move.score,
        move.main_word,
        tuple(move.words),
    )


def json_action_key(value):
    return (value[0], tuple(value[1]), tuple(tuple(item) for item in value[2]), value[3], value[4], tuple(value[5]))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(view, seed: int, cooperative: bool, cap_ms: float, total_ms: float, reserve_ms: float) -> dict:
    agent = SearchAgent(
        seed=seed,
        candidates=12,
        trials=8,
        rollout_depth=2,
        rollout_depth_ms_cap=cap_ms,
        total_decision_deadline_ms=total_ms,
        search_decision_deadline_reserve_ms=reserve_ms,
        candidate_pool="equity_score_union",
        consider_exchanges=False,
        search_cooperative_movegen_deadline=cooperative,
    )
    started = time.perf_counter()
    move = agent.choose(view)
    stats = agent.last_stats
    return {
        "wall_ms": (time.perf_counter() - started) * 1000.0,
        "native_call_ms": float(stats.native_search_call_ms),
        "root_movegen_ms": float(stats.root_movegen_ms),
        "root_movegen_interrupted": bool(stats.root_movegen_interrupted),
        "movegen_interrupted": bool(stats.movegen_deadline_interrupted),
        "root_legal_moves_stat": int(stats.root_legal_moves),
        "cap_hit": bool(stats.depth2_cap_hit),
        "action": action_key(move),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--trace", type=Path, default=TRACE)
    parser.add_argument("--baseline", type=Path, default=BASELINE)
    parser.add_argument("--profile", type=Path, default=PROFILE)
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    args = parser.parse_args()

    baseline = json.loads(args.baseline.read_text(encoding="utf-8"))
    profile = json.loads(args.profile.read_text(encoding="utf-8"))
    if not baseline.get("quality_gate_passed") or len(baseline.get("states", [])) != 8:
        raise RuntimeError("M581 baseline must pass its frozen integrity gate")
    baseline_rows = {row["key"]: row for row in baseline["states"]}
    excluded = set(profile["selected_state_keys"])
    lexicon = get_cached_lexicon(args.lexicon)
    states = {}
    for seed, game, _reply, _previous, raw in _eligible(args.trace):
        key = f'{seed}:{game}:{raw["turn_index"]}'
        if key in baseline_rows:
            states[key] = (int(seed), raw)
    if set(states) != set(baseline_rows) or excluded.intersection(states):
        raise RuntimeError("M581 states do not match the frozen held-out cohort")

    rows = []
    all_pairs = []
    for state_index, base in enumerate(baseline["states"]):
        key = base["key"]
        seed, raw = states[key]
        view = _view(raw, lexicon)
        legal_plays = generate_plays(view.board, view.rack, lexicon)
        legal_play_keys = {action_key(move) for move in legal_plays}
        legal_exchange_keys = {action_key(move) for move in generate_exchanges(view.rack, view.bag_count)}
        static_top = action_key(_rank_search_candidates(
            legal_plays, view, candidates=12, candidate_pool="equity_score_union"
        )[0])
        condition_rows = {}
        for condition_index, (condition, cap_ms, total_ms, reserve_ms) in enumerate(CONDITIONS):
            arm_rows = {}
            order = (False, True) if (state_index + condition_index) % 2 == 0 else (True, False)
            for enabled in order:
                label = "on" if enabled else "off"
                run(view, seed + 909090, enabled, cap_ms, total_ms, reserve_ms)  # warmup excluded
                measured = run(view, seed + 909090, enabled, cap_ms, total_ms, reserve_ms)
                measured["action_legal"] = (
                    measured["action"] in legal_play_keys
                    or measured["action"] in legal_exchange_keys
                    or measured["action"][0] == "pass"
                )
                measured["static_top_match"] = measured["action"] == static_top
                measured["root_fallback_applied"] = (
                    measured["root_movegen_interrupted"]
                    and measured["root_legal_moves_stat"] == len(legal_plays)
                )
                arm_rows[label] = measured
                all_pairs.append((condition, label, measured))
            condition_rows[condition] = {
                "cap_ms": cap_ms,
                "total_ms": total_ms,
                "reserve_ms": reserve_ms,
                "static_top": static_top,
                "off": arm_rows["off"],
                "on": arm_rows["on"],
            }
        rows.append({
            "key": key,
            "exact_legal_play_count": len(legal_plays),
            "frozen_m581_control_action": base["off"]["action"],
            "stress": condition_rows["stress"],
            "live": condition_rows["live"],
            "stress_control_matches_m581": json_action_key(base["off"]["action"]) == condition_rows["stress"]["off"]["action"],
        })
        print(
            f"state {len(rows)}/8 {key}: stress-root-int={condition_rows['stress']['on']['root_movegen_interrupted']} "
            f"stress-top={condition_rows['stress']['on']['static_top_match']} "
            f"live-root-int={condition_rows['live']['on']['root_movegen_interrupted']} "
            f"live-any-int={condition_rows['live']['on']['movegen_interrupted']}",
            flush=True,
        )

    all_legal = len(rows) == 8 and all(
        row[condition][arm]["action_legal"]
        for row in rows for condition in ("stress", "live") for arm in ("off", "on")
    )
    controls_match = len(rows) == 8 and all(row["stress_control_matches_m581"] for row in rows)
    stress_recovery = len(rows) == 8 and all(
        (not row["stress"]["on"]["root_movegen_interrupted"])
        or (row["stress"]["on"]["root_fallback_applied"] and row["stress"]["on"]["static_top_match"])
        for row in rows
    )
    live_gate = len(rows) == 8 and all(
        row["live"][arm]["wall_ms"] <= 1200.0
        and (
            not row["live"][arm]["root_movegen_interrupted"]
            or (row["live"][arm]["root_fallback_applied"] and row["live"][arm]["static_top_match"])
        )
        for row in rows for arm in ("off", "on")
    )
    aggregate_isolated = len(rows) == 8 and all(
        row["live"]["on"]["root_movegen_interrupted"]
        or not row["live"]["on"]["root_fallback_applied"]
        for row in rows
    )
    result = {
        "schema_version": 1,
        "experiment_id": "M-583",
        "purpose": "root-specific cooperative interruption fallback screen; no strength claim",
        "status": "COMPLETE" if len(rows) == 8 else "INCOMPLETE",
        "trace_sha256": sha256(args.trace),
        "m581_baseline_sha256": sha256(args.baseline),
        "m576_profile_sha256": sha256(args.profile),
        "all_actions_legal": bool(all_legal),
        "stress_controls_match_m581": bool(controls_match),
        "stress_root_interruptions": sum(row["stress"]["on"]["root_movegen_interrupted"] for row in rows),
        "stress_all_interrupted_roots_recovered_to_static_top": bool(stress_recovery),
        "live_root_interruptions": sum(row["live"]["on"]["root_movegen_interrupted"] for row in rows),
        "live_aggregate_only_interruptions": sum(row["live"]["on"]["movegen_interrupted"] and not row["live"]["on"]["root_movegen_interrupted"] for row in rows),
        "live_timing_and_fallback_gate": bool(live_gate),
        "root_stage_isolated_from_aggregate_reply_interruptions": bool(aggregate_isolated),
        "quality_gate_passed": bool(all_legal and controls_match and stress_recovery and live_gate and aggregate_isolated),
        "maximum_live_decision_ms": max(row["live"][arm]["wall_ms"] for row in rows for arm in ("off", "on")),
        "states": rows,
    }
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "states"}, indent=2))
    return 0 if result["quality_gate_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
