"""Fresh local development panel: champion vs paired terminal-rollout evaluator.

Local exploratory development evidence only; no official seeds or strength claim.
Seeds are fresh local diagnostic seeds, not official benchmark blocks.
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
OUT = Path(r"C:\Users\abdul\AppData\Local\Temp\opencode\terminal_rollout_panel_dev_10")
BASE = 928000001
CLUSTERS = 10
WORKERS = 2
CHUNK_CLUSTERS = 5

COMMON_FLAGS = [
    "--seat-swap-pairs",
    "--preserve-agent-racks",
    "--macondo-dir", str(REPO / ".tools" / "macondo-v1.0.8" / "unpacked"),
    "--macondo-exe", str(REPO / ".tools" / "macondo-v1.0.8" / "unpacked" / "macondo-zig.exe"),
    "--macondo-opponent", "macondo-zig-auto",
    "--opponent-version", "macondo-zig-v1.0.8+NWL23",
    "--siu-data-path", str(REPO / ".tools" / "macondo-v1.0.8" / "unpacked" / "data"),
    "--siu-model", "macondo-tf",
    "--siu-threads", "4",
    "--siu-onnx-threads", "1",
    "--siu-movetime-ms", "2000",
    "--search-workers", "4",
    "--search-total-decision-deadline-ms", "2000",
    "--search-cooperative-movegen-deadline",
    "--search-decision-deadline-reserve-ms", "20",
    "--search-warmup-native",
]

CANDIDATE_FLAGS = [
    "--search-terminal-rollout-eval",
    "--search-terminal-rollout-max-bag", "0",
    "--search-terminal-rollout-worlds", "14",
    "--search-terminal-rollout-deadline-ms", "1700",
    "--search-terminal-rollout-bagless-min-tiles", "7",
    "--search-terminal-rollout-bagless-max-tiles", "14",
    "--search-terminal-rollout-bagless-candidates", "6",
    "--search-terminal-rollout-bagless-opponent-replies", "3",
    "--search-terminal-rollout-bagless-opponent-reply-aggregate", "min",
]


def run_task(arm: str, start: int, count: int) -> dict:
    stem = f"{arm}_{start}_{count}"
    panel = OUT / f"{stem}_panel.json"
    progress = OUT / f"{stem}_progress.jsonl"
    stdout = OUT / f"{stem}_stdout.log"
    stderr = OUT / f"{stem}_stderr.log"
    if panel.exists():
        return {"arm": arm, "start": start, "count": count, "status": "exists"}
    cmd = [
        str(PY), str(SCRIPT),
        "--base-seed", str(start),
        "--games", str(2 * count),
        "--experiment-id", f"EXPL_TERMINAL_ROLLOUT_{arm}",
        "--json-out", str(panel),
        "--progress-jsonl-out", str(progress),
        "--overwrite",
        *COMMON_FLAGS,
        *(CANDIDATE_FLAGS if arm == "candidate" else []),
    ]
    env = os.environ.copy()
    env["SCRABBLE_ENGINE"] = "rust"
    env["MITSAKE_SEARCH_PARALLEL_WORKERS"] = "4"
    started = time.time()
    with stdout.open("w", encoding="utf-8") as out, stderr.open("w", encoding="utf-8") as err:
        proc = subprocess.run(cmd, cwd=MITS, env=env, stdout=out, stderr=err)
    return {
        "arm": arm, "start": start, "count": count, "status": proc.returncode,
        "elapsed": round(time.time() - started, 1),
    }


def aggregate() -> None:
    panels = {arm: {} for arm in ("control", "candidate")}
    for arm in ("control", "candidate"):
        for path in sorted(OUT.glob(f"{arm}_*_panel.json")):
            data = json.loads(path.read_text(encoding="utf-8-sig"))
            for game in data["games_detail"]:
                seed = int(game["seed"])
                panels[arm].setdefault(seed, []).append(game)
    seeds = sorted(set(panels["control"]) & set(panels["candidate"]))
    rows = []
    for seed in seeds:
        ctrl = panels["control"][seed]
        cand = panels["candidate"][seed]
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
            "ctrl_decisions": sum(g.get("search_decisions", 0) for g in ctrl),
            "cand_decisions": sum(g.get("search_decisions", 0) for g in cand),
            "cand_terminal_decisions": sum(g.get("terminal_rollout_decisions", 0) for g in cand),
            "cand_terminal_worlds": sum(g.get("terminal_rollout_worlds_completed", 0) for g in cand),
            "cand_terminal_fallbacks": sum(g.get("terminal_rollout_fallbacks", 0) for g in cand),
            "cand_terminal_elapsed_ms": sum(g.get("terminal_rollout_elapsed_ms", 0.0) for g in cand),
            "overrun_max": max(g.get("decision_deadline_overrun_ms_max", 0.0) for g in ctrl + cand),
        })
    if not rows:
        print("no complete pairs")
        return
    n = len(rows)
    print(f"pairs={n}")
    for label, key in (("ctrl_mp", "ctrl_mp"), ("cand_mp", "cand_mp"), ("dmp", "dmp"),
                       ("ctrl_sp", "ctrl_sp"), ("cand_sp", "cand_sp"), ("dsp", "dsp")):
        print(f"{label} mean={statistics.fmean(r[key] for r in rows):.4f}")
    dmp = [r["dmp"] for r in rows]
    dsp = [r["dsp"] for r in rows]
    rng = random.Random(928000999)
    boot_mp = []
    boot_sp = []
    for _ in range(20000):
        sample = [rows[rng.randrange(n)] for _ in range(n)]
        boot_mp.append(sum(x["dmp"] for x in sample) / n)
        boot_sp.append(sum(x["dsp"] for x in sample) / n)
    boot_mp.sort()
    boot_sp.sort()
    print("dmp 95% CI", round(boot_mp[500], 4), round(boot_mp[19499], 4))
    print("dsp 95% CI", round(boot_sp[500], 4), round(boot_sp[19499], 4))
    for label in ["ctrl_time", "cand_time", "ctrl_decisions", "cand_decisions",
                  "cand_terminal_decisions", "cand_terminal_worlds",
                  "cand_terminal_fallbacks", "cand_terminal_elapsed_ms"]:
        print(label, round(statistics.fmean(r[label] for r in rows), 3))
    print("max overrun ms", max(r["overrun_max"] for r in rows))
    summary = {
        "pairs": n,
        "ctrl_mp_mean": statistics.fmean(r["ctrl_mp"] for r in rows),
        "cand_mp_mean": statistics.fmean(r["cand_mp"] for r in rows),
        "delta_mp_mean": statistics.fmean(dmp),
        "delta_mp_ci95": [boot_mp[500], boot_mp[19499]],
        "ctrl_spread_mean": statistics.fmean(r["ctrl_sp"] for r in rows),
        "cand_spread_mean": statistics.fmean(r["cand_sp"] for r in rows),
        "delta_spread_mean": statistics.fmean(dsp),
        "delta_spread_ci95": [boot_sp[500], boot_sp[19499]],
        "ctrl_mean_search_ms_per_pair": statistics.fmean(r["ctrl_time"] for r in rows),
        "cand_mean_search_ms_per_pair": statistics.fmean(r["cand_time"] for r in rows),
        "ctrl_decisions": sum(r["ctrl_decisions"] for r in rows),
        "cand_decisions": sum(r["cand_decisions"] for r in rows),
        "cand_terminal_decisions": sum(r["cand_terminal_decisions"] for r in rows),
        "cand_terminal_worlds_completed": sum(r["cand_terminal_worlds"] for r in rows),
        "cand_terminal_fallbacks": sum(r["cand_terminal_fallbacks"] for r in rows),
        "cand_terminal_elapsed_ms": sum(r["cand_terminal_elapsed_ms"] for r in rows),
        "max_overrun_ms": max(r["overrun_max"] for r in rows),
    }
    (OUT / "summary.json").write_text(
        json.dumps({"summary": summary, "rows": rows}, indent=2), encoding="utf-8"
    )


def main() -> None:
    global BASE, CLUSTERS, WORKERS, CHUNK_CLUSTERS, OUT
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-seed", type=int, default=BASE)
    parser.add_argument("--clusters", type=int, default=CLUSTERS)
    parser.add_argument("--workers", type=int, default=WORKERS)
    parser.add_argument("--chunk-clusters", type=int, default=CHUNK_CLUSTERS)
    parser.add_argument("--out-dir", type=Path, default=OUT)
    args = parser.parse_args()
    BASE = args.base_seed
    CLUSTERS = args.clusters
    WORKERS = args.workers
    CHUNK_CLUSTERS = args.chunk_clusters
    OUT = args.out_dir
    OUT.mkdir(parents=True, exist_ok=True)
    chunks = []
    offset = 0
    while offset < CLUSTERS:
        count = min(CHUNK_CLUSTERS, CLUSTERS - offset)
        chunks.append((BASE + offset, count))
        offset += count
    tasks = [(arm, start, count) for (start, count) in chunks for arm in ("control", "candidate")]
    print(f"tasks={len(tasks)} workers={WORKERS}", flush=True)
    results = []
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futures = [pool.submit(run_task, *task) for task in tasks]
        for fut in as_completed(futures):
            res = fut.result()
            results.append(res)
            print(json.dumps(res), flush=True)
    if any(r["status"] not in (0, "exists") for r in results):
        raise SystemExit(1)
    aggregate()


if __name__ == "__main__":
    main()
