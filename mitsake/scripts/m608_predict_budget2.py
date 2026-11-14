"""Two-phase Phase A: freeze history-aware budget-2 predictions without labels."""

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
FIXTURES = EXP / "M-608_retry1_fixtures_clean"
FREEZE = EXP / "M-608_retry1_prediction_freeze.json"
OUTPUT = EXP / "M-608_retry1_prediction_rows.json"
HELPER = REPO / ".tools" / "macondo-cgp-bot-v0.13.9-context-bound.exe"
MACONDO = REPO / ".tools" / "macondo-v0.13.9"
ORT = REPO / ".tools" / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"
SEED = "2fa13e9be3008246a0f0a50758986be0721844adc317cb0313e69f549ae0f6be"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json_lines(stdout: str) -> tuple[str | None, dict | None, str | None]:
    parity = next((line for line in stdout.splitlines() if line.startswith("HISTORY_PARITY:")), None)
    telemetry = next((json.loads(line[len("METRICS_JSON:"):]) for line in stdout.splitlines()
                      if line.startswith("METRICS_JSON:")), None)
    play = next((line.split("PLAY:", 1)[1].strip() for line in stdout.splitlines() if line.startswith("PLAY:")), None)
    return parity, telemetry, play


def main() -> int:
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUTPUT}")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    for relative, expected in frozen["sha256"].items():
        if digest(REPO / relative) != expected:
            raise RuntimeError(f"M608 frozen prediction input changed: {relative}")
    if digest(HELPER) != frozen["helper_sha256"]:
        raise RuntimeError("M540 context-bound helper binary changed")
    manifest = json.loads((FIXTURES / "fixture_manifest.json").read_text(encoding="utf-8"))
    env = os.environ.copy()
    env.update({
        "MACONDO_DIR": str(MACONDO), "MACONDO_DEFAULT_LEXICON": "NWL23",
        "MACONDO_DATA_PATH": str(MACONDO / "data"), "MACONDO_ONNXRUNTIME_LIB": str(ORT),
        "MACONDO_BOT_TIMEOUT_SEC": "12", "MACONDO_BOT_DECISION_TIMEOUT_SEC": "3",
        "MACONDO_BOT_SIM_THREADS": "1", "MACONDO_BOT_SEED": SEED,
        "MACONDO_BOT_INFERENCE_BUDGET": "2", "MACONDO_BOT_INFERENCE_SIM_ITERS": "200",
        "MACONDO_BOT_INFERENCE_TAU": "0.05",
    })
    env.pop("MACONDO_BOT_MASTER_SEED", None)
    preflights, predictions = [], []
    started = time.monotonic()
    for fixture in manifest:
        stem = f"seed{fixture['seed']}_game{fixture['game_index']}"
        cgp, gcg = FIXTURES / f"{stem}.cgp", FIXTURES / f"{stem}.gcg"
        expected = f"HISTORY_PARITY: PASS events={fixture['turn_index']} onturn=0 bag={fixture['bag_count'] + 7}"
        validate_env = dict(env, MACONDO_BOT_VALIDATE_ONLY="true")
        try:
            pre = subprocess.run([str(HELPER), str(cgp), "SIMMING_INFER_BOT", str(gcg)], cwd=MACONDO,
                                 env=validate_env, capture_output=True, text=True, timeout=8)
            parity = next((line for line in pre.stdout.splitlines() if line.startswith("HISTORY_PARITY:")), None)
            preflights.append({"seed": fixture["seed"], "game_index": fixture["game_index"],
                               "return_code": pre.returncode, "history_parity": parity,
                               "expected_history_parity": expected, "pass": pre.returncode == 0 and parity == expected})
        except subprocess.TimeoutExpired as exc:
            preflights.append({"seed": fixture["seed"], "game_index": fixture["game_index"],
                                "timed_out": True, "stdout": exc.stdout, "pass": False})
    if len(preflights) != len(manifest) or not all(row["pass"] for row in preflights):
        result = {"experiment_id": "M-608", "attempt": "retry1", "status": "PREFLIGHT_FAILED_NO_PREDICTIONS",
                  "freeze_sha256": digest(FREEZE), "preflights": preflights, "predictions": [],
                  "elapsed_seconds": time.monotonic() - started}
        OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"status": result["status"], "preflights_passed": sum(r["pass"] for r in preflights)}))
        return 0
    for fixture in manifest:
        stem = f"seed{fixture['seed']}_game{fixture['game_index']}"
        cgp, gcg = FIXTURES / f"{stem}.cgp", FIXTURES / f"{stem}.gcg"
        call_started = time.monotonic()
        try:
            proc = subprocess.run([str(HELPER), str(cgp), "SIMMING_INFER_BOT", str(gcg)], cwd=MACONDO,
                                  env=env, capture_output=True, text=True, timeout=8)
            stdout, stderr, rc, timed_out = proc.stdout, proc.stderr, proc.returncode, False
        except subprocess.TimeoutExpired as exc:
            stdout = exc.stdout.decode(errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
            stderr = exc.stderr.decode(errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
            rc, timed_out = None, True
        parity, telemetry, play = read_json_lines(stdout)
        predictions.append({
            "seed": fixture["seed"], "game_index": fixture["game_index"], "turn_index": fixture["turn_index"],
            "return_code": rc, "timed_out": timed_out, "process_wall_seconds": time.monotonic() - call_started,
            "history_parity": parity, "telemetry": telemetry, "play": play,
            "stdout": stdout, "stderr": stderr,
        })
        if time.monotonic() - started > 600:
            break
    result = {
        "experiment_id": "M-608", "attempt": "retry1",
        "classification": "prediction_phase_no_true_rack_labels_loaded",
        "status": "PREDICTIONS_FROZEN" if len(predictions) == len(manifest) else "PARTIAL_PREDICTIONS",
        "freeze_sha256": digest(FREEZE), "helper_sha256": digest(HELPER), "settings": frozen["settings"],
        "preflights": preflights, "predictions": predictions,
        "elapsed_seconds": time.monotonic() - started,
        "true_leave_labels_read": False,
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "preflights": len(preflights),
                      "predictions": len(predictions), "elapsed_seconds": result["elapsed_seconds"],
                      "output": str(OUTPUT)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
