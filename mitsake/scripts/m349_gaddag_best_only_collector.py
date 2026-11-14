"""Paired best-response study for trie vs best-only wide-GADDAG collection."""
from __future__ import annotations

import argparse
import ctypes
import json
import random
import statistics
import sys
import time
from ctypes import wintypes
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine import native_bridge
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.tiles import Tile
from scripts.m312_posterior_phase_audit import _view
from scripts.m333_adaptive_posterior import _eligible


class ProcessMemoryCounters(ctypes.Structure):
    _fields_ = [
        ("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
        ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
        ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t),
        ("PrivateUsage", ctypes.c_size_t),
    ]


def memory_usage():
    counters = ProcessMemoryCounters()
    counters.cb = ctypes.sizeof(counters)
    psapi = ctypes.WinDLL("Psapi.dll")
    kernel = ctypes.WinDLL("Kernel32.dll")
    kernel.GetCurrentProcess.restype = wintypes.HANDLE
    psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(ProcessMemoryCounters), wintypes.DWORD]
    psapi.GetProcessMemoryInfo.restype = wintypes.BOOL
    if not psapi.GetProcessMemoryInfo(kernel.GetCurrentProcess(), ctypes.byref(counters), counters.cb):
        raise ctypes.WinError()
    return {"working_set_bytes": counters.WorkingSetSize,
            "peak_working_set_bytes": counters.PeakWorkingSetSize,
            "private_bytes": counters.PrivateUsage,
            "peak_private_bytes": counters.PeakPagefileUsage}


def action_key(result):
    move = result.best
    if move is None:
        return None
    return (move.score, move.main_word, move.row, move.col, move.direction,
            tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements)))


def selected_states(trace: Path, lexicon):
    selected, seen = [], set()
    for seed, game, _reply, _previous, current in _eligible(trace):
        if game in seen:
            continue
        seen.add(game)
        selected.append((seed, game, current, _view(current, lexicon)))
        if len(selected) == 20:
            break
    return selected


def rack_cases(seed: int, game: int, state: dict, view):
    cases = [("recorded", view.rack)]
    pool = [token for token, count in sorted(view.unseen.items()) for _ in range(int(count))]
    if len(pool) < 4:
        raise ValueError("fewer than four unseen tiles for rack sampling")
    turn = int(state["turn_index"])
    for index in range(4):
        rng = random.Random(seed * 1_000_003 + game * 10_007 + turn * 101 + index)
        sampled = rng.sample(pool, 7)
        cases.append((f"sample{index}", tuple(Tile("?" if x == "?" else x, x == "?") for x in sampled)))
    return cases


def run_set(name: str, trace: Path, lexicon):
    states = selected_states(trace, lexicon)
    rows, errors = [], []
    for position, (seed, game, state, view) in enumerate(states):
        state_key = f"{seed}:{game}:{state['turn_index']}"
        for rack_name, rack in rack_cases(seed, game, state, view):
            key = f"{state_key}:{rack_name}"
            try:
                baseline = native_bridge.native_best_play
                treatment = native_bridge.native_best_play_gaddag_best_only
                first = (baseline, treatment) if (position + len(rack_name)) % 2 == 0 else (treatment, baseline)
                for fn in first:
                    fn(view.board, rack, lexicon)
                full_list_result = native_bridge.native_best_play_gaddag(view.board, rack, lexicon)
                baseline_check = baseline(view.board, rack, lexicon)
                full_list_action_match = action_key(full_list_result) == action_key(baseline_check)
                full_list_count_match = full_list_result.count == baseline_check.count
                base_times, gaddag_times, matches, count_matches = [], [], [], []
                for repeat in range(3):
                    order = (("trie", baseline), ("gaddag", treatment))
                    if (position + repeat + len(rack_name)) % 2:
                        order = order[::-1]
                    observed = {}
                    for mode, fn in order:
                        started = time.perf_counter()
                        result = fn(view.board, rack, lexicon)
                        elapsed = (time.perf_counter() - started) * 1000
                        observed[mode] = (result, elapsed)
                    base_result, base_ms = observed["trie"]
                    gaddag_result, gaddag_ms = observed["gaddag"]
                    base_times.append(base_ms)
                    gaddag_times.append(gaddag_ms)
                    matches.append(action_key(base_result) == action_key(gaddag_result))
                    count_matches.append(base_result.count == gaddag_result.count)
                base_med = statistics.median(base_times)
                gaddag_med = statistics.median(gaddag_times)
                rows.append({"key": key, "state_key": state_key, "rack_case": rack_name,
                             "trie_times_ms": base_times, "gaddag_times_ms": gaddag_times,
                             "trie_median_ms": base_med, "gaddag_median_ms": gaddag_med,
                             "speedup_fraction": (base_med - gaddag_med) / base_med if base_med else 0,
                             "exact_action_parity": all(matches) and full_list_action_match,
                             "legal_count_parity": all(count_matches) and full_list_count_match,
                             "best_only_vs_full_list_action_parity": full_list_action_match,
                             "best_only_vs_full_list_count_parity": full_list_count_match})
            except Exception as exc:
                errors.append({"key": key, "error": f"{type(exc).__name__}: {exc}"})
        if (position + 1) % 5 == 0:
            print(f"{name}: positions {position + 1}/20", flush=True)
    return {"name": name, "trace": str(trace), "selected_positions": len(states),
            "completed_cases": len(rows), "errors": errors, "rows": rows}


def p90(values):
    values = sorted(values)
    return values[min(len(values) - 1, int(.9 * len(values)))] if values else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dev-trace", type=Path, required=True)
    parser.add_argument("--heldout-trace", type=Path, required=True)
    parser.add_argument("--m348-reference", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    args = parser.parse_args()
    m348 = json.loads(args.m348_reference.read_text(encoding="utf-8"))
    if not m348.get("correctness_gate_passed") or m348["development"].get("completed_cases") != 100 or m348["heldout"].get("completed_cases") != 100:
        raise SystemExit("M-348 reference is incomplete or failed correctness")
    lexicon = get_cached_lexicon(args.lexicon)
    started = time.perf_counter()
    native_bridge._ensure_trie(lexicon)
    trie_build_seconds = time.perf_counter() - started
    started = time.perf_counter()
    native_bridge._ensure_gaddag(lexicon)
    gaddag_build_seconds = time.perf_counter() - started
    memory_after_build = memory_usage()
    dev = run_set("development", args.dev_trace, lexicon)
    held = run_set("heldout", args.heldout_trace, lexicon)
    for group in (dev, held):
        group["median_trie_ms"] = statistics.median(r["trie_median_ms"] for r in group["rows"])
        group["median_gaddag_ms"] = statistics.median(r["gaddag_median_ms"] for r in group["rows"])
        group["median_speedup_fraction"] = statistics.median(r["speedup_fraction"] for r in group["rows"])
        group["p90_trie_ms"] = p90([r["trie_median_ms"] for r in group["rows"]])
        group["p90_gaddag_ms"] = p90([r["gaddag_median_ms"] for r in group["rows"]])
        group["all_exact_action_parity"] = len(group["rows"]) == 100 and not group["errors"] and all(r["exact_action_parity"] for r in group["rows"])
        group["all_legal_count_parity"] = len(group["rows"]) == 100 and not group["errors"] and all(r["legal_count_parity"] for r in group["rows"])
        group["speed_gate_passed"] = group["median_speedup_fraction"] >= .10 and group["p90_gaddag_ms"] <= group["p90_trie_ms"]
    result = {"schema_version": 1, "experiment_id": "M-349",
              "purpose": "best-only wide-GADDAG collector parity and latency; no strength claim",
              "overall_wall_seconds": time.perf_counter() - started,
              "trie_build_seconds": trie_build_seconds, "gaddag_build_seconds": gaddag_build_seconds,
              "process_memory_after_index_build": memory_after_build,
              "development": dev, "heldout": held}
    result["correctness_gate_passed"] = all(g["all_exact_action_parity"] and g["all_legal_count_parity"] for g in (dev, held))
    result["quality_gate_passed"] = result["correctness_gate_passed"]
    result["performance_gate_passed"] = all(g["speed_gate_passed"] for g in (dev, held))
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k not in ("development", "heldout")}, indent=2))
    for group in (dev, held):
        print(json.dumps({k: v for k, v in group.items() if k not in ("rows", "errors")}, indent=2))
    return 0 if result["correctness_gate_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
