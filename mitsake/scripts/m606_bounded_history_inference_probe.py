"""M606 corrected feasibility probe on the frozen history-aware M539 CGP+GCG."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FIXTURES = EXP / "M-539_fixtures"

HELPER = REPO / ".tools" / "macondo-cgp-bot-v0.13.9-bounded-history.exe"
MACONDO_DIR = REPO / ".tools" / "macondo-v0.13.9"
ORT = REPO / ".tools" / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"
FREEZE = EXP / "M-606_history_implementation_freeze.json"
OUTPUT = EXP / "M-606_history_bounded_inference_probe.json"
SEED = "2fa13e9be3008246a0f0a50758986be0721844adc317cb0313e69f549ae0f6be"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUTPUT}")
    if not FREEZE.is_file():
        raise FileNotFoundError("corrected M606 freeze is required")
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    for relative, expected in freeze["sha256"].items():
        if digest(REPO / relative) != expected:
            raise RuntimeError(f"frozen input hash mismatch: {relative}")
    manifest = json.loads((FIXTURES / "fixture_manifest.json").read_text(encoding="utf-8"))
    fixture = manifest[0]
    stem = f"seed{fixture['seed']}_game{fixture['game_index']}"
    cgp_path, gcg_path = FIXTURES / f"{stem}.cgp", FIXTURES / f"{stem}.gcg"
    if fixture["seed"] != 20269678 or fixture["game_index"] != 0:
        raise RuntimeError("corrective fixture order changed")
    cgp = cgp_path.read_text(encoding="utf-8").strip()
    if hashlib.sha256(cgp.encode()).hexdigest() != fixture["cgp_sha256"]:
        raise RuntimeError("corrective fixed CGP does not match fixture manifest")

    env = os.environ.copy()
    env.update({
        "MACONDO_DIR": str(MACONDO_DIR), "MACONDO_BOT_TIMEOUT_SEC": "12",
        "MACONDO_BOT_DECISION_TIMEOUT_SEC": "3.0", "MACONDO_BOT_SIM_THREADS": "1",
        "MACONDO_DEFAULT_LEXICON": "NWL23", "MACONDO_DATA_PATH": str(MACONDO_DIR / "data"),
        "MACONDO_ONNXRUNTIME_LIB": str(ORT), "MACONDO_BOT_SEED": SEED,
    })
    env.pop("MACONDO_BOT_MASTER_SEED", None)
    rows = []
    started = time.monotonic()
    stopped_by_cap = False
    expected_parity = f"HISTORY_PARITY: PASS events={fixture['turn_index']} onturn=0 bag={fixture['bag_count'] + 7}"
    for budget in (1, 5, 10):
        for repeat in range(3):
            if time.monotonic() - started >= 150:
                stopped_by_cap = True
                break
            call_env = dict(env,
                MACONDO_BOT_INFERENCE_BUDGET=str(budget),
                MACONDO_BOT_INFERENCE_SIM_ITERS="200",
                MACONDO_BOT_INFERENCE_MAX_ENUMERATED_LEAVES="1",
                MACONDO_BOT_INFERENCE_TAU="0.05",
            )
            call_started = time.monotonic()
            try:
                process = subprocess.run(
                    [str(HELPER), str(cgp_path), "SIMMING_INFER_BOT", str(gcg_path)],
                    cwd=MACONDO_DIR, env=call_env, capture_output=True, text=True, timeout=12,
                )
                stdout, stderr, return_code, timed_out = process.stdout, process.stderr, process.returncode, False
            except subprocess.TimeoutExpired as exc:
                stdout = exc.stdout.decode(errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
                stderr = exc.stderr.decode(errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
                return_code, timed_out = None, True
            lines = stdout.splitlines()
            telemetry = next((json.loads(line[len("METRICS_JSON:"):]) for line in lines
                              if line.startswith("METRICS_JSON:")), None)
            parity_line = next((line for line in lines if line.startswith("HISTORY_PARITY:")), None)
            play = next((line.split("PLAY:", 1)[1].strip() for line in lines if line.startswith("PLAY:")), None)
            rows.append({
                "budget": budget, "repeat": repeat, "return_code": return_code, "timed_out": timed_out,
                "process_wall_seconds": time.monotonic() - call_started,
                "history_parity": parity_line, "expected_history_parity": expected_parity,
                "history_parity_pass": parity_line == expected_parity,
                "telemetry": telemetry, "play": play, "stdout": stdout, "stderr": stderr,
            })
            if parity_line != expected_parity:
                break
        if stopped_by_cap or (rows and not rows[-1]["history_parity_pass"]):
            break
    result = {
        "experiment_id": "M-606", "classification": "corrected_history_aware_fixed_position_feasibility_only",
        "first_block_disposition": "fixture_invalid_for_inference; preserved separately; not pooled",
        "freeze_sha256": digest(FREEZE), "fixture": fixture,
        "helper_sha256": digest(HELPER), "settings": {
            "budgets": [1, 5, 10], "repeats": 3, "sim_iters": 200, "max_enumerated_leaves": 1,
            "tau": 0.05, "decision_context_seconds": 3, "outer_timeout_seconds": 12,
            "total_cap_seconds": 150, "sim_threads": 1, "helper_seed": SEED,
        },
        "rows": rows, "stopped_by_cap": stopped_by_cap, "elapsed_seconds": time.monotonic() - started,
        "history_parity_all": len(rows) == 9 and all(row["history_parity_pass"] for row in rows),
        "nonempty_posterior_calls": sum(
            1 for row in rows if (row["telemetry"] or {}).get("inferred_racks", 0) > 0
        ),
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(OUTPUT), "calls": len(rows), "parity_all": result["history_parity_all"],
                      "nonempty_posterior_calls": result["nonempty_posterior_calls"],
                      "elapsed_seconds": result["elapsed_seconds"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
