"""M1143: compare first decision cold vs explicit native trie/KLV prewarm."""
from __future__ import annotations

import hashlib
import json
import os
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MITSAKE = ROOT / "mitsake"
EXP = Path(__file__).resolve().parent
FIX = EXP / "M1143_frozen_fixtures.json"
PROGRESS = EXP / "M1143_progress.jsonl"
OUT = EXP / "M1143_results.json"
sys.path.insert(0, str(MITSAKE))
sys.path.insert(0, str(EXP))
PANEL = {"candidates": 6, "trials": 4, "rollout_depth": 2,
         "rollout_depth_ms_cap": 2000.0, "total_decision_deadline_ms": 2000.0,
         "candidate_pool": "equity", "exact_endgame": True,
         "exact_endgame_tile_threshold": 6, "reject_score_sacrifice_override": True,
         "search_cooperative_movegen_deadline": True}
SOURCE_FILES = [MITSAKE / "scrabble_engine" / name for name in
                ("agents.py", "search_stats.py", "moves.py", "move_gen_context.py", "native_bridge.py", "klv2_reader.py")]
SOURCE_FILES += [MITSAKE / "scrabble_native" / "src" / name for name in ("search.rs", "lib.rs")]
BINARY = MITSAKE / ".venv" / "Lib" / "site-packages" / "scrabble_native" / "scrabble_native.cp313-win_amd64.pyd"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_identity() -> dict:
    return {"source": {str(p.relative_to(ROOT)): sha(p) for p in SOURCE_FILES},
            "native_binary_path": str(BINARY.resolve()), "native_binary_sha256": sha(BINARY)}


def move_key(move) -> tuple:
    return (move.kind, move.placement_key(), move.exchange)


def worker(payload: dict) -> dict:
    from scrabble_engine.agents import SearchAgent
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.moves import generate_plays
    from M1127_static_exchange_opportunity_diagnostic import parse_view
    from scrabble_engine import native_bridge

    fixture, arm = payload["fixture"], payload["arm"]
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    view = parse_view(fixture["view"], lexicon)
    seed = int(fixture["view_action_sha256"][:16], 16)
    preparation_wall_ms = preparation_cpu_ms = 0.0
    if arm == "prewarm":
        cpu0, wall0 = time.process_time(), time.perf_counter()
        native_bridge._ensure_trie(view.lexicon)
        preparation_wall_ms = (time.perf_counter() - wall0) * 1000.0
        preparation_cpu_ms = (time.process_time() - cpu0) * 1000.0
    agent = SearchAgent(seed=seed, **PANEL)
    cpu0, wall0 = time.process_time(), time.perf_counter()
    move = agent.choose(view)
    decision_wall_ms = (time.perf_counter() - wall0) * 1000.0
    decision_cpu_ms = (time.process_time() - cpu0) * 1000.0
    stats = agent.last_stats
    legal = move.kind == "play" and any(m.placement_key() == move.placement_key()
                                         for m in generate_plays(view.board, view.rack, lexicon))
    native_path = Path(__import__("scrabble_native.scrabble_native", fromlist=["__file__"]).__file__).resolve()
    return {"arm": arm, "decision_wall_ms": decision_wall_ms, "decision_cpu_ms": decision_cpu_ms,
            "preparation_wall_ms": preparation_wall_ms, "preparation_cpu_ms": preparation_cpu_ms,
            "action_key": repr(move_key(move)), "action_legal": bool(legal),
            "stats": stats.to_dict() if stats is not None else None,
            "native_binary_path": str(native_path), "native_binary_sha256": sha(native_path)}


def main() -> int:
    if len(sys.argv) == 3 and sys.argv[1] == "worker":
        print(json.dumps(worker(json.loads(sys.stdin.read())), separators=(",", ":")))
        return 0
    if len(sys.argv) != 2 or sys.argv[1] not in ("preflight", "execute"):
        raise SystemExit("usage: M1143_explicit_native_prewarm.py preflight|execute")
    mode = sys.argv[1]
    if mode == "preflight":
        if any(p.exists() for p in (FIX, PROGRESS, OUT)):
            raise RuntimeError("M1143 artifacts already exist; refusing overwrite")
        m1140 = json.loads((EXP / "M1140_frozen_fixtures.json").read_text(encoding="utf-8"))
        fixtures = [r for r in m1140["fixtures"] if r["stratum"] == "historical_slow"]
        if len(fixtures) != 8:
            raise RuntimeError("M1143 requires exactly eight frozen slow-position views")
        manifest = {"experiment": "M1143", "preflight": "PASS_BEFORE_PAIRED_CALLS",
                    "config": PANEL, "identity": source_identity(), "fixtures": fixtures}
        FIX.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"preflight": manifest["preflight"], "pairs": len(fixtures),
                          "native_binary_sha256": manifest["identity"]["native_binary_sha256"]}, indent=2))
        return 0

    if not FIX.exists() or PROGRESS.exists() or OUT.exists():
        raise RuntimeError("execute requires frozen fixtures and absent progress/results")
    manifest = json.loads(FIX.read_text(encoding="utf-8"))
    if manifest.get("preflight") != "PASS_BEFORE_PAIRED_CALLS" or len(manifest.get("fixtures", [])) != 8:
        raise RuntimeError("M1143 frozen manifest integrity failure")
    before = source_identity()
    if before != manifest["identity"]:
        raise RuntimeError("M1143 source/native identity changed since freeze")
    PROGRESS.write_text("", encoding="utf-8")
    rows = []
    for index, fixture in enumerate(manifest["fixtures"]):
        arms = {}
        for arm in ("cold", "prewarm"):
            started = time.perf_counter()
            child = subprocess.run([sys.executable, str(Path(__file__).resolve()), "worker", "1"],
                                   input=json.dumps({"fixture": fixture, "arm": arm}),
                                   capture_output=True, text=True, encoding="utf-8", cwd=ROOT,
                                   timeout=90, env=os.environ.copy())
            subprocess_wall_ms = (time.perf_counter() - started) * 1000.0
            if child.returncode != 0:
                raise RuntimeError(f"M1143 {arm} worker failed at pair {index}: {child.stderr[-2000:]}")
            result = json.loads(child.stdout.strip().splitlines()[-1])
            if not result["action_legal"] or result["stats"] is None:
                raise RuntimeError(f"M1143 {arm} call missing legal action/stats at pair {index}")
            if result["native_binary_sha256"] != before["native_binary_sha256"]:
                raise RuntimeError("M1143 child loaded a different native binary")
            result["subprocess_wall_ms"] = subprocess_wall_ms
            result["child_stdout"] = child.stdout
            result["child_stderr"] = child.stderr
            arms[arm] = result
        row = {"index": index, "cluster": fixture["cluster"],
               "view_action_sha256": fixture["view_action_sha256"],
               "historical_wall_ms": fixture["historical_wall_ms"],
               "same_action": arms["cold"]["action_key"] == arms["prewarm"]["action_key"],
               "cold": arms["cold"], "prewarm": arms["prewarm"]}
        rows.append(row)
        with PROGRESS.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(row, separators=(",", ":")) + "\n")
            stream.flush()
        print(f"pair={index+1}/8 cold={arms['cold']['decision_wall_ms']:.1f}ms "
              f"prewarm={arms['prewarm']['preparation_wall_ms']:.1f}+{arms['prewarm']['decision_wall_ms']:.1f}ms "
              f"same={row['same_action']}", flush=True)
    after = source_identity()
    if before != after:
        raise RuntimeError("M1143 source/native identity changed during run")
    reductions = [r["cold"]["decision_wall_ms"] - r["prewarm"]["decision_wall_ms"] for r in rows]
    prep = [r["prewarm"]["preparation_wall_ms"] for r in rows]
    total_deltas = [r["cold"]["decision_wall_ms"] -
                    (r["prewarm"]["preparation_wall_ms"] + r["prewarm"]["decision_wall_ms"]) for r in rows]
    gate = (sum(r["same_action"] for r in rows) >= 7 and
            statistics.median(reductions) >= 500 and
            all(r["cold"]["stats"]["depth2_trials_full"] == 24 and
                r["prewarm"]["stats"]["depth2_trials_full"] == 24 for r in rows))
    report = {"experiment": "M1143", "status": "COMPLETE_EXPLICIT_PREWARM_SCREEN",
              "runtime_seconds": sum(r["cold"]["subprocess_wall_ms"] + r["prewarm"]["subprocess_wall_ms"] for r in rows) / 1000,
              "pairs": len(rows), "same_action_pairs": sum(r["same_action"] for r in rows),
              "median_decision_wall_reduction_ms": statistics.median(reductions),
              "median_preparation_wall_ms": statistics.median(prep),
              "median_cold_decision_wall_ms": statistics.median(r["cold"]["decision_wall_ms"] for r in rows),
              "median_prewarm_decision_wall_ms": statistics.median(r["prewarm"]["decision_wall_ms"] for r in rows),
              "median_cold_decision_cpu_ms": statistics.median(r["cold"]["decision_cpu_ms"] for r in rows),
              "median_prewarm_decision_cpu_ms": statistics.median(r["prewarm"]["decision_cpu_ms"] for r in rows),
              "median_preparation_plus_decision_ms": statistics.median(r["prewarm"]["preparation_wall_ms"] + r["prewarm"]["decision_wall_ms"] for r in rows),
              "median_total_wall_difference_cold_minus_prewarm_ms": statistics.median(total_deltas),
              "mechanism_gate_pass": bool(gate), "identity": before, "pairs_detail": rows,
              "limitations": ["startup and decision clocks are reported separately; this is not total-compute savings",
                              "eight frozen historical views are not independent strength evidence",
                              "no source/default/match changes"]}
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("runtime_seconds", "pairs", "same_action_pairs",
              "median_decision_wall_reduction_ms", "median_preparation_wall_ms",
              "median_cold_decision_wall_ms", "median_prewarm_decision_wall_ms",
              "median_total_wall_difference_cold_minus_prewarm_ms", "mechanism_gate_pass")}, indent=2))
    return 0 if gate else 2


if __name__ == "__main__":
    raise SystemExit(main())
