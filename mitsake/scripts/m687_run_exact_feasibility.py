"""Parent-bounded M687 exact-oracle feasibility for frozen public roots."""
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


def verify():
    impl_path = EXP / "M-687_implementation_freeze.json"
    impl = json.loads(impl_path.read_text())
    body = dict(impl)
    recorded = body.pop("freeze_sha256", None)
    if hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest() != recorded:
        raise SystemExit("M687 implementation freeze checksum mismatch")
    for item in impl["frozen_files"]:
        path = ROOT / item["path"]
        if path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise SystemExit(f"M687 frozen source changed: {item['path']}")
    if digest(EXP / "M-687_root_freeze.json") != impl["root_freeze_file_sha256"]:
        raise SystemExit("M687 frozen root membership/support changed")
    return impl


def run(stage: str) -> None:
    impl = verify()
    if stage not in {"development", "heldout"}:
        raise SystemExit("stage must be development or heldout")
    if stage == "heldout":
        gate = json.loads((EXP / "M-687_development_gate.json").read_text())
        if (not gate.get("continue_to_heldout")
                or gate.get("result_file_sha256") != digest(EXP / "M-687_development_feasibility.json")):
            raise SystemExit("M687 development feasibility gate blocks heldout")
    out = EXP / f"M-687_{stage}_feasibility.json"
    if out.exists():
        raise FileExistsError(f"refusing to repeat M687 {stage} run")
    from scrabble_engine.m683_runtime import run_bounded_worker
    results = []
    started = time.monotonic()
    for index, root in enumerate(json.loads((EXP / "M-687_root_freeze.json").read_text())["selected"][stage]):
        stem = f"M-687_{stage}_root{index:02d}"
        log, status_path = EXP / f"{stem}.log", EXP / f"{stem}_status.json"
        result = run_bounded_worker(
            [sys.executable, str(ROOT / "mitsake/scripts/m687_exact_worker.py"), stage, str(index)],
            timeout_seconds=60, cwd=ROOT / "mitsake", log_path=log,
            status_path=status_path, memory_limit_bytes=2 * 1024**3,
        )
        detail = {"source_seed": root["source_seed"], "turn_index": root["turn_index"],
                  "worker_status": result["status"], "worker_exited": result["worker_exited"],
                  "elapsed_seconds": result["elapsed_seconds"],
                  "log_sha256": result.get("log_sha256"),
                  "status_file_sha256": digest(status_path)}
        if result["status"] == "COMPLETE" and result["worker_exited"]:
            try:
                output = json.loads(log.read_text(encoding="utf-8").splitlines()[-1])
                if (output.get("status") != "EXACT_FEASIBLE"
                        or output.get("value_payload_persisted") is not False):
                    detail["status"] = "INTEGRITY_FAILURE"
                else:
                    detail.update(status="COMPLETE", expansions=output["expansions"],
                                  oracle_seconds=output["elapsed_seconds"])
            except Exception as exc:
                detail.update(status="INTEGRITY_FAILURE", failure=f"{type(exc).__name__}: {exc}")
        else:
            detail["status"] = result["status"]
        results.append(detail)
        payload = {"experiment": "M687", "stage": stage,
                   "implementation_freeze_sha256": digest(EXP / "M-687_implementation_freeze.json"),
                   "root_freeze_sha256": digest(EXP / "M-687_root_freeze.json"),
                   "value_payloads_persisted": False,
                   "complete": False, "elapsed_seconds": time.monotonic() - started,
                   "results": results}
        tmp = out.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
        tmp.replace(out)
        print(json.dumps({"root": index, "seed": root["source_seed"],
                          "status": detail["status"], "expansions": detail.get("expansions"),
                          "elapsed_seconds": detail["elapsed_seconds"]}, sort_keys=True), flush=True)
    payload["complete"] = len(results) == 10
    tmp = out.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    tmp.replace(out)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: m687_run_exact_feasibility.py development|heldout")
    run(sys.argv[1])
