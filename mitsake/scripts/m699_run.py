"""Run paired uncached/DAG exact values with per-process wall and RSS caps."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
sys.path.insert(0, str(ENGINE))

CAPS = {"seconds": 60.0, "rss_bytes": 2 * 1024**3}
MINIMUMS = {"development": 6, "heldout": 8}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _run_worker(root_record: dict, root_id: str, lexicon_path: str, arm: str):
    with tempfile.TemporaryDirectory(prefix="m699-") as temp_name:
        temp = Path(temp_name)
        input_path = temp / "input.json"
        output_path = temp / "result.json"
        stderr_path = temp / "worker.stderr"
        input_path.write_text(json.dumps({
            "root": root_record, "root_id_sha256": root_id,
            "lexicon_path": lexicon_path, "arm": arm,
        }), encoding="utf-8")
        with stderr_path.open("wb") as stderr:
            process = subprocess.Popen(
                [sys.executable, str(ENGINE / "scripts/m699_solver_worker.py"),
                 "--input", str(input_path), "--output", str(output_path)],
                cwd=ENGINE, stdout=subprocess.DEVNULL, stderr=stderr,
            )
            started = time.monotonic()
            peak_rss = 0
            failure = None
            while process.poll() is None:
                elapsed = time.monotonic() - started
                if elapsed > CAPS["seconds"]:
                    failure = "wall_cap"
                    process.kill()
                    break
                try:
                    import psutil
                    rss = psutil.Process(process.pid).memory_info().rss
                    peak_rss = max(peak_rss, rss)
                except psutil.NoSuchProcess:
                    rss = 0
                if rss > CAPS["rss_bytes"]:
                    failure = "rss_cap"
                    process.kill()
                    break
                time.sleep(0.10)
            process.wait()
            elapsed = time.monotonic() - started
        if failure:
            return None, {"failure": failure, "return_code": process.returncode,
                           "wall_seconds": elapsed, "peak_rss_bytes": peak_rss,
                           "stderr": stderr_path.read_text(encoding="utf-8", errors="replace")[-2000:]}
        if process.returncode != 0 or not output_path.exists():
            return None, {"failure": "worker_error", "return_code": process.returncode,
                           "wall_seconds": elapsed, "peak_rss_bytes": peak_rss,
                           "stderr": stderr_path.read_text(encoding="utf-8", errors="replace")[-2000:]}
        result = json.loads(output_path.read_text(encoding="utf-8"))
        result["process_wall_seconds"] = elapsed
        result["process_peak_rss_bytes"] = peak_rss
        return result, None


def _values_map(result: dict):
    return {
        (item["action"]["kind"], tuple(tuple(p) for p in item["action"]["placements"]),
         tuple(item["action"].get("exchange", ()))):
        (int(item["value"]["numerator"]), int(item["value"]["denominator"]))
        for item in result["exact_action_values"]
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=tuple(MINIMUMS), required=True)
    args = parser.parse_args()
    exp = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
    freeze_path = exp / "M-699_implementation_freeze.json"
    cohort_path = exp / f"M-699_{args.split}_cohort_freeze.json"
    out = exp / f"M-699_{args.split}_paired_results.json"
    if out.exists():
        raise FileExistsError(f"refusing to overwrite M699 result: {out}")
    freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    for item in freeze["frozen_files"]:
        path = ROOT / item["path"]
        if path.stat().st_size != item["bytes"] or sha(path) != item["sha256"]:
            raise SystemExit(f"frozen implementation source changed: {item['path']}")
    cohort = json.loads(cohort_path.read_text(encoding="utf-8"))
    if cohort["implementation_freeze_sha256"] != sha(freeze_path):
        raise SystemExit("M699 cohort was frozen under another implementation")
    lexicon_path = freeze["lexicon_path"]

    completed, failures = [], []
    for index, root in enumerate(cohort["selected_roots"]):
        root_id = hashlib.sha256(
            json.dumps(root["public_root"], sort_keys=True,
                       separators=(",", ":")).encode()
        ).hexdigest()
        arms, arm_failures = {}, {}
        for arm in ("uncached", "dag"):
            result, failure = _run_worker(root, root_id, lexicon_path, arm)
            if failure:
                arm_failures[arm] = failure
                break
            arms[arm] = result
        if arm_failures:
            failures.append({"root_id_sha256": root_id,
                             "source_seed": root["source_seed"],
                             "turn_index": root["turn_index"],
                             "status": "ROOT_ARM_INFEASIBLE",
                             "arm_failures": arm_failures})
            continue
        control_map, dag_map = _values_map(arms["uncached"]), _values_map(arms["dag"])
        if control_map != dag_map:
            failures.append({"root_id_sha256": root_id,
                             "source_seed": root["source_seed"],
                             "turn_index": root["turn_index"],
                             "status": "EXACT_VALUE_PARITY_FAILURE",
                             "control_action_count": len(control_map),
                             "dag_action_count": len(dag_map)})
            continue
        reductions = (
            arms["uncached"]["expansions"] - arms["dag"]["expansions"]
        ) / max(1, arms["uncached"]["expansions"])
        completed.append({
            "root_id_sha256": root_id,
            "source_seed": root["source_seed"],
            "turn_index": root["turn_index"],
            "public_complexity": root["public_complexity"],
            "action_count": len(control_map),
            "exact_values_equal": True,
            "expansion_reduction": reductions,
            "control": arms["uncached"],
            "treatment": arms["dag"],
        })

    reductions = [row["expansion_reduction"] for row in completed]
    wall_slow = sum(
        row["treatment"]["process_wall_seconds"]
        > 1.25 * row["control"]["process_wall_seconds"]
        for row in completed
    )
    result = {
        "experiment": "M699", "split": args.split,
        "implementation_freeze_sha256": sha(freeze_path),
        "cohort_freeze_sha256": sha(cohort_path),
        "per_worker_caps": CAPS,
        "complete_roots": len(completed), "failed_roots": len(failures),
        "median_expansion_reduction": statistics.median(reductions) if reductions else None,
        "treatment_wall_over_1_25x_count": wall_slow,
        "treatment_roots_with_cache_hit": sum(
            row["treatment"]["dag_stats"]["memo_hits"] > 0 for row in completed
        ),
        "completed_root_results": completed,
        "root_failures": failures,
    }
    result["results_sha256"] = hashlib.sha256(
        json.dumps(result, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"split": args.split, "complete_roots": len(completed),
                      "failed_roots": len(failures),
                      "median_expansion_reduction": result["median_expansion_reduction"],
                      "treatment_wall_over_1_25x_count": wall_slow,
                      "cache_hit_roots": result["treatment_roots_with_cache_hit"],
                      "failures": failures}, indent=2))
    if len(completed) < MINIMUMS[args.split]:
        raise SystemExit(f"M699 {args.split} infeasible: {len(completed)} < {MINIMUMS[args.split]}")


if __name__ == "__main__":
    main()
