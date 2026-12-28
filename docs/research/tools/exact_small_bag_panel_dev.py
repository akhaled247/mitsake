"""Fresh local development panel: champion vs exact small-bag world enumeration.

Both arms use matched 2,000 ms per-decision Search deadline and Macondo SIU
movetime. Candidate replaces sampled depth-1 opponent-rack trials with exact
enumeration of all unseen bag/opponent-rack splits when 1 <= bag <= 6.
Local development only; no official seeds, default change, or strength claim.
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
    p.add_argument("--base-seed", type=int, default=982000001)
    p.add_argument("--clusters", type=int, default=10)
    p.add_argument("--chunk-clusters", type=int, default=5)
    p.add_argument("--workers", type=int, default=2)
    p.add_argument("--deadline-ms", type=int, default=2000)
    p.add_argument("--max-bag", type=int, default=6)
    p.add_argument("--allow-score-sacrifice", action="store_true")
    p.add_argument("--out", type=Path, default=Path(r"C:\Users\abdul\AppData\Local\Temp\opencode\exact_small_bag_panel_10"))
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
        "--search-exact-small-bag-enumeration-max", str(args.max_bag),
    ]
    if args.allow_score_sacrifice:
        candidate_flags.append("--search-allow-score-sacrifice")
    cmd = [
        str(PY), str(SCRIPT),
        "--base-seed", str(start),
        "--games", str(2 * count),
        "--experiment-id", f"EXPL_EXACT_SMALL_BAG_{arm}",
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

        def total(games, key):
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
            "ctrl_decisions": int(total(ctrl, "search_decisions")),
            "cand_decisions": int(total(cand, "search_decisions")),
            "cand_exact_decisions": int(total(cand, "exact_small_bag_decisions")),
            "cand_exact_worlds": int(total(cand, "exact_small_bag_worlds")),
            "cand_exact_candidates": int(total(cand, "exact_small_bag_candidates")),
            "cand_exact_guard_overrides": int(total(cand, "exact_small_bag_score_guard_overrides")),
            "cand_exact_not_equity_top": int(total(cand, "exact_small_bag_selected_not_equity_top")),
            "cand_exact_elapsed_ms": total(cand, "exact_small_bag_elapsed_ms"),
            "overrun_max": max(float(g.get("decision_deadline_overrun_ms_max", 0.0)) for g in ctrl + cand),
            "ctrl_wall_s": total(ctrl, "wall_seconds"),
            "cand_wall_s": total(cand, "wall_seconds"),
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
        "cand_exact_decisions_total": sum(r["cand_exact_decisions"] for r in rows),
        "cand_exact_worlds_total": sum(r["cand_exact_worlds"] for r in rows),
        "cand_exact_candidates_total": sum(r["cand_exact_candidates"] for r in rows),
        "cand_exact_guard_overrides_total": sum(r["cand_exact_guard_overrides"] for r in rows),
        "cand_exact_not_equity_top_total": sum(r["cand_exact_not_equity_top"] for r in rows),
        "cand_exact_elapsed_ms_total": round(sum(r["cand_exact_elapsed_ms"] for r in rows), 3),
        "max_overrun_ms": max(r["overrun_max"] for r in rows),
        "ctrl_total_game_wall_s": round(sum(r["ctrl_wall_s"] for r in rows), 1),
        "cand_total_game_wall_s": round(sum(r["cand_wall_s"] for r in rows), 1),
        "deadline_ms": args.deadline_ms,
        "max_bag": args.max_bag,
        "allow_score_sacrifice": bool(args.allow_score_sacrifice),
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
