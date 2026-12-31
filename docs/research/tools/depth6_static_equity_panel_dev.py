"""Fresh local development panel: champion vs depth-6 static-equity rollout.

Both arms use matched 2,000 ms per-decision Search deadline and Macondo SIU
movetime. Candidate replaces champion depth-1 6x4 legacy rollout with depth-6
static-equity 6x4 rollout (1,800 ms native cap). Local development only; no
official seeds, default change, or strength claim.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import statistics
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
MITS = REPO / "mitsake"
PY = MITS / ".venv" / "Scripts" / "python.exe"
SCRIPT = MITS / "scripts" / "ex043_macondo_panel.py"


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--base-seed", type=int, default=974000001)
    p.add_argument("--clusters", type=int, default=10)
    p.add_argument("--chunk-clusters", type=int, default=5)
    p.add_argument("--workers", type=int, default=2)
    p.add_argument("--deadline-ms", type=int, default=2000)
    p.add_argument("--depth6-cap-ms", type=int, default=1800)
    p.add_argument("--candidate-trials", type=int, default=4)
    p.add_argument("--out", type=Path, default=Path(r"C:\Users\abdul\AppData\Local\Temp\opencode\depth6_static_equity_panel_10"))
    return p.parse_args()


def run_task(args: argparse.Namespace, arm: str, start: int, count: int) -> dict:
    stem = f"{arm}_{start}_{count}"
    panel = args.out / f"{stem}_panel.json"
    progress = args.out / f"{stem}_progress.jsonl"
    stdout = args.out / f"{stem}_stdout.log"
    stderr = args.out / f"{stem}_stderr.log"
    if panel.exists():
        return {"arm": arm, "start": start, "count": count, "status": "exists"}
    common_flags = [
        "--seat-swap-pairs", "--preserve-agent-racks",
        "--macondo-dir", str(REPO / ".tools" / "macondo-v1.0.8" / "unpacked"),
        "--macondo-exe", str(REPO / ".tools" / "macondo-v1.0.8" / "unpacked" / "macondo-zig.exe"),
        "--macondo-opponent", "macondo-zig-auto",
        "--opponent-version", "macondo-zig-v1.0.8+NWL23",
        "--siu-data-path", str(REPO / ".tools" / "macondo-v1.0.8" / "unpacked" / "data"),
        "--siu-model", "macondo-tf",
        "--siu-threads", "4", "--siu-onnx-threads", "1",
        "--siu-movetime-ms", str(args.deadline_ms),
        "--search-workers", "4",
        "--search-total-decision-deadline-ms", str(args.deadline_ms),
        "--search-cooperative-movegen-deadline",
        "--search-decision-deadline-reserve-ms", "20",
        "--search-warmup-native",
    ]
    candidate_flags = [
        "--search-rollout-depth", "6",
        "--search-depth2-inner-eval", "static_equity",
        "--search-rollout-depth-ms-cap", str(args.depth6_cap_ms),
        "--search-trials", str(args.candidate_trials),
    ]
    cmd = [
        str(PY), str(SCRIPT),
        "--base-seed", str(start),
        "--games", str(2 * count),
        "--experiment-id", f"EXPL_DEPTH6_STATIC_EQUITY_{arm}",
        "--json-out", str(panel),
        "--progress-jsonl-out", str(progress),
        "--overwrite",
        *common_flags,
        *(candidate_flags if arm == "candidate" else []),
    ]
    env = os.environ.copy()
    env["SCRABBLE_ENGINE"] = "rust"
    env["MITSAKE_SEARCH_PARALLEL_WORKERS"] = "4"
    started = time.time()
    with stdout.open("w", encoding="utf-8") as out, stderr.open("w", encoding="utf-8") as err:
        proc = subprocess.run(cmd, cwd=MITS, env=env, stdout=out, stderr=err)
    return {
        "arm": arm, "start": start, "count": count,
        "status": proc.returncode,
        "elapsed": round(time.time() - started, 1),
    }


def aggregate(args: argparse.Namespace) -> None:
    panels = {"control": {}, "candidate": {}}
    diagnostics: dict[str, dict] = {"control": {}, "candidate": {}}
    for arm in ("control", "candidate"):
        for path in sorted(args.out.glob(f"{arm}_*_panel.json")):
            data = json.loads(path.read_text(encoding="utf-8-sig"))
            for game in data["games_detail"]:
                panels[arm].setdefault(int(game["seed"]), []).append(game)
            sd = data.get("search_diagnostics") or {}
            agg = diagnostics[arm]
            for key in (
                "rollout_depth_counts",
                "depth2_cap_hits_total",
                "depth2_cap_hit_fraction",
                "search_decisions_total",
                "search_rollout_elapsed_ms_total",
                "deadline_overrun_ms_max",
                "deadline_overrun_count",
                "mean_search_ms_per_decision",
            ):
                val = sd.get(key)
                if key == "rollout_depth_counts" and isinstance(val, dict):
                    bucket = agg.setdefault(key, {})
                    for depth, count in val.items():
                        bucket[str(depth)] = bucket.get(str(depth), 0) + int(count)
                elif key == "depth2_cap_hits_total":
                    agg[key] = int(agg.get(key, 0)) + int(val or 0)
                elif key in ("deadline_overrun_count", "search_decisions_total"):
                    agg[key] = int(agg.get(key, 0)) + int(val or 0)
                elif key == "search_rollout_elapsed_ms_total":
                    agg[key] = float(agg.get(key, 0.0)) + float(val or 0.0)
                elif key == "deadline_overrun_ms_max":
                    agg[key] = max(float(agg.get(key, 0.0)), float(val or 0.0))
                elif key == "depth2_cap_hit_fraction":
                    agg[key] = None
                elif key == "mean_search_ms_per_decision":
                    agg[key] = None
    for arm in ("control", "candidate"):
        d = diagnostics[arm]
        decisions = d.get("search_decisions_total", 0)
        if decisions:
            d["mean_search_ms_per_decision"] = round(
                d.get("search_rollout_elapsed_ms_total", 0.0) / decisions, 3
            )
            d["depth2_cap_hit_fraction"] = round(
                d.get("depth2_cap_hits_total", 0) / decisions, 4
            )
    seeds = sorted(set(panels["control"]) & set(panels["candidate"]))
    rows = []
    for seed in seeds:
        ctrl, cand = panels["control"][seed], panels["candidate"][seed]
        if len(ctrl) != 2 or len(cand) != 2:
            print("incomplete seed", seed, len(ctrl), len(cand))
            continue

        def mp(g):
            return 1.0 if g["spread_search"] > 0 else 0.5 if g["spread_search"] == 0 else 0.0

        rows.append({
            "seed": seed,
            "ctrl_mp": sum(mp(g) for g in ctrl) / 2,
            "cand_mp": sum(mp(g) for g in cand) / 2,
            "dmp": (sum(mp(g) for g in cand) - sum(mp(g) for g in ctrl)) / 2,
            "ctrl_sp": sum(g["spread_search"] for g in ctrl) / 2,
            "cand_sp": sum(g["spread_search"] for g in cand) / 2,
            "dsp": (sum(g["spread_search"] for g in cand) - sum(g["spread_search"] for g in ctrl)) / 2,
            "ctrl_time": sum(g["search_rollout_elapsed_ms"] for g in ctrl),
            "cand_time": sum(g["search_rollout_elapsed_ms"] for g in cand),
            "ctrl_decisions": sum(int(g.get("search_decisions", 0)) for g in ctrl),
            "cand_decisions": sum(int(g.get("search_decisions", 0)) for g in cand),
            "ctrl_cap_hits": sum(int(g.get("depth2_cap_hits", 0)) for g in ctrl),
            "cand_cap_hits": sum(int(g.get("depth2_cap_hits", 0)) for g in cand),
            "ctrl_trials_full": sum(int(g.get("depth2_trials_full", 0)) for g in ctrl),
            "cand_trials_full": sum(int(g.get("depth2_trials_full", 0)) for g in cand),
            "ctrl_trials_fallback": sum(int(g.get("depth2_trials_fallback_depth1", 0)) for g in ctrl),
            "cand_trials_fallback": sum(int(g.get("depth2_trials_fallback_depth1", 0)) for g in cand),
            "ctrl_exact_solves": sum(int(g.get("exact_endgame_solves", 0)) for g in ctrl),
            "cand_exact_solves": sum(int(g.get("exact_endgame_solves", 0)) for g in cand),
            "overrun_max": max(float(g.get("decision_deadline_overrun_ms_max", 0.0)) for g in ctrl + cand),
            "ctrl_wall_s": sum(float(g.get("wall_seconds", 0.0)) for g in ctrl),
            "cand_wall_s": sum(float(g.get("wall_seconds", 0.0)) for g in cand),
        })
    n = len(rows)
    if n == 0:
        print(json.dumps({"pairs": 0}))
        return
    dmp = [r["dmp"] for r in rows]
    dsp = [r["dsp"] for r in rows]
    rng = random.Random(args.base_seed + 999999)
    bm = sorted(statistics.fmean(dmp[rng.randrange(n)] for _ in range(n)) for _ in range(20000))
    bs = sorted(statistics.fmean(dsp[rng.randrange(n)] for _ in range(n)) for _ in range(20000))
    summary = {
        "pairs": n,
        "ctrl_mp_mean": statistics.fmean(r["ctrl_mp"] for r in rows),
        "cand_mp_mean": statistics.fmean(r["cand_mp"] for r in rows),
        "delta_mp_mean": statistics.fmean(dmp),
        "delta_mp_ci95": [bm[500], bm[19499]],
        "ctrl_spread_mean": statistics.fmean(r["ctrl_sp"] for r in rows),
        "cand_spread_mean": statistics.fmean(r["cand_sp"] for r in rows),
        "delta_spread_mean": statistics.fmean(dsp),
        "delta_spread_ci95": [bs[500], bs[19499]],
        "ctrl_mean_search_ms_per_pair": statistics.fmean(r["ctrl_time"] for r in rows),
        "cand_mean_search_ms_per_pair": statistics.fmean(r["cand_time"] for r in rows),
        "ctrl_decisions_total": sum(r["ctrl_decisions"] for r in rows),
        "cand_decisions_total": sum(r["cand_decisions"] for r in rows),
        "ctrl_cap_hits_total": sum(r["ctrl_cap_hits"] for r in rows),
        "cand_cap_hits_total": sum(r["cand_cap_hits"] for r in rows),
        "ctrl_trials_full_total": sum(r["ctrl_trials_full"] for r in rows),
        "cand_trials_full_total": sum(r["cand_trials_full"] for r in rows),
        "ctrl_trials_fallback_total": sum(r["ctrl_trials_fallback"] for r in rows),
        "cand_trials_fallback_total": sum(r["cand_trials_fallback"] for r in rows),
        "ctrl_exact_solves_total": sum(r["ctrl_exact_solves"] for r in rows),
        "cand_exact_solves_total": sum(r["cand_exact_solves"] for r in rows),
        "max_overrun_ms": max(r["overrun_max"] for r in rows),
        "ctrl_total_game_wall_s": round(sum(r["ctrl_wall_s"] for r in rows), 1),
        "cand_total_game_wall_s": round(sum(r["cand_wall_s"] for r in rows), 1),
        "deadline_ms": args.deadline_ms,
        "depth6_cap_ms": args.depth6_cap_ms,
        "candidate_trials": args.candidate_trials,
        "chunk_clusters": args.chunk_clusters,
        "base_seed": args.base_seed,
        "search_diagnostics": diagnostics,
        "official_seeds_used": False,
        "strength_inference_permitted": False,
    }
    (args.out / "summary.json").write_text(
        json.dumps({"summary": summary, "rows": rows}, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))


def main() -> None:
    args = parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    if args.chunk_clusters < 1 or args.chunk_clusters > args.clusters:
        raise SystemExit("chunk-clusters must be in [1, clusters]")
    chunks = []
    off = 0
    while off < args.clusters:
        cnt = min(args.chunk_clusters, args.clusters - off)
        chunks.append((args.base_seed + off, cnt))
        off += cnt
    tasks = [(arm, start, count) for (start, count) in chunks for arm in ("control", "candidate")]
    print(f"tasks={len(tasks)} workers={args.workers} deadline_ms={args.deadline_ms}", flush=True)
    results = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(run_task, args, *t) for t in tasks]
        for fut in as_completed(futures):
            res = fut.result()
            results.append(res)
            print(json.dumps(res), flush=True)
    if any(r["status"] not in (0, "exists") for r in results):
        raise SystemExit(1)
    aggregate(args)


if __name__ == "__main__":
    main()
