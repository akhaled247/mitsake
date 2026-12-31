"""Fresh local development panel: champion vs opt-in bagless WDL certification.

Both arms use the same per-decision Search deadline and Macondo SIU movetime.
The candidate additionally enables bagless_wdl_certification. Run in bounded
sub-600 s batches; no official seeds, default change, or strength claim.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import statistics
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
MITS = REPO / "mitsake"
PY = MITS / ".venv" / "Scripts" / "python.exe"
SCRIPT = MITS / "scripts" / "ex043_macondo_panel.py"


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--base-seed", type=int, default=970000001)
    p.add_argument("--clusters", type=int, default=10)
    p.add_argument("--chunk-clusters", type=int, default=2)
    p.add_argument("--workers", type=int, default=2)
    p.add_argument("--deadline-ms", type=int, default=10000)
    p.add_argument("--candidate-budget-ms", type=float, default=3000.0)
    p.add_argument("--out", type=Path, default=Path(r"C:\Users\abdul\AppData\Local\Temp\opencode\bagless_wdl_panel_10"))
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
        "--search-bagless-wdl-certification",
        "--search-bagless-wdl-certification-min-tiles", "7",
        "--search-bagless-wdl-certification-max-tiles", "10",
        "--search-bagless-wdl-certification-margin-limit", "30",
        "--search-bagless-wdl-certification-candidate-budget-ms", str(args.candidate_budget_ms),
    ]
    cmd = [
        str(PY), str(SCRIPT),
        "--base-seed", str(start),
        "--games", str(2 * count),
        "--experiment-id", f"EXPL_BAGLESS_WDL_PANEL_{arm}",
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
    for arm in ("control", "candidate"):
        for path in sorted(args.out.glob(f"{arm}_*_panel.json")):
            data = json.loads(path.read_text(encoding="utf-8-sig"))
            for game in data["games_detail"]:
                panels[arm].setdefault(int(game["seed"]), []).append(game)
    seeds = sorted(set(panels["control"]) & set(panels["candidate"]))
    rows = []
    for seed in seeds:
        ctrl, cand = panels["control"][seed], panels["candidate"][seed]
        if len(ctrl) != 2 or len(cand) != 2:
            print("incomplete seed", seed, len(ctrl), len(cand))
            continue

        def mp(g):
            return 1.0 if g["spread_search"] > 0 else 0.5 if g["spread_search"] == 0 else 0.0

        def sums(games, key):
            return sum(float(g.get(key, 0.0) or 0.0) for g in games)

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
            "ctrl_wdl_decisions": int(sums(ctrl, "bagless_wdl_certification_decisions")),
            "cand_wdl_decisions": int(sums(cand, "bagless_wdl_certification_decisions")),
            "ctrl_wdl_attempts": int(sums(ctrl, "bagless_wdl_certification_attempts")),
            "cand_wdl_attempts": int(sums(cand, "bagless_wdl_certification_attempts")),
            "ctrl_wdl_completions": int(sums(ctrl, "bagless_wdl_certification_completions")),
            "cand_wdl_completions": int(sums(cand, "bagless_wdl_certification_completions")),
            "cand_wdl_changed": int(sums(cand, "bagless_wdl_certification_changed")),
            "cand_wdl_elapsed_ms": round(sums(cand, "bagless_wdl_certification_elapsed_ms"), 3),
            "overrun_max": max(g.get("decision_deadline_overrun_ms_max", 0.0) for g in ctrl + cand),
            "ctrl_game_wall_s": sum(g.get("wall_seconds", 0.0) for g in ctrl),
            "cand_game_wall_s": sum(g.get("wall_seconds", 0.0) for g in cand),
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
        "cand_wdl_decisions_total": sum(r["cand_wdl_decisions"] for r in rows),
        "cand_wdl_attempts_total": sum(r["cand_wdl_attempts"] for r in rows),
        "cand_wdl_completions_total": sum(r["cand_wdl_completions"] for r in rows),
        "cand_wdl_changed_total": sum(r["cand_wdl_changed"] for r in rows),
        "cand_wdl_elapsed_ms_total": round(sum(r["cand_wdl_elapsed_ms"] for r in rows), 3),
        "ctrl_wdl_decisions_total": sum(r["ctrl_wdl_decisions"] for r in rows),
        "max_overrun_ms": max(r["overrun_max"] for r in rows),
        "ctrl_total_game_wall_s": round(sum(r["ctrl_game_wall_s"] for r in rows), 1),
        "cand_total_game_wall_s": round(sum(r["cand_game_wall_s"] for r in rows), 1),
        "deadline_ms": args.deadline_ms,
        "candidate_budget_ms": args.candidate_budget_ms,
        "chunk_clusters": args.chunk_clusters,
        "base_seed": args.base_seed,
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
