"""Collect the frozen prospective M530 Macondo calibration cohort."""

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
BASE_SEED = 20_269_678
GAMES = 20
MASTER_SEED = "4d35333000000000000000000000000000000000000000000000000000000000"
HELPER = REPO / ".tools" / "macondo-cgp-bot-v0.13.9-cgo-1p2.exe"
MACONDO_DIR = REPO / ".tools" / "macondo-v0.13.9"
MACONDO_VERSION = "v0.13.9+NWL23.kwg+cgp-bot+cgo-1p2+M530"


def main() -> int:
    paths = [EXP / f"M-530_panel.{ext}" for ext in ("json", "jsonl", "log")]
    paths += [EXP / "M-530_supervisor.json"]
    existing = [path for path in paths if path.exists()]
    if existing:
        raise FileExistsError(f"refusing to overwrite M530 artifacts: {existing}")
    if not HELPER.is_file() or not (MACONDO_DIR / "macondo.exe").is_file():
        raise FileNotFoundError("pinned Macondo v0.13.9 helper/executable is missing")

    args = [
        sys.executable, str(ROOT / "scripts" / "ex043_macondo_panel.py"),
        "--base-seed", str(BASE_SEED), "--games", str(GAMES),
        "--macondo-dir", str(MACONDO_DIR), "--macondo-opponent", "macondo-simming",
        "--search-trials", "8", "--search-candidates", "12", "--search-rollout-depth", "2",
        "--search-rollout-depth-ms-cap", "3000", "--search-total-decision-deadline-ms", "3000",
        "--search-decision-deadline-reserve-ms", "750", "--search-warmup-native",
        "--search-exact-endgame-tile-threshold", "6", "--search-candidate-pool", "equity_score_union",
        "--search-reply-eval", "max_score", "--search-rollout-utility", "legacy",
        "--search-exact-endgame-keep-completed-action", "--search-exact-endgame-root-order", "0",
        "--experiment-id", "M-530", "--json-out", str(paths[0]),
        "--turn-jsonl-out", str(paths[1]), "--include-search-rack-in-turns",
    ]
    env = os.environ.copy()
    env.update({
        "SCRABBLE_ENGINE": "rust",
        "MACONDO_CGP_BOT_EXE": str(HELPER.resolve()),
        "MACONDO_CGP_BOT_TIMEOUT_SIM": "15",
        "MACONDO_BOT_MASTER_SEED": MASTER_SEED,
        "MACONDO_BOT_DECISION_TIMEOUT_SEC": "3.0",
        "MACONDO_BOT_SIM_THREADS": "1",
        "MACONDO_DEFAULT_LEXICON": "NWL23",
        "MACONDO_DATA_PATH": str((MACONDO_DIR / "data").resolve()),
        "EX043_OPPONENT_VERSION": MACONDO_VERSION,
    })
    env.pop("MACONDO_BOT_SEED", None)
    started = time.monotonic()
    status = "COMPLETE"
    returncode = None
    try:
        with paths[2].open("w", encoding="utf-8") as log:
            proc = subprocess.Popen(args, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
            try:
                returncode = proc.wait(timeout=7200)
            except subprocess.TimeoutExpired:
                subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
                proc.wait()
                status = "WALL_CAP_EXPIRED"
    except BaseException:
        status = "COLLECTOR_EXCEPTION"
        raise
    panel = json.loads(paths[0].read_text(encoding="utf-8")) if paths[0].exists() else None
    if returncode != 0:
        status = "PANEL_FAILED" if status == "COMPLETE" else status
    supervisor = {
        "experiment_id": "M-530", "status": status, "base_seed": BASE_SEED, "games": GAMES,
        "wall_cap_seconds": 7200, "elapsed_seconds": time.monotonic() - started,
        "returncode": returncode, "master_seed": MASTER_SEED,
        "helper": str(HELPER), "helper_sha256": hashlib.sha256(HELPER.read_bytes()).hexdigest(),
        "sim_threads": 1, "panel": str(paths[0]), "turns": str(paths[1]), "log": str(paths[2]),
        "completed_games": len(panel.get("games_detail", [])) if panel else 0,
    }
    paths[3].write_text(json.dumps(supervisor, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(supervisor, indent=2))
    return 0 if status == "COMPLETE" and returncode == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
