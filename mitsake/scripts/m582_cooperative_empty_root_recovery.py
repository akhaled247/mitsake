"""Verify exact legal-play recovery after cooperative native root cutoff (M582)."""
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
PROFILE = REPO / "ai-vault-scrabble/AI_Vault/experiments/M-576_capped_native_stage_attribution.json"
BASELINE = REPO / "ai-vault-scrabble/AI_Vault/experiments/M-581_cooperative_empty_root_fallback.json"
CAP_MS = 1.0
TOTAL_MS = 6000.0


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


def run(view, seed: int, cooperative: bool) -> dict:
    agent = SearchAgent(
        seed=seed,
        candidates=12,
        trials=8,
        rollout_depth=2,
        rollout_depth_ms_cap=CAP_MS,
        total_decision_deadline_ms=TOTAL_MS,
        search_decision_deadline_reserve_ms=0,
        candidate_pool="equity_score_union",
        consider_exchanges=False,
        search_cooperative_movegen_deadline=cooperative,
    )
    started = time.perf_counter()
    move = agent.choose(view)
    stats = agent.last_stats
    return {
        "wall_ms": (time.perf_counter() - started) * 1000.0,
        "root_movegen_ms": float(stats.root_movegen_ms),
        "movegen_interrupted": bool(stats.movegen_deadline_interrupted),
        "root_legal_moves_stat": int(stats.root_legal_moves),
        "cap_hit": bool(stats.depth2_cap_hit),
        "action": action_key(move),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--trace", type=Path, default=TRACE)
    parser.add_argument("--profile", type=Path, default=PROFILE)
    parser.add_argument("--baseline", type=Path, default=BASELINE)
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    args = parser.parse_args()

    baseline = json.loads(args.baseline.read_text(encoding="utf-8"))
    if not baseline.get("quality_gate_passed") or baseline.get("experiment_id") != "M-581":
        raise RuntimeError("M581 baseline failed its registered integrity gate")
    expected = {row["key"]: row for row in baseline["states"]}
    profile = json.loads(args.profile.read_text(encoding="utf-8"))
    excluded = set(profile["selected_state_keys"])
    lexicon = get_cached_lexicon(args.lexicon)
    states = {}
    for seed, game, _reply, _previous, raw in _eligible(args.trace):
        key = f'{seed}:{game}:{raw["turn_index"]}'
        if key in expected:
            states[key] = (int(seed), raw)
    if set(states) != set(expected) or excluded.intersection(expected):
        raise RuntimeError("M581 held-out states do not match the frozen source cohort")

    rows = []
    for index, base_row in enumerate(baseline["states"]):
        key = base_row["key"]
        seed, raw = states[key]
        view = _view(raw, lexicon)
        legal_plays = generate_plays(view.board, view.rack, lexicon)
        legal_keys = {action_key(move) for move in legal_plays}
        exchange_keys = {action_key(move) for move in generate_exchanges(view.rack, view.bag_count)}
        exact_ranked = _rank_search_candidates(
            legal_plays,
            view,
            candidates=12,
            candidate_pool="equity_score_union",
        )
        exact_top = action_key(exact_ranked[0])
        order = (False, True) if index % 2 == 0 else (True, False)
        observed = {}
        for enabled in order:
            label = "on" if enabled else "off"
            run(view, seed + 909090, enabled)  # warmup excluded
            measured = run(view, seed + 909090, enabled)
            action = measured["action"]
            measured["action_legal"] = action in legal_keys or action in exchange_keys or action[0] == "pass"
            measured["fallback_with_legal_plays"] = action[0] in ("exchange", "pass") and bool(legal_plays)
            observed[label] = measured
        rows.append({
            "key": key,
            "exact_legal_play_count": len(legal_plays),
            "expected_from_m581": base_row,
            "expected_static_equity_top": exact_top,
            "off": observed["off"],
            "on": observed["on"],
            "control_matches_m581": json_action_key(base_row["off"]["action"]) == observed["off"]["action"],
            "previous_treatment_was_fallback": bool(base_row["on"]["fallback_with_legal_plays"]),
            "recovered_to_static_top": (
                not base_row["on"]["fallback_with_legal_plays"]
                or observed["on"]["action"] == exact_top
            ),
        })
        print(f"state {len(rows)}/8 {key}: prior fallback={base_row['on']['fallback_with_legal_plays']} new={observed['on']['action'][0]} exact-top={observed['on']['action']==exact_top}", flush=True)

    all_legal = len(rows) == 8 and all(row[arm]["action_legal"] for row in rows for arm in ("off", "on"))
    controls_match = len(rows) == 8 and all(row["control_matches_m581"] for row in rows)
    recovery = len(rows) == 8 and all(row["recovered_to_static_top"] for row in rows)
    no_fallback = len(rows) == 8 and all(not row["on"]["fallback_with_legal_plays"] for row in rows)
    max_wall = max(row[arm]["wall_ms"] for row in rows for arm in ("off", "on")) if rows else None
    within_deadline = len(rows) == 8 and max_wall <= TOTAL_MS
    result = {
        "schema_version": 1,
        "experiment_id": "M-582",
        "purpose": "opt-in recovery from cooperative empty-root cutoff; no strength claim",
        "status": "COMPLETE" if len(rows) == 8 else "INCOMPLETE",
        "trace_sha256": sha256(args.trace),
        "m576_profile_sha256": sha256(args.profile),
        "m581_baseline_sha256": sha256(args.baseline),
        "implementation": "on cooperative interruption plus native None, regenerate legal Python plays and rank with the existing equity-score union ranker",
        "cooperative_empty_root_fallbacks_in_baseline": sum(row["previous_treatment_was_fallback"] for row in rows),
        "all_actions_legal": bool(all_legal),
        "controls_match_m581": bool(controls_match),
        "every_prior_fallback_recovers_static_top": bool(recovery),
        "zero_treatment_fallbacks_with_legal_plays": bool(no_fallback),
        "max_decision_ms": max_wall,
        "all_decisions_within_6000ms": bool(within_deadline),
        "quality_gate_passed": bool(all_legal and controls_match and recovery and no_fallback and within_deadline),
        "states": rows,
    }
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "states"}, indent=2))
    return 0 if result["quality_gate_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
