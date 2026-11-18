"""Freeze three label-blind M611 budget-2 inference calls per fresh state."""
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
FIX = EXP / "M-611_retry1_fixtures"
FREEZE = EXP / "M-611_retry1_prediction_freeze.json"
OUTPUT = EXP / "M-611_retry1_prediction_rows.json"
HELPER = REPO / ".tools" / "macondo-cgp-bot-v0.13.9-context-bound.exe"
MACONDO = REPO / ".tools" / "macondo-v0.13.9"
ORT = REPO / ".tools" / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"
SEED = "2fa13e9be3008246a0f0a50758986be0721844adc317cb0313e69f549ae0f6be"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse(stdout: str):
    parity = next((line for line in stdout.splitlines() if line.startswith("HISTORY_PARITY:")), None)
    raw = next((line[len("METRICS_JSON:"):] for line in stdout.splitlines() if line.startswith("METRICS_JSON:")), None)
    metrics = json.loads(raw) if raw else None
    play = next((line.split("PLAY:", 1)[1].strip() for line in stdout.splitlines() if line.startswith("PLAY:")), None)
    return parity, metrics, play


def main() -> int:
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUTPUT}")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    for relative, expected in frozen["sha256"].items():
        if digest(REPO / relative) != expected:
            raise RuntimeError(f"M611 frozen prediction input changed: {relative}")
    if digest(HELPER) != frozen["helper_sha256"]:
        raise RuntimeError("M611 pinned helper binary changed")
    manifest = json.loads((FIX / "fixture_manifest.json").read_text(encoding="utf-8"))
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
    env.pop("MACONDO_BOT_TRUE_LEAVE", None)
    started = time.monotonic()
    preflights, rows = [], []
    for fixture in manifest:
        stem = f"seed{fixture['seed']}_game{fixture['game_index']}"
        cgp, gcg = FIX / f"{stem}.cgp", FIX / f"{stem}.gcg"
        expected = f"HISTORY_PARITY: PASS events={fixture['turn_index']} onturn=0 bag={fixture['bag_count'] + 7}"
        try:
            pre = subprocess.run([str(HELPER), str(cgp), "SIMMING_INFER_BOT", str(gcg)], cwd=MACONDO,
                                 env=dict(env, MACONDO_BOT_VALIDATE_ONLY="true"), capture_output=True,
                                 text=True, timeout=8)
            parity = next((line for line in pre.stdout.splitlines() if line.startswith("HISTORY_PARITY:")), None)
            preflights.append({"seed": fixture["seed"], "return_code": pre.returncode,
                               "history_parity": parity, "expected": expected,
                               "pass": pre.returncode == 0 and parity == expected})
        except subprocess.TimeoutExpired as exc:
            preflights.append({"seed": fixture["seed"], "timed_out": True,
                               "stdout": exc.stdout, "pass": False})
    if len(preflights) != len(manifest) or not all(row["pass"] for row in preflights):
        result = {"experiment_id": "M-611", "attempt": "retry1", "status": "PREFLIGHT_FAILED_NO_PREDICTIONS",
                  "preflights": preflights, "predictions": [], "true_leave_labels_read": False}
        OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"status": result["status"], "preflights_passed": sum(x["pass"] for x in preflights)}))
        return 0
    for fixture in manifest:
        stem = f"seed{fixture['seed']}_game{fixture['game_index']}"
        cgp, gcg = FIX / f"{stem}.cgp", FIX / f"{stem}.gcg"
        for repeat in range(3):
            t0 = time.monotonic()
            try:
                proc = subprocess.run([str(HELPER), str(cgp), "SIMMING_INFER_BOT", str(gcg)], cwd=MACONDO,
                                     env=env, capture_output=True, text=True, timeout=8)
                stdout, stderr, rc, timed_out = proc.stdout, proc.stderr, proc.returncode, False
            except subprocess.TimeoutExpired as exc:
                stdout = exc.stdout.decode(errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
                stderr = exc.stderr.decode(errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
                rc, timed_out = None, True
            parity, metrics, play = parse(stdout)
            rows.append({"seed": fixture["seed"], "game_index": fixture["game_index"],
                         "turn_index": fixture["turn_index"], "repeat": repeat,
                         "return_code": rc, "timed_out": timed_out,
                         "process_wall_seconds": time.monotonic() - t0,
                         "history_parity": parity, "metrics": metrics, "play": play,
                         "stdout": stdout, "stderr": stderr})
            if time.monotonic() - started > 900:
                break
        if time.monotonic() - started > 900:
            break
    result = {"experiment_id": "M-611", "attempt": "retry1",
              "classification": "three_label_blind_inference_repeats_per_fresh_state",
              "status": "PREDICTIONS_FROZEN" if len(rows) == 3 * len(manifest) else "PARTIAL_PREDICTIONS",
              "freeze_sha256": digest(FREEZE), "helper_sha256": digest(HELPER),
              "settings": frozen["settings"], "preflights": preflights,
              "predictions": rows, "true_leave_labels_read": False,
              "elapsed_seconds": time.monotonic() - started}
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "preflights": len(preflights),
                      "prediction_calls": len(rows), "elapsed_seconds": result["elapsed_seconds"],
                      "output": str(OUTPUT)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
