"""M1141: paired cold/warm current-source decision replay in fresh processes."""
from __future__ import annotations

import hashlib
import json
import os
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MITSAKE = ROOT / "mitsake"
EXP = Path(__file__).resolve().parent
FIX = EXP / "M1141_frozen_fixtures.json"
PROGRESS = EXP / "M1141_progress.jsonl"
OUT = EXP / "M1141_results.json"
sys.path.insert(0, str(MITSAKE))
sys.path.insert(0, str(EXP))

SOURCE_PATHS = [MITSAKE / "scrabble_engine" / name for name in
                ("agents.py", "search_stats.py", "moves.py", "move_gen_context.py", "native_bridge.py", "klv2_reader.py")]
SOURCE_PATHS += [MITSAKE / "scrabble_native" / "src" / name for name in ("search.rs", "lib.rs")]
PANEL = {"candidates": 6, "trials": 4, "rollout_depth": 2,
         "rollout_depth_ms_cap": 2000.0, "total_decision_deadline_ms": 2000.0,
         "candidate_pool": "equity", "exact_endgame": True,
         "exact_endgame_tile_threshold": 6, "reject_score_sacrifice_override": True,
         "search_cooperative_movegen_deadline": True}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_identity() -> dict:
    return {str(p.relative_to(ROOT)): sha(p) for p in SOURCE_PATHS}


def key(move) -> tuple:
    return (move.kind, move.placement_key(), move.exchange)


def worker(fixture: dict) -> dict:
    from scrabble_engine.agents import SearchAgent
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.moves import generate_plays
    from M1127_static_exchange_opportunity_diagnostic import parse_view

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    view = parse_view(fixture["view"], lexicon)
    seed = int(fixture["view_action_sha256"][:16], 16)
    records = []
    first_move_key = None
    for label in ("cold", "warm"):
        agent = SearchAgent(seed=seed, **PANEL)
        cpu0, wall0 = time.process_time(), time.perf_counter()
        move = agent.choose(view)
        wall_ms = (time.perf_counter() - wall0) * 1000.0
        cpu_ms = (time.process_time() - cpu0) * 1000.0
        stats = agent.last_stats
        if stats is None:
            raise RuntimeError("SearchAgent returned no SearchStats")
        legal = move.kind == "play" and any(m.placement_key() == move.placement_key()
                                             for m in generate_plays(view.board, view.rack, lexicon))
        if not legal:
            raise RuntimeError("SearchAgent returned an illegal action")
        if label == "cold":
            first_move_key = key(move)
        records.append({"label": label, "wall_ms": wall_ms, "process_cpu_ms": cpu_ms,
                        "action_key": repr(key(move)), "action_legal": legal,
                        "same_action_as_cold": key(move) == first_move_key,
                        "stats": stats.to_dict()})
    import importlib
    native = importlib.import_module("scrabble_native.scrabble_native")
    native_path = Path(native.__file__).resolve()
    return {"records": records, "native_binary_path": str(native_path), "native_binary_sha256": sha(native_path)}


def percentile(values: list[float], q: float) -> float:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(q * len(ordered)))]


def main() -> int:
    if len(sys.argv) == 3 and sys.argv[1] == "worker":
        fixture = json.loads(sys.stdin.read())
        print(json.dumps(worker(fixture), separators=(",", ":")))
        return 0
    if len(sys.argv) != 2 or sys.argv[1] not in ("preflight", "execute"):
        raise SystemExit("usage: M1141_cold_warm_first_decision.py preflight|execute")
    mode = sys.argv[1]
    if mode == "preflight":
        if any(p.exists() for p in (FIX, PROGRESS, OUT)):
            raise RuntimeError("M1141 artifacts already exist; refusing overwrite")
        m1140 = json.loads((EXP / "M1140_frozen_fixtures.json").read_text(encoding="utf-8"))
        slow = [r for r in m1140["fixtures"] if r["stratum"] == "historical_slow"]
        if len(slow) != 8:
            raise RuntimeError("M1141 requires eight frozen historical-slow positions")
        manifest = {"experiment": "M1141", "preflight": "PASS_BEFORE_REPLICATION",
                    "config": PANEL, "source_sha256": source_identity(), "fixtures": slow}
        FIX.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"preflight": manifest["preflight"], "pairs": len(slow),
                          "clusters": [r["cluster"] for r in slow]}, indent=2))
        return 0

    if not FIX.exists() or PROGRESS.exists() or OUT.exists():
        raise RuntimeError("execute requires frozen fixtures and absent result files")
    manifest = json.loads(FIX.read_text(encoding="utf-8"))
    if manifest.get("preflight") != "PASS_BEFORE_REPLICATION" or len(manifest.get("fixtures", [])) != 8:
        raise RuntimeError("M1141 frozen manifest integrity failure")
    before = source_identity()
    if before != manifest["source_sha256"]:
        raise RuntimeError("M1141 source changed since freeze")
    PROGRESS.write_text("", encoding="utf-8")
    rows = []
    for index, fixture in enumerate(manifest["fixtures"]):
        start = time.perf_counter()
        child = subprocess.run([sys.executable, str(Path(__file__).resolve()), "worker", "1"],
                               input=json.dumps(fixture), capture_output=True, text=True,
                               encoding="utf-8", cwd=ROOT, timeout=90, env=os.environ.copy())
        subprocess_wall_ms = (time.perf_counter() - start) * 1000.0
        if child.returncode != 0:
            raise RuntimeError(f"M1141 child failed at pair {index}: {child.stderr[-2000:]}")
        payload = json.loads(child.stdout.strip().splitlines()[-1])
        cold, warm = payload["records"]
        if not all(record["action_legal"] and record["stats"] for record in (cold, warm)):
            raise RuntimeError("M1141 child returned missing/illegal decision telemetry")
        row = {"index": index, "cluster": fixture["cluster"],
               "view_action_sha256": fixture["view_action_sha256"],
               "historical_wall_ms": fixture["historical_wall_ms"],
               "subprocess_wall_ms": subprocess_wall_ms,
               "cold": cold, "warm": warm,
               "native_binary_path": payload["native_binary_path"],
               "native_binary_sha256": payload["native_binary_sha256"],
               "child_stdout": child.stdout, "child_stderr": child.stderr}
        rows.append(row)
        with PROGRESS.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(row, separators=(",", ":")) + "\n")
            stream.flush()
        print(f"pair={index+1}/8 cluster={row['cluster']} cold={cold['wall_ms']:.1f}ms "
              f"warm={warm['wall_ms']:.1f}ms same={warm['same_action_as_cold']}", flush=True)
    after = source_identity()
    if after != before:
        raise RuntimeError("M1141 source changed during replication")
    deltas = [r["cold"]["wall_ms"] - r["warm"]["wall_ms"] for r in rows]
    rng = random.Random(1141)
    boot = []
    for _ in range(10000):
        boot.append(statistics.mean(rng.choice(deltas) for __ in deltas))
    boot.sort()
    lo, hi = boot[249], boot[9749]
    same = sum(r["warm"]["same_action_as_cold"] for r in rows)
    median_delta = statistics.median(deltas)
    gate = same >= 7 and median_delta >= 100 and lo > 50
    report = {"experiment": "M1141", "status": "COMPLETE_COLD_WARM_REPLICATION",
              "source_sha256": before, "native_binary_sha256s": sorted({r["native_binary_sha256"] for r in rows}),
              "native_binary_paths": sorted({r["native_binary_path"] for r in rows}),
              "runtime_seconds": sum(r["subprocess_wall_ms"] for r in rows) / 1000.0,
              "pairs": len(rows), "same_action_pairs": same, "median_cold_minus_warm_wall_ms": median_delta,
              "mean_cold_minus_warm_wall_ms": statistics.mean(deltas),
              "paired_bootstrap_95_ci_ms": [lo, hi],
              "median_cold_cpu_ms": statistics.median(r["cold"]["process_cpu_ms"] for r in rows),
              "median_warm_cpu_ms": statistics.median(r["warm"]["process_cpu_ms"] for r in rows),
              "cold_warm_effect_supported": bool(gate), "pairs_detail": rows,
              "limitations": ["eight repeated historical views from four game clusters, not independent play-strength evidence",
                              "only decision wall is compared; subprocess startup is reported separately",
                              "cold/warm effect does not justify changing what counts toward fair game clocks"]}
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("runtime_seconds", "same_action_pairs",
              "median_cold_minus_warm_wall_ms", "mean_cold_minus_warm_wall_ms",
              "paired_bootstrap_95_ci_ms", "median_cold_cpu_ms", "median_warm_cpu_ms",
              "cold_warm_effect_supported")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
