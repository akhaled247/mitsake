"""M1140: current SearchStats replay on outcome-blind slow/ordinary views."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MITSAKE = ROOT / "mitsake"
EXP = Path(__file__).resolve().parent
FIX = EXP / "M1140_frozen_fixtures.json"
PROGRESS = EXP / "M1140_progress.jsonl"
OUT = EXP / "M1140_results.json"
sys.path.insert(0, str(MITSAKE))
sys.path.insert(0, str(EXP))
from scrabble_engine.agents import SearchAgent, rust_engine_enabled
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from M1127_static_exchange_opportunity_diagnostic import parse_view

SOURCE_PATHS = [
    MITSAKE / "scrabble_engine" / "agents.py",
    MITSAKE / "scrabble_engine" / "search_stats.py",
    MITSAKE / "scrabble_engine" / "moves.py",
    MITSAKE / "scrabble_engine" / "move_gen_context.py",
    MITSAKE / "scrabble_engine" / "native_bridge.py",
    MITSAKE / "scrabble_native" / "src" / "search.rs",
    MITSAKE / "scrabble_native" / "src" / "lib.rs",
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def public_hash(view: dict, action: dict) -> str:
    raw = json.dumps({"view": view, "action": action}, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def key(action: dict) -> tuple:
    return tuple(sorted((int(p["row"]), int(p["col"]), str(p["letter"]).upper(), bool(p["is_blank"]))
                        for p in action.get("placements", [])))


def collect_views(lexicon) -> list[dict]:
    observations = []
    for cluster in range(1, 41):
        path = EXP / f"M1126_depth2_cluster{cluster:02d}_game0.trace.jsonl"
        pending = None
        trace_index = 0
        for line in path.read_text(encoding="utf-8").splitlines():
            event = json.loads(line)
            if event.get("event") == "decision_start":
                pending = event
                continue
            if event.get("event") != "decision_complete" or pending is None:
                continue
            if event.get("engine") == "Mitsake" and event.get("action", {}).get("kind") == "play":
                raw, action = pending["view"], event["action"]
                view = parse_view(raw, lexicon)
                plays = generate_plays(view.board, view.rack, lexicon)
                if not any(move.placement_key() == key(action) for move in plays):
                    raise RuntimeError(f"historical recorded move illegal in cluster {cluster}")
                observations.append({"cluster": cluster, "trace_index": trace_index,
                                     "historical_wall_ms": float(event["wall_ms"]),
                                     "historical_root_count": len(plays), "view": raw, "action": action,
                                     "view_action_sha256": public_hash(raw, action)})
                trace_index += 1
            pending = None
    archived = [json.loads(line) for line in (EXP / "M1139_decisions.jsonl").read_text(encoding="utf-8").splitlines()]
    if len(archived) != len(observations):
        raise RuntimeError("M1140 alignment to M1139 audited rows failed")
    for i, (row, old) in enumerate(zip(observations, archived)):
        if (row["cluster"] != old["cluster"] or row["historical_wall_ms"] != old["wall_ms"] or
                row["historical_root_count"] != old["legal_play_count"]):
            raise RuntimeError(f"M1140 trace/M1139 row alignment failed at play index {i}")
    return observations


def freeze(lexicon) -> dict:
    if any(p.exists() for p in (FIX, PROGRESS, OUT)):
        raise RuntimeError("M1140 artifacts already exist; refusing overwrite")
    observations = collect_views(lexicon)
    if len(observations) != 482:
        raise RuntimeError(f"expected 482 legal-play rows aligned to M1139, found {len(observations)}")
    median_wall = statistics.median(r["historical_wall_ms"] for r in observations)
    ordered_slow = sorted(observations, key=lambda r: (-r["historical_wall_ms"], r["cluster"], r["trace_index"]))
    slow, used_clusters = [], set()
    for row in ordered_slow:
        if row["cluster"] not in used_clusters:
            slow.append(row)
            used_clusters.add(row["cluster"])
        if len(slow) == 8:
            break
    ordinary_by_cluster = {}
    for row in observations:
        if row["cluster"] in used_clusters:
            continue
        old = ordinary_by_cluster.get(row["cluster"])
        if old is None or (abs(row["historical_wall_ms"] - median_wall), row["trace_index"]) < (
            abs(old["historical_wall_ms"] - median_wall), old["trace_index"]
        ):
            ordinary_by_cluster[row["cluster"]] = row
    ordinary = [ordinary_by_cluster[c] for c in sorted(ordinary_by_cluster)[:8]]
    if len(slow) != 8 or len(ordinary) != 8:
        raise RuntimeError("M1140 could not freeze eight views per stratum")
    fixtures = [{"stratum": group, **row} for group, rows in (("historical_slow", slow), ("ordinary", ordinary)) for row in rows]
    return {"experiment": "M1140", "preflight": "PASS_BEFORE_PROFILE", "selection_median_historical_wall_ms": median_wall,
            "fixtures": fixtures}


def source_identity() -> dict:
    files = {str(path.relative_to(ROOT)): sha(path) for path in SOURCE_PATHS}
    binaries = []
    for folder in (MITSAKE / "scrabble_engine", MITSAKE / "scrabble_native"):
        if folder.exists():
            binaries.extend({"path": str(path.relative_to(ROOT)), "sha256": sha(path)}
                            for path in sorted(folder.glob("*.pyd")))
    return {"source_sha256": files, "native_binaries": binaries,
            "scrabble_engine_env": os.environ.get("SCRABBLE_ENGINE", "rust"),
            "rust_engine_enabled": rust_engine_enabled()}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("preflight", "execute"))
    args = parser.parse_args()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    if args.mode == "preflight":
        manifest = freeze(lexicon)
        FIX.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"preflight": manifest["preflight"], "count": len(manifest["fixtures"]),
                          "slow_wall_ms": [x["historical_wall_ms"] for x in manifest["fixtures"][:8]],
                          "ordinary_wall_ms": [x["historical_wall_ms"] for x in manifest["fixtures"][8:]]}, indent=2))
        return 0

    if not FIX.exists() or PROGRESS.exists() or OUT.exists():
        raise RuntimeError("execute requires frozen fixtures and absent progress/results")
    manifest = json.loads(FIX.read_text(encoding="utf-8"))
    if manifest.get("preflight") != "PASS_BEFORE_PROFILE" or len(manifest.get("fixtures", [])) != 16:
        raise RuntimeError("M1140 fixture manifest failed integrity check")
    identity_before = source_identity()
    start = time.perf_counter()
    PROGRESS.write_text("", encoding="utf-8")
    rows = []
    for index, fixture in enumerate(manifest["fixtures"]):
        view = parse_view(fixture["view"], lexicon)
        seed = int(fixture["view_action_sha256"][:16], 16)
        agent = SearchAgent(seed=seed, candidates=6, trials=4, rollout_depth=2,
                            rollout_depth_ms_cap=2000.0, exact_endgame=True,
                            exact_endgame_tile_threshold=6, candidate_pool="equity",
                            reject_score_sacrifice_override=True,
                            total_decision_deadline_ms=2000.0,
                            search_cooperative_movegen_deadline=True)
        cpu0, wall0 = time.process_time(), time.perf_counter()
        move = agent.choose(view)
        wall_ms = (time.perf_counter() - wall0) * 1000.0
        cpu_ms = (time.process_time() - cpu0) * 1000.0
        stats = agent.last_stats
        if stats is None:
            raise RuntimeError("SearchAgent returned no SearchStats")
        legal = generate_plays(view.board, view.rack, lexicon)
        move_legal = move.kind == "play" and any(x.placement_key() == move.placement_key() for x in legal)
        if not move_legal:
            raise RuntimeError("current SearchAgent returned an illegal/non-play action")
        row = {"index": index, "stratum": fixture["stratum"], "cluster": fixture["cluster"],
               "historical_wall_ms": fixture["historical_wall_ms"],
               "historical_root_count": fixture["historical_root_count"],
               "view_action_sha256": fixture["view_action_sha256"],
               "current_action_legal": move_legal,
               "current_action_matches_historical": move.placement_key() == key(fixture["action"]),
               "current_wall_ms": wall_ms, "process_cpu_ms": cpu_ms,
               "stats": stats.to_dict()}
        rows.append(row)
        with PROGRESS.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(row, separators=(",", ":")) + "\n")
            stream.flush()
        print(f"profile={index+1}/16 stratum={fixture['stratum']} current_ms={wall_ms:.1f} "
              f"cap={stats.depth2_cap_hit} trials={stats.trials} replies={stats.opponent_reply_generations} "
              f"counters={stats.our_counter_generations}", flush=True)
    identity_after = source_identity()
    if identity_before != identity_after:
        raise RuntimeError("source/native identity changed during M1140")
    summaries = {}
    for stratum in ("historical_slow", "ordinary"):
        group = [x for x in rows if x["stratum"] == stratum]
        summaries[stratum] = {
            "count": len(group), "median_current_wall_ms": statistics.median(x["current_wall_ms"] for x in group),
            "median_process_cpu_ms": statistics.median(x["process_cpu_ms"] for x in group),
            "cap_hit_count": sum(bool(x["stats"]["depth2_cap_hit"]) for x in group),
            "mean_full_trials": statistics.mean(x["stats"]["depth2_trials_full"] for x in group),
            "mean_fallback_trials": statistics.mean(x["stats"]["depth2_trials_fallback_depth1"] for x in group),
            "mean_opponent_reply_generations": statistics.mean(x["stats"]["opponent_reply_generations"] for x in group),
            "mean_counter_generations": statistics.mean(x["stats"]["our_counter_generations"] for x in group),
            "median_root_movegen_ms": statistics.median(x["stats"]["root_movegen_ms"] for x in group),
            "median_native_search_ms": statistics.median(x["stats"]["native_search_call_ms"] for x in group),
            "median_rollout_ms": statistics.median(x["stats"]["rollout_elapsed_ms"] for x in group),
            "legal_current_actions": sum(bool(x["current_action_legal"]) for x in group),
        }
    complete = len(rows) == 16 and all(len(x["stats"]) > 0 for x in rows)
    report = {"experiment": "M1140", "status": "COMPLETE_CURRENT_SOURCE_TELEMETRY" if complete else "INTEGRITY_STOP",
              "runtime_seconds": time.perf_counter() - start, "identity": identity_before,
              "config": {"candidates": 6, "trials": 4, "rollout_depth": 2,
                         "rollout_depth_ms_cap": 2000.0, "total_decision_deadline_ms": 2000.0,
                         "candidate_pool": "equity", "reply_eval": "max_score"},
              "strata": summaries, "profile_count": len(rows),
              "all_actions_legal": all(x["current_action_legal"] for x in rows),
              "all_calls_have_stats": complete, "profiles": rows,
              "limitations": ["current working-tree source/native build may differ from frozen M1126 build",
                              "historical wall values are deadline-censored; strata are outcome-blind",
                              "position telemetry is diagnostic, not a strength or performance claim"]}
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("runtime_seconds", "status", "strata")}, indent=2))
    return 0 if complete else 2


if __name__ == "__main__":
    raise SystemExit(main())
