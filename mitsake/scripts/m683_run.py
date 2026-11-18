"""One-shot staged M683 exact-regret experiment with parent-bounded workers."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify() -> tuple[dict, dict, dict]:
    impl_path = EXP / "M-683_implementation_freeze.json"
    cohort_path = EXP / "M-683_public_cohort.json"
    freeze_path = EXP / "M-683_cohort_freeze.json"
    impl = json.loads(impl_path.read_text())
    ih = impl.pop("freeze_sha256", None)
    if hashlib.sha256(json.dumps(impl, sort_keys=True, separators=(",", ":")).encode()).hexdigest() != ih:
        raise SystemExit("M683 implementation freeze checksum mismatch")
    impl["freeze_sha256"] = ih
    for item in impl["frozen_files"]:
        path = ROOT / item["path"]
        if path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise SystemExit(f"frozen M683 source changed: {item['path']}")
    for pkey, skey, hkey in (("native_extension", "native_bytes", "native_sha256"),
                             ("lexicon_path", "lexicon_bytes", "lexicon_sha256"),
                             ("leave_table_path", "leave_table_bytes", "leave_table_sha256")):
        path = Path(impl[pkey])
        if path.stat().st_size != impl[skey] or digest(path) != impl[hkey]:
            raise SystemExit(f"frozen M683 input changed: {pkey}")
    for name, expected in (("M-683_tier1_results.json", "tier1_result_sha256"),
                           ("M-683_runtime_preflight.json", "runtime_preflight_sha256")):
        if digest(EXP / name) != impl[expected]:
            raise SystemExit(f"M683 prerequisite artifact changed: {name}")
    cohort = json.loads(cohort_path.read_text())
    ch = cohort.pop("cohort_sha256", None)
    if hashlib.sha256(json.dumps(cohort, sort_keys=True, separators=(",", ":")).encode()).hexdigest() != ch:
        raise SystemExit("M683 cohort checksum mismatch")
    cohort["cohort_sha256"] = ch
    freeze = json.loads(freeze_path.read_text())
    fh = freeze.pop("freeze_sha256", None)
    if hashlib.sha256(json.dumps(freeze, sort_keys=True, separators=(",", ":")).encode()).hexdigest() != fh:
        raise SystemExit("M683 cohort freeze checksum mismatch")
    freeze["freeze_sha256"] = fh
    if (freeze["implementation_freeze_sha256"] != digest(impl_path)
            or freeze["cohort_sha256"] != digest(cohort_path)):
        raise SystemExit("M683 cohort freeze source hashes mismatch")
    return impl, cohort, freeze


def run(stage: str) -> None:
    impl, cohort, frozen = verify()
    if stage not in {"development", "heldout"}:
        raise SystemExit("stage must be development or heldout")
    if stage == "heldout":
        gate = json.loads((EXP / "M-683_development_gate.json").read_text())
        if gate.get("continue_to_heldout") is not True or gate.get("result_sha256") != digest(EXP / "M-683_development_results.json"):
            raise SystemExit("M683 development feasibility gate blocks heldout")
    output = EXP / f"M-683_{stage}_results.json"
    if output.exists():
        raise FileExistsError(f"refusing to repeat M683 {stage} evaluation")
    from scrabble_engine.m683_runtime import run_bounded_worker
    by_key = {(r["source_seed"], r["turn_index"]): r for r in cohort["rows"]}
    results = []
    started = time.monotonic()
    for index, root in enumerate(frozen["selected"][stage]):
        record = {"source_seed": root["source_seed"], "turn_index": root["turn_index"],
                  "status": "RUNNING"}
        common = {"record": record, "experiment": "M683", "stage": stage,
                  "implementation_freeze_sha256": digest(EXP / "M-683_implementation_freeze.json"),
                  "cohort_freeze_sha256": digest(EXP / "M-683_cohort_freeze.json")}
        try:
            for mode, timeout in (("exact", 60), ("simulate", 180)):
                stem = f"M-683_{stage}_root{index:02d}_{mode}"
                log, status = EXP / f"{stem}.log", EXP / f"{stem}_status.json"
                result = run_bounded_worker(
                    [sys.executable, str(ROOT / "mitsake/scripts/m683_worker.py"), mode, stage, str(index)],
                    timeout_seconds=timeout, cwd=ROOT / "mitsake", log_path=log,
                    status_path=status, memory_limit_bytes=2 * 1024**3,
                )
                record.setdefault("workers", {})[mode] = {
                    "status": result["status"], "elapsed_seconds": result["elapsed_seconds"],
                    "worker_exited": result["worker_exited"], "log_sha256": result.get("log_sha256"),
                    "status_sha256": digest(status),
                }
                if result["status"] != "COMPLETE" or not result["worker_exited"]:
                    record["status"] = f"{mode.upper()}_{result['status']}"
                    break
                lines = [line for line in log.read_text(encoding="utf-8").splitlines() if line.strip()]
                parsed = [json.loads(line) for line in lines]
                if mode == "exact":
                    exact_record = next((item for item in parsed if item.get("status") == "EXACT"), None)
                    if exact_record is None:
                        record["status"] = "EXACT_OUTPUT_INVALID"
                        break
                    record["exact"] = exact_record
                else:
                    sim_record = next((item for item in parsed if item.get("status") == "SIMULATED"), None)
                    if sim_record is None:
                        record["status"] = "SIMULATION_OUTPUT_INVALID"
                        break
                    record["simulations"] = sim_record["repetitions"]
                    values = [x["numerator"] / x["denominator"] for x in record["exact"]["physical_values"]]
                    best = max(values)
                    for rep in record["simulations"]:
                        rep["treatment"]["regret"] = best - values[rep["treatment"]["selected_root_index"]]
                        rep["control"]["regret"] = best - values[rep["control"]["selected_root_index"]]
                    record["status"] = "COMPLETE"
                record["legal_play_count"] = by_key[(root["source_seed"], root["turn_index"])]["legal_play_count"]
        except Exception as exc:
            record.update(status="INTEGRITY_FAILURE", failure=f"{type(exc).__name__}: {exc}")
        results.append(record)
        payload = {**common, "complete": False, "elapsed_seconds": time.monotonic() - started,
                   "results": results}
        temp = output.with_suffix(".json.tmp")
        temp.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
        temp.replace(output)
        complete = sum(item["status"] == "COMPLETE" for item in results)
        print(json.dumps({"root": index, "seed": root["source_seed"],
                          "status": record["status"], "stage_complete": complete}, sort_keys=True), flush=True)
        # If fewer than eight can possibly finish, stop and preserve the feasibility failure.
        if complete + (10 - len(results)) < 8:
            break
    payload = {**common, "complete": len(results) == 10 and all(r["status"] == "COMPLETE" for r in results),
               "elapsed_seconds": time.monotonic() - started, "results": results}
    temp = output.with_suffix(".json.tmp")
    temp.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    temp.replace(output)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: m683_run.py development|heldout")
    run(sys.argv[1])
