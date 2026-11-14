"""M606 fixed-position probe for the isolated bounded Macondo helper."""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
sys.path.insert(0, str(ROOT / "scripts"))
import m531_macondo_bot_inventory_audit as m531  # noqa: E402

ORIGINAL = REPO / ".tools" / "macondo-cgp-bot-v0.13.9-cgo-1p2.exe"
EXPERIMENTAL = REPO / ".tools" / "macondo-cgp-bot-v0.13.9-bounded.exe"
MACONDO_DIR = REPO / ".tools" / "macondo-v0.13.9"
ORT = REPO / ".tools" / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"
FREEZE = EXP / "M-606_implementation_freeze.json"
OUTPUT = EXP / "M-606_bounded_inference_probe.json"
EXPECTED_CGP_SHA256 = "cbde549f48c708872d1c7e579e6b1ff5357b8d45727e328c437adfc710dbb60e"
HELPER_SEED = "2fa13e9be3008246a0f0a50758986be0721844adc317cb0313e69f549ae0f6be"
INFERENCE_ENV = (
    "MACONDO_BOT_INFERENCE_BUDGET",
    "MACONDO_BOT_INFERENCE_SIM_ITERS",
    "MACONDO_BOT_INFERENCE_MAX_ENUMERATED_LEAVES",
    "MACONDO_BOT_INFERENCE_TAU",
    "MACONDO_BOT_INFERENCE_TIME_SECS",
)
METRICS_RE = re.compile(
    r"METRICS: elapsed_ns=(\d+) ctx_err=(\S+) inferred=(-?\d+) bot=(\S+) "
    r"inference_budget=(\d+) inference_sim_iters=(\d+) "
    r"inference_max_enumerated_leaves=(\d+) inference_tau=([\d.eE+-]+) "
    r"inference_time_secs=(\d+)"
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_one(exe: Path, cgp: str, bot_code: str, options: dict[str, str], label: str) -> dict:
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".cgp", encoding="utf-8") as handle:
        handle.write(cgp)
        cgp_path = Path(handle.name)
    env = os.environ.copy()
    for key in INFERENCE_ENV:
        env.pop(key, None)
    env.update(options)
    env.update({
        "CGP_FILE": str(cgp_path),
        "MACONDO_BOT_CODE": bot_code,
        "MACONDO_DIR": str(MACONDO_DIR),
        "MACONDO_BOT_TIMEOUT_SEC": "12",
        "MACONDO_BOT_DECISION_TIMEOUT_SEC": "6.0",
        "MACONDO_BOT_SIM_THREADS": "1",
        "MACONDO_BOT_SEED": HELPER_SEED,
        "MACONDO_DEFAULT_LEXICON": "NWL23",
        "MACONDO_DATA_PATH": str(MACONDO_DIR / "data"),
        "MACONDO_ONNXRUNTIME_LIB": str(ORT),
    })
    started = time.monotonic()
    try:
        proc = subprocess.run(
            [str(exe)], cwd=MACONDO_DIR, env=env, capture_output=True,
            text=True, timeout=12,
        )
    except subprocess.TimeoutExpired as exc:
        return {"label": label, "status": "OUTER_TIMEOUT", "elapsed_seconds": time.monotonic() - started,
                "stdout_tail": (exc.stdout or "")[-1500:], "stderr_tail": (exc.stderr or "")[-1500:]}
    finally:
        cgp_path.unlink(missing_ok=True)
    combined = proc.stdout + proc.stderr
    play_match = re.search(r"^PLAY: (.*)$", combined, re.MULTILINE)
    metrics_match = METRICS_RE.search(combined)
    row = {
        "label": label, "status": "RETURNED" if proc.returncode == 0 and play_match else "HELPER_ERROR",
        "return_code": proc.returncode, "elapsed_seconds": time.monotonic() - started,
        "play": play_match.group(1) if play_match else None,
        "stdout_tail": proc.stdout[-2000:], "stderr_tail": proc.stderr[-2000:],
    }
    if metrics_match:
        groups = metrics_match.groups()
        row["metrics"] = {
            "bestplay_seconds": int(groups[0]) / 1e9,
            "context_error": None if groups[1] == "none" else groups[1],
            "inferred_racks": int(groups[2]), "bot_code": groups[3],
            "inference_budget": int(groups[4]), "inference_sim_iters": int(groups[5]),
            "inference_max_enumerated_leaves": int(groups[6]), "inference_tau": float(groups[7]),
            "inference_time_secs": int(groups[8]),
        }
    else:
        row["metrics"] = None
    return row


def main() -> int:
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUTPUT}")
    if not FREEZE.is_file():
        raise FileNotFoundError("M606 pre-execution freeze is required")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    for relative, expected in frozen["sha256"].items():
        actual = sha256(REPO / relative)
        if actual != expected:
            raise RuntimeError(f"frozen input hash mismatch: {relative}")
    position = m531.select_position()
    if position["cgp_sha256"] != EXPECTED_CGP_SHA256:
        raise RuntimeError(f"unexpected fixed CGP: {position['cgp_sha256']}")

    rows = []
    for repeat in range(3):
        rows.append(run_one(ORIGINAL, position["cgp"], "SIMMING_BOT", {}, f"original_control_{repeat}"))
        rows.append(run_one(EXPERIMENTAL, position["cgp"], "SIMMING_BOT", {}, f"isolated_control_{repeat}"))
    for budget in (50, 100, 200):
        settings = {
            "MACONDO_BOT_INFERENCE_BUDGET": str(budget),
            "MACONDO_BOT_INFERENCE_SIM_ITERS": "200",
            "MACONDO_BOT_INFERENCE_MAX_ENUMERATED_LEAVES": "1",
            "MACONDO_BOT_INFERENCE_TAU": "0.05",
        }
        for repeat in range(3):
            rows.append(run_one(EXPERIMENTAL, position["cgp"], "SIMMING_INFER_BOT", settings,
                                f"budget_{budget}_repeat_{repeat}"))
    result = {
        "experiment_id": "M-606",
        "classification": "fixed_position_helper_feasibility_only_no_strength_inference",
        "freeze_sha256": sha256(FREEZE),
        "position": {key: value for key, value in position.items() if key != "cgp"},
        "runtime": {
            "original_helper_sha256": sha256(ORIGINAL), "experimental_helper_sha256": sha256(EXPERIMENTAL),
            "macondo_version": "v0.13.9", "decision_context_seconds": 6,
            "outer_timeout_seconds": 12, "sim_threads": 1, "helper_seed": HELPER_SEED,
            "onnxruntime_sha256": sha256(ORT),
        },
        "rows": rows,
        "unset_control_parity": all(
            rows[index * 2]["status"] == "RETURNED"
            and rows[index * 2 + 1]["status"] == "RETURNED"
            and rows[index * 2]["play"] == rows[index * 2 + 1]["play"]
            for index in range(3)
        ),
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(OUTPUT), "rows": len(rows), "unset_control_parity": result["unset_control_parity"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
