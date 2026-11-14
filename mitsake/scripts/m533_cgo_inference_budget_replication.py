"""M533: repeat fixed-state Macondo inference calls across leaf budgets."""

from __future__ import annotations

import hashlib
import json
import os
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.macondo_client import macondo_bot_play
from scripts.m531_macondo_bot_inventory_audit import select_position

EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUTPUT = EXP / "M-533_macondo_inference_budget_probe.json"
HELPER = REPO / ".tools" / "macondo-cgp-bot-v0.13.9-budgeted-cgo.exe"
MACONDO_DIR = REPO / ".tools" / "macondo-v0.13.9"
ORT = REPO / ".tools" / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"
BUDGETS = (0, 50, 100, 200)
REPEATS = 3
PER_CALL_TIMEOUT = 15.0
TOTAL_CAP = 240.0
FIXED_HELPER_SEED = hashlib.sha256(b"M532-inference-leaf-budget-fixed-seed-v1").digest()[:32].hex()


def main() -> int:
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUTPUT}")
    if not HELPER.is_file() or not ORT.is_file():
        raise FileNotFoundError("M533 helper/runtime missing")
    position = select_position()
    env = os.environ.copy()
    env.update({
        "MACONDO_BOT_DECISION_TIMEOUT_SEC": "3.0",
        "MACONDO_BOT_SIM_THREADS": "1",
        "MACONDO_DEFAULT_LEXICON": "NWL23",
        "MACONDO_DATA_PATH": str((MACONDO_DIR / "data").resolve()),
        "MACONDO_ONNXRUNTIME_LIB": str(ORT.resolve()),
        "MACONDO_BOT_SEED": FIXED_HELPER_SEED,
    })
    env.pop("MACONDO_BOT_MASTER_SEED", None)
    started = time.monotonic()
    rows = []
    for budget in BUDGETS:
        for repeat in range(REPEATS):
            if time.monotonic() - started >= TOTAL_CAP:
                rows.append({"budget": budget, "repeat": repeat, "status": "TOTAL_CAP_EXPIRED"})
                break
            call_env = env.copy()
            if budget == 0:
                call_env.pop("MACONDO_BOT_INFERENCE_BUDGET", None)
            else:
                call_env["MACONDO_BOT_INFERENCE_BUDGET"] = str(budget)
            controlled_keys = (
                "MACONDO_BOT_DECISION_TIMEOUT_SEC", "MACONDO_BOT_SIM_THREADS",
                "MACONDO_DEFAULT_LEXICON", "MACONDO_DATA_PATH", "MACONDO_ONNXRUNTIME_LIB",
                "MACONDO_BOT_SEED", "MACONDO_BOT_MASTER_SEED", "MACONDO_BOT_INFERENCE_BUDGET",
            )
            previous_env = {key: os.environ.get(key) for key in controlled_keys}
            for key in controlled_keys:
                if key in call_env:
                    os.environ[key] = call_env[key]
                else:
                    os.environ.pop(key, None)
            t0 = time.monotonic()
            try:
                move = macondo_bot_play(
                    position["cgp"], bot_code="SIMMING_INFER_BOT", cgp_bot_exe=HELPER,
                    macondo_data_dir=MACONDO_DIR, timeout=PER_CALL_TIMEOUT,
                )
                row = {"budget": budget, "repeat": repeat, "status": "PLAY_RETURNED",
                       "move": move[0], "elapsed_seconds": time.monotonic() - t0}
            except Exception as exc:
                row = {"budget": budget, "repeat": repeat, "status": "HELPER_ERROR_OR_TIMEOUT",
                       "error_type": type(exc).__name__, "error": str(exc)[-1000:],
                       "elapsed_seconds": time.monotonic() - t0}
            finally:
                for key, value in previous_env.items():
                    if value is None:
                        os.environ.pop(key, None)
                    else:
                        os.environ[key] = value
            rows.append(row)
        if time.monotonic() - started >= TOTAL_CAP:
            break
    summaries = {}
    for budget in BUDGETS:
        group = [row for row in rows if row["budget"] == budget and row["status"] == "PLAY_RETURNED"]
        moves = [row["move"] for row in group]
        times = [row["elapsed_seconds"] for row in group]
        summaries[str(budget)] = {
            "completed": len(group), "move_counts": {move: moves.count(move) for move in sorted(set(moves))},
            "elapsed_median_seconds": statistics.median(times) if times else None,
            "max_seconds": max(times) if times else None,
            "all_within_3s": len(group) == REPEATS and all(value <= 3.0 for value in times),
            "repeat_agreement_gate": len(group) == REPEATS and max((moves.count(move) for move in set(moves)), default=0) >= 2,
        }
    gate = all(summaries[str(budget)]["all_within_3s"] and summaries[str(budget)]["repeat_agreement_gate"]
               for budget in BUDGETS if budget != 0)
    result = {
        "experiment_id": "M-533", "status": "BUDGETED_HELPER_SIGNAL" if gate else "BUDGETED_HELPER_GATE_FAILED",
        "classification": "fixed-position helper feasibility only; no strength inference",
        "position": {key: value for key, value in position.items() if key != "cgp"},
        "budgets": list(BUDGETS), "repeats_per_budget": REPEATS,
        "default_control_is_absent_budget_variable": True,
        "helper_sha256": hashlib.sha256(HELPER.read_bytes()).hexdigest(),
        "helper_seed": FIXED_HELPER_SEED, "decision_context_seconds": 3.0,
        "summary_by_budget": summaries, "rows": rows,
        "gate_pass": gate, "elapsed_seconds": time.monotonic() - started,
        "cgo_enabled_for_isolated_helper": False,
        "cgo_note": "This Windows environment has no discoverable C compiler; the isolated helper was built with CGO_ENABLED=0. Timing is feasibility evidence for this build only and is not directly comparable with the cgo-enabled pinned Macondo helper.",
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "rows"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())



