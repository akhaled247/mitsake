"""Check whether the cooperative cap can truncate the native root move list (M580)."""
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

from scrabble_engine.agents import SearchAgent
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scripts.m312_posterior_phase_audit import _view
from scripts.m333_adaptive_posterior import _eligible

TRACE = REPO / "ai-vault-scrabble/AI_Vault/experiments/traces/M-335_local_softmax_states_333040.jsonl"
PRIOR = REPO / "ai-vault-scrabble/AI_Vault/experiments/M-341_post_reply_substage.json"
PROFILE = REPO / "ai-vault-scrabble/AI_Vault/experiments/M-576_capped_native_stage_attribution.json"
NATIVE_CAP_MS = 1.0
TOTAL_MS = 6000.0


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


def run(view, state_seed: int, cooperative: bool, legal_keys: set[tuple]) -> dict:
    agent = SearchAgent(
        seed=state_seed,
        candidates=12,
        trials=8,
        rollout_depth=2,
        rollout_depth_ms_cap=NATIVE_CAP_MS,
        total_decision_deadline_ms=TOTAL_MS,
        search_decision_deadline_reserve_ms=0,
        candidate_pool="equity_score_union",
        search_cooperative_movegen_deadline=cooperative,
    )
    agent.diagnostic_depth2_stage_timing = False
    started = time.perf_counter()
    move = agent.choose(view)
    wall_ms = (time.perf_counter() - started) * 1000.0
    stats = agent.last_stats
    return {
        "wall_ms": wall_ms,
        "root_move_count": int(stats.root_legal_moves),
        "movegen_interrupted": bool(stats.movegen_deadline_interrupted),
        "cap_hit": bool(stats.depth2_cap_hit),
        "completed_trials": int(stats.depth2_trials_full),
        "action": action_key(move),
        "action_legal": action_key(move) in legal_keys or (move.kind == "pass" and not legal_keys),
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
    prior = json.loads(args.prior.read_text(encoding="utf-8"))
    keys = list(profile["selected_state_keys"])
    order = [str(row["key"]) for row in sorted(
        prior["states"], key=lambda row: float(row["median_response_ms"]), reverse=True
    )[:8]]
    if profile["status"] != "COMPLETE" or len(keys) != 8 or set(keys) != set(order):
        raise RuntimeError("frozen M576 state selection is unavailable or inconsistent")

    states = {}
    for seed, game, _reply, _previous, current in _eligible(args.trace):
        key = f'{seed}:{game}:{current["turn_index"]}'
        if key in keys:
            states[key] = (int(seed), current)
    if set(states) != set(keys):
        raise RuntimeError("one or more frozen M576 states are missing from the trace")

    lexicon = get_cached_lexicon(args.lexicon)
    rows = []
    for index, key in enumerate(order):
        seed, state = states[key]
        view = _view(state, lexicon)
        legal_keys = {action_key(move) for move in generate_plays(view.board, view.rack, lexicon)}
        arms = (False, True) if index % 2 == 0 else (True, False)
        observed = {}
        for enabled in arms:
            label = "on" if enabled else "off"
            run(view, seed + 909090, enabled, legal_keys)  # warmup excluded
            observed[label] = run(view, seed + 909090, enabled, legal_keys)
        rows.append({
            "key": key,
            "exact_root_move_count": len(legal_keys),
            "off": observed["off"],
            "on": observed["on"],
            "control_count_matches_exact": observed["off"]["root_move_count"] == len(legal_keys),
            "treatment_count_matches_exact": observed["on"]["root_move_count"] == len(legal_keys),
            "treatment_missing_root_moves": len(legal_keys) - observed["on"]["root_move_count"],
        })
        print(f"state {len(rows)}/8 {key}: exact={len(legal_keys)} off={observed['off']['root_move_count']} on={observed['on']['root_move_count']} interrupted={observed['on']['movegen_interrupted']}", flush=True)

    complete = len(rows) == 8
    quality = complete and all(row["control_count_matches_exact"] and row["off"]["action_legal"] and row["on"]["action_legal"] for row in rows)
    partial = [row for row in rows if row["on"]["movegen_interrupted"] and not row["treatment_count_matches_exact"]]
    result = {
        "schema_version": 1,
        "experiment_id": "M-580",
        "purpose": "cooperative deadline root completeness diagnostic; no strength claim",
        "status": "COMPLETE" if complete else "INCOMPLETE",
        "quality_gate_passed": bool(quality),
        "trace_sha256": sha256(args.trace),
        "prior_sha256": sha256(args.prior),
        "m576_profile_sha256": sha256(args.profile),
        "state_order": order,
        "native_cap_ms": NATIVE_CAP_MS,
        "total_decision_deadline_ms": TOTAL_MS,
        "root_generation_included_in_native_cap": False,
        "completed_states": len(rows),
        "all_control_root_counts_match_exact": bool(complete and all(row["control_count_matches_exact"] for row in rows)),
        "all_returned_actions_legal": bool(complete and all(row["off"]["action_legal"] and row["on"]["action_legal"] for row in rows)),
        "treatment_interrupted_states": sum(row["on"]["movegen_interrupted"] for row in rows),
        "treatment_partial_root_states": len(partial),
        "partial_root_mechanism_demonstrated": bool(quality and partial),
        "states": rows,
    }
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "states"}, indent=2))
    return 0 if quality else 1


if __name__ == "__main__":
    raise SystemExit(main())
