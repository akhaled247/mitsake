"""Held-out check for cooperative deadline empty-root fallbacks (M581)."""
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
from scrabble_engine.moves import generate_exchanges, generate_plays
from scripts.m312_posterior_phase_audit import _view
from scripts.m333_adaptive_posterior import _eligible

TRACE = REPO / "ai-vault-scrabble/AI_Vault/experiments/traces/M-335_local_softmax_states_333040.jsonl"
PROFILE = REPO / "ai-vault-scrabble/AI_Vault/experiments/M-576_capped_native_stage_attribution.json"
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
        "native_search_call_ms": float(stats.native_search_call_ms),
        "root_movegen_ms": float(stats.root_movegen_ms),
        "movegen_interrupted": bool(stats.movegen_deadline_interrupted),
        "cap_hit": bool(stats.depth2_cap_hit),
        "completed_trials": int(stats.depth2_trials_full),
        "decision_overrun_ms": float(stats.decision_deadline_overrun_ms),
        "action": action_key(move),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--trace", type=Path, default=TRACE)
    parser.add_argument("--profile", type=Path, default=PROFILE)
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    args = parser.parse_args()

    profile = json.loads(args.profile.read_text(encoding="utf-8"))
    if profile.get("status") != "COMPLETE":
        raise RuntimeError("M576 state exclusion source is not complete")
    excluded = set(profile["selected_state_keys"])
    lexicon = get_cached_lexicon(args.lexicon)
    states = []
    for seed, game, _reply, _previous, raw in _eligible(args.trace):
        key = f'{seed}:{game}:{raw["turn_index"]}'
        if key in excluded:
            continue
        view = _view(raw, lexicon)
        legal_plays = generate_plays(view.board, view.rack, lexicon)
        states.append({"key": key, "seed": int(seed), "raw": raw, "view": view, "legal_plays": legal_plays})
    states.sort(key=lambda row: (-len(row["legal_plays"]), row["key"]))
    selected = states[:8]
    if len(selected) != 8 or any(not row["legal_plays"] for row in selected):
        raise RuntimeError("not enough held-out states with legal root plays")

    rows = []
    for index, row in enumerate(selected):
        view = row["view"]
        legal_play_keys = {action_key(move) for move in row["legal_plays"]}
        legal_exchange_keys = {
            action_key(move) for move in generate_exchanges(view.rack, view.bag_count)
        }
        arm_order = (False, True) if index % 2 == 0 else (True, False)
        observed = {}
        for enabled in arm_order:
            label = "on" if enabled else "off"
            run(view, row["seed"] + 909090, enabled)  # warmup excluded
            measured = run(view, row["seed"] + 909090, enabled)
            measured["action_legal"] = (
                measured["action"] in legal_play_keys
                or measured["action"] in legal_exchange_keys
                or measured["action"][0] == "pass"
            )
            measured["fallback_with_legal_plays"] = (
                measured["action"][0] in ("exchange", "pass")
                and bool(row["legal_plays"])
            )
            observed[label] = measured
        rows.append({
            "key": row["key"],
            "exact_legal_play_count": len(row["legal_plays"]),
            "bag_count": int(view.bag_count),
            "off": observed["off"],
            "on": observed["on"],
        })
        print(f"state {len(rows)}/8 {row['key']}: plays={len(row['legal_plays'])} off={observed['off']['action'][0]} on={observed['on']['action'][0]} interrupted={observed['on']['movegen_interrupted']}", flush=True)

    quality = (
        len(rows) == 8
        and all(row["off"]["action"][0] == "play" and row["off"]["action_legal"] for row in rows)
        and all(row[arm]["action_legal"] for row in rows for arm in ("off", "on"))
    )
    events = [row for row in rows if row["on"]["movegen_interrupted"] and row["on"]["fallback_with_legal_plays"]]
    result = {
        "schema_version": 1,
        "experiment_id": "M-581",
        "purpose": "held-out cooperative deadline fallback diagnostic; no strength claim",
        "status": "COMPLETE" if len(rows) == 8 else "INCOMPLETE",
        "quality_gate_passed": bool(quality),
        "trace_sha256": sha256(args.trace),
        "m576_profile_sha256": sha256(args.profile),
        "selected_states": [{"key": row["key"], "exact_legal_play_count": len(row["legal_plays"])} for row in selected],
        "native_cap_ms": CAP_MS,
        "total_decision_deadline_ms": TOTAL_MS,
        "cooperative_fallback_events": len(events),
        "interrupted_treatment_states": sum(row["on"]["movegen_interrupted"] for row in rows),
        "control_play_choices": sum(row["off"]["action"][0] == "play" for row in rows),
        "all_actions_legal": all(row[arm]["action_legal"] for row in rows for arm in ("off", "on")),
        "events": [row["key"] for row in events],
        "states": rows,
    }
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "states"}, indent=2))
    return 0 if quality else 1


if __name__ == "__main__":
    raise SystemExit(main())
