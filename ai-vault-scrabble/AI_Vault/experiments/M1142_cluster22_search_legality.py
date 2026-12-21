"""M1142: reproduce and classify the exact M1141 cluster22 action failure."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MITSAKE = ROOT / "mitsake"
EXP = Path(__file__).resolve().parent
FIX = EXP / "M1142_frozen_fixture.json"
PROGRESS = EXP / "M1142_progress.jsonl"
OUT = EXP / "M1142_results.json"
sys.path.insert(0, str(MITSAKE))
sys.path.insert(0, str(EXP))
PANEL = {"candidates": 6, "trials": 4, "rollout_depth": 2,
         "rollout_depth_ms_cap": 2000.0, "total_decision_deadline_ms": 2000.0,
         "candidate_pool": "equity", "exact_endgame": True,
         "exact_endgame_tile_threshold": 6, "reject_score_sacrifice_override": True,
         "search_cooperative_movegen_deadline": True}
EXPECTED_HASH = "c3bde0fc57f5d82b0d73470466fc5e996a3810d93caa43ece7a48339035dbce8"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def move_key(move) -> tuple:
    return (move.kind, tuple(move.placement_key()), tuple(move.exchange))


def worker(fixture: dict) -> dict:
    from scrabble_engine.agents import SearchAgent
    from scrabble_engine.board import Board
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.moves import generate_plays, notation
    from M1127_static_exchange_opportunity_diagnostic import parse_view
    import importlib

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    view = parse_view(fixture["view"], lexicon)
    if (sum(view.unseen.values()) != view.opponent_rack_size + view.bag_count or
            view.board.tile_count() + len(view.rack) + view.opponent_rack_size + view.bag_count != 100):
        raise RuntimeError("frozen public inventory mismatch")
    roots = generate_plays(view.board, view.rack, lexicon)
    recorded = tuple(sorted((int(p["row"]), int(p["col"]), str(p["letter"]).upper(), bool(p["is_blank"]))
                            for p in fixture["action"].get("placements", [])))
    recorded_legal = any(m.placement_key() == recorded for m in roots)
    calls = []
    seed = int(fixture["view_action_sha256"][:16], 16)
    for label in ("call1", "call2"):
        agent = SearchAgent(seed=seed, **PANEL)
        cpu0, wall0 = time.process_time(), time.perf_counter()
        exception = None
        move = None
        try:
            move = agent.choose(view)
        except Exception as exc:
            exception = f"{type(exc).__name__}: {exc}"
        wall_ms = (time.perf_counter() - wall0) * 1000
        cpu_ms = (time.process_time() - cpu0) * 1000
        key = move_key(move) if move is not None else None
        member = bool(move is not None and move.kind == "play" and
                      any(m.placement_key() == move.placement_key() for m in roots))
        calls.append({"label": label, "exception": exception, "move_kind": move.kind if move else None,
                      "notation": notation(view.board, move) if move and move.kind == "play" else None,
                      "move_key": repr(key), "exact_legal_root_member": member,
                      "matches_recorded_move": bool(move and move.kind == "play" and move.placement_key() == recorded),
                      "wall_ms": wall_ms, "process_cpu_ms": cpu_ms,
                      "stats": agent.last_stats.to_dict() if agent.last_stats is not None else None})
    native = importlib.import_module("scrabble_native.scrabble_native")
    native_path = Path(native.__file__).resolve()
    return {"generated_legal_root_count": len(roots), "recorded_action_is_legal": recorded_legal,
            "calls": calls, "native_binary_path": str(native_path), "native_binary_sha256": sha(native_path)}


def main() -> int:
    if len(sys.argv) == 3 and sys.argv[1] == "worker":
        print(json.dumps(worker(json.loads(sys.stdin.read())), separators=(",", ":")))
        return 0
    if len(sys.argv) != 2 or sys.argv[1] not in ("preflight", "execute"):
        raise SystemExit("usage: M1142_cluster22_search_legality.py preflight|execute")
    if sys.argv[1] == "preflight":
        if any(p.exists() for p in (FIX, PROGRESS, OUT)):
            raise RuntimeError("M1142 artifacts already exist; refusing overwrite")
        rows = json.loads((EXP / "M1141_frozen_fixtures.json").read_text(encoding="utf-8"))["fixtures"]
        fixture = next((r for r in rows if r["view_action_sha256"] == EXPECTED_HASH), None)
        if fixture is None or fixture["cluster"] != 22:
            raise RuntimeError("exact M1141 cluster22 fixture was not found")
        manifest = {"experiment": "M1142", "preflight": "PASS_EXACT_FAILED_VIEW", "fixture": fixture,
                    "config": PANEL}
        FIX.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"preflight": manifest["preflight"], "cluster": 22,
                          "view_action_sha256": EXPECTED_HASH}, indent=2))
        return 0

    if not FIX.exists() or PROGRESS.exists() or OUT.exists():
        raise RuntimeError("execute requires frozen fixture and absent result files")
    manifest = json.loads(FIX.read_text(encoding="utf-8"))
    if manifest.get("preflight") != "PASS_EXACT_FAILED_VIEW" or manifest["fixture"]["view_action_sha256"] != EXPECTED_HASH:
        raise RuntimeError("M1142 frozen view integrity failure")
    fixture = manifest["fixture"]
    PROGRESS.write_text("", encoding="utf-8")
    rows = []
    for process_index in range(3):
        start = time.perf_counter()
        child = subprocess.run([sys.executable, str(Path(__file__).resolve()), "worker", "1"],
                               input=json.dumps(fixture), capture_output=True, text=True,
                               encoding="utf-8", cwd=ROOT, timeout=90, env=os.environ.copy())
        row = {"process_index": process_index, "subprocess_wall_ms": (time.perf_counter() - start) * 1000,
               "returncode": child.returncode, "stdout": child.stdout, "stderr": child.stderr}
        if child.returncode != 0:
            raise RuntimeError(f"M1142 worker process failed: {child.stderr[-2000:]}")
        row["diagnostic"] = json.loads(child.stdout.strip().splitlines()[-1])
        rows.append(row)
        with PROGRESS.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(row, separators=(",", ":")) + "\n")
            stream.flush()
        print(f"process={process_index+1}/3 roots={row['diagnostic']['generated_legal_root_count']} "
              f"kinds={[c['move_kind'] for c in row['diagnostic']['calls']]} "
              f"legal={[c['exact_legal_root_member'] for c in row['diagnostic']['calls']]}", flush=True)
    calls = [call for row in rows for call in row["diagnostic"]["calls"]]
    all_legal = all(c["move_kind"] == "play" and c["exact_legal_root_member"] for c in calls)
    report = {"experiment": "M1142", "status": "COMPLETE_SINGLE_VIEW_DIAGNOSIS",
              "view_action_sha256": EXPECTED_HASH, "processes": 3, "calls": len(calls),
              "all_calls_completed": all(c["stats"] is not None for c in calls),
              "all_actions_legal": all_legal,
              "classification_counts": {kind: sum(c["move_kind"] == kind for c in calls)
                                         for kind in sorted({str(c["move_kind"]) for c in calls})},
              "binary_hashes": sorted({row["diagnostic"]["native_binary_sha256"] for row in rows}),
              "process_detail": rows,
              "limitations": ["single public view only; no failure-rate inference or strength claim",
                              "all calls use current dirty working-tree source and pinned local extension"]}
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("status", "all_calls_completed", "all_actions_legal",
              "classification_counts", "binary_hashes")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
