"""M537: validate GCG history parity and run one bounded inference probe."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUTPUT = EXP / "M-537_retry3_history_aware_probe.json"
HELPER = REPO / ".tools" / "macondo-cgp-bot-v0.13.9-history-aware.exe"
CGP = EXP / "M-537_retry1_target.cgp"
GCG = EXP / "M-537_retry1_history.gcg"
MACONDO_DIR = REPO / ".tools" / "macondo-v0.13.9"
ORT = REPO / ".tools" / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"
SEED = hashlib.sha256(b"M532-inference-leaf-budget-fixed-seed-v1").digest()[:32].hex()
ARGS = [str(HELPER), str(CGP), "SIMMING_INFER_BOT", str(GCG)]


def captured_run(env: dict[str, str], timeout: float) -> dict:
    started = time.monotonic()
    try:
        proc = subprocess.run(ARGS, cwd=MACONDO_DIR, env=env, capture_output=True, text=True, timeout=timeout)
        return {"return_code": proc.returncode, "timed_out": False, "elapsed_seconds": time.monotonic() - started,
                "stdout": proc.stdout, "stderr": proc.stderr}
    except subprocess.TimeoutExpired as exc:
        out = exc.stdout.decode(errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        err = exc.stderr.decode(errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        return {"return_code": None, "timed_out": True, "elapsed_seconds": time.monotonic() - started,
                "stdout": out, "stderr": err}


def main() -> int:
    if OUTPUT.exists():
        raise FileExistsError(OUTPUT)
    env = os.environ.copy()
    env.update({"MACONDO_BOT_DECISION_TIMEOUT_SEC": "3.0", "MACONDO_BOT_SIM_THREADS": "1",
                "MACONDO_BOT_INFERENCE_BUDGET": "1", "MACONDO_DEFAULT_LEXICON": "NWL23",
                "MACONDO_DATA_PATH": str((MACONDO_DIR / "data").resolve()),
                "MACONDO_ONNXRUNTIME_LIB": str(ORT.resolve()), "MACONDO_BOT_SEED": SEED})
    env.pop("MACONDO_BOT_MASTER_SEED", None)
    validation = captured_run(dict(env, MACONDO_BOT_VALIDATE_ONLY="true"), 10)
    parity = (validation["return_code"] == 0 and
              "HISTORY_PARITY: PASS events=9 onturn=0 bag=54" in validation["stdout"])
    if not parity:
        result = {"experiment_id": "M-537", "attempt": "retry3", "status": "PUBLIC_STATE_PARITY_FAILED",
                  "validation": validation, "history_parity_pass": False}
    else:
        env.pop("MACONDO_BOT_VALIDATE_ONLY", None)
        decision = captured_run(env, 30)
        stdout = decision["stdout"]
        result = {"experiment_id": "M-537", "attempt": "retry3",
                  "classification": "history replay parity and one-call inference feasibility only",
                  "inference_budget": 1, "helper_sha256": hashlib.sha256(HELPER.read_bytes()).hexdigest(),
                  "cgp_sha256": hashlib.sha256(CGP.read_bytes()).hexdigest(),
                  "gcg_sha256": hashlib.sha256(GCG.read_bytes()).hexdigest(),
                  "validation": validation, "decision": decision,
                  "history_parity_pass": "HISTORY_PARITY: PASS" in stdout,
                  "telemetry": next((json.loads(line[len("METRICS_JSON:"):]) for line in stdout.splitlines()
                                     if line.startswith("METRICS_JSON:")), None),
                  "play": next((line.split("PLAY:", 1)[1].strip() for line in stdout.splitlines()
                                if line.startswith("PLAY:")), None)}
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: result.get(k) for k in ("experiment_id", "attempt", "status", "history_parity_pass",
                                                  "validation", "decision", "telemetry", "play")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
