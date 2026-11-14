"""Profile legal-play enumeration cost in the frozen M315 posterior states."""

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

from scrabble_engine import native_bridge
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.opponent_belief import update_rack_posterior
from scripts.m312_posterior_phase_audit import _prior_move, _view
from scripts.m310_candidate_audit import _with_zero_streaks
from scripts.m315_ex279_timing_gate import _seed


def _ranks(values):
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i + 1
        while j < len(order) and values[order[j]] == values[order[i]]:
            j += 1
        rank = (i + 1 + j) / 2
        for k in order[i:j]:
            ranks[k] = rank
        i = j
    return ranks


def _rho(x, y):
    a, b = _ranks(x), _ranks(y)
    ma, mb = statistics.mean(a), statistics.mean(b)
    num = sum((u-ma)*(v-mb) for u, v in zip(a, b))
    den = (sum((u-ma)**2 for u in a)*sum((v-mb)**2 for v in b))**0.5
    return num / den if den else 0.0


def _ci_and_p(x, y):
    observed = _rho(x, y)
    rng = random.Random(3252026)
    boot = []
    for _ in range(10000):
        ix = [rng.randrange(len(x)) for _ in x]
        boot.append(_rho([x[i] for i in ix], [y[i] for i in ix]))
    boot.sort()
    yperm = list(y)
    extreme = 0
    for _ in range(20000):
        rng.shuffle(yperm)
        extreme += abs(_rho(x, yperm)) >= abs(observed)
    return observed, [boot[250], boot[9749]], (extreme + 1) / 20001


def audit(trace: Path, output: Path, lexicon_path: str):
    games = defaultdict(list)
    for line in trace.open(encoding="utf-8"):
        row = json.loads(line)
        games[(int(row["seed"]), int(row["game_index"]))].append(row)
    lexicon = get_cached_lexicon(lexicon_path)
    selected = []
    for (seed, game), raw in sorted(games.items()):
        rows = _with_zero_streaks(sorted(raw, key=lambda r: int(r["turn_index"])))
        for i, row in enumerate(rows):
            if (row.get("agent_id") == "macondo-simming" and row.get("move_kind") == "play"
                    and i > 0 and rows[i-1].get("agent_id") == "search"
                    and i+1 < len(rows) and rows[i+1].get("agent_id") == "search"):
                selected.append((seed, game, row, rows[i-1], rows[i+1]))
                break

    original = native_bridge.native_softmax_action_probabilities
    results, errors = [], []
    started_all = time.perf_counter()
    for seed, game, reply, previous_row, current_row in selected:
        if time.perf_counter() - started_all > 1800:
            errors.append({"error": "1800-second total cap exceeded"})
            break
        calls = []

        def measured(*args, **kwargs):
            started = time.perf_counter()
            result = original(*args, **kwargs)
            elapsed = (time.perf_counter()-started)*1000.0
            replay = original(*args, **kwargs)
            if result != replay:
                raise RuntimeError("native probability/count replay mismatch")
            calls.append({"elapsed_ms": elapsed, "batch_size": len(result),
                          "legal_plays": [int(count) for _, count in result]})
            return result

        try:
            previous_view = _view(previous_row, lexicon)
            current_view = _view(current_row, lexicon)
            previous_move = _prior_move(previous_row, previous_view, lexicon)
            started = time.perf_counter()
            native_bridge.native_softmax_action_probabilities = measured
            posterior = update_rack_posterior(
                previous_view, previous_move, current_view,
                rng=random.Random(_seed(seed, game, int(reply["turn_index"]))),
                particle_budget=64, temperature=3.0, normalized_softmax=True,
                batch_normalized_softmax=True,
            )
            update_ms = (time.perf_counter()-started)*1000.0
            counts = [n for call in calls for n in call["legal_plays"]]
            board_tiles = sum(ch.isalpha() or ch == "?" for row in current_row["board_before"] for ch in row)
            results.append({
                "seed": seed, "game_index": game, "reply_turn_index": int(reply["turn_index"]),
                "bag_count": int(current_row["bag_count_before"]), "board_tiles": board_tiles,
                "updated": posterior.updated, "fallback_reason": posterior.fallback_reason,
                "ess": posterior.effective_sample_size, "update_wall_ms": update_ms,
                "native_call_count": len(calls), "native_likelihood_ms": sum(c["elapsed_ms"] for c in calls),
                "evaluated_worlds": sum(c["batch_size"] for c in calls),
                "total_legal_plays": sum(counts),
                "legal_plays_per_world_median": statistics.median(counts) if counts else 0,
                "legal_plays_per_world_p90": sorted(counts)[min(len(counts)-1, int(.9*len(counts)))] if counts else 0,
                "legal_plays_per_world_max": max(counts, default=0),
            })
        except Exception as exc:
            errors.append({"seed": seed, "game_index": game, "error": f"{type(exc).__name__}: {exc}"})
        finally:
            native_bridge.native_softmax_action_probabilities = original

    complete = len(results) == 20 and not errors and all(r["updated"] and not r["fallback_reason"] for r in results)
    rho, ci, p = _ci_and_p([r["total_legal_plays"] for r in results],
                           [r["native_likelihood_ms"] for r in results]) if len(results) == 20 else (None, None, None)
    report = {
        "schema_version": 1, "experiment_id": "M-325",
        "purpose": "Native legal-play cost mechanism diagnostic; no strength claim",
        "trace_path": str(trace), "trace_sha256": hashlib.sha256(trace.read_bytes()).hexdigest(),
        "selected_states": len(selected), "completed_states": len(results), "errors": errors,
        "complete": complete, "legal_play_total_vs_native_ms_spearman_rho": rho,
        "rho_state_bootstrap_95_ci": ci, "rho_permutation_p_two_sided": p,
        "mechanism_gate_passed": bool(complete and ci[0] > .20 and rho >= .60) if ci else False,
        "total_wall_seconds": time.perf_counter()-started_all, "states": results,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--turn-jsonl",type=Path,required=True)
    parser.add_argument("--output-json",type=Path,required=True)
    parser.add_argument("--lexicon",default=str(default_lexicon_path()))
    args=parser.parse_args()
    report=audit(args.turn_jsonl,args.output_json,args.lexicon)
    print(json.dumps({k:v for k,v in report.items() if k!="states"},indent=2))
    return 0 if report["complete"] else 1


if __name__=="__main__": raise SystemExit(main())
