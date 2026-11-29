"""Freeze M787 preregistration, implementation, opponent, and evaluation inputs."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path

import psutil

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-787_source_freeze.json"
SOURCES = (
    "CONSTRAINTS.md",
    "docs/plan/mitsake-integration-efficiency-mission.md",
    "docs/plan/benchmark-seeds.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-784_integration_gap_rerank.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-787_game_time_bank_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-787_seed_reservation.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-785_seedless_pilot.json",
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/game_time_bank.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/search_diagnostics.py",
    "mitsake/scrabble_engine/search_stats.py",
    "mitsake/scrabble_engine/macondo_match.py",
    "mitsake/scrabble_engine/macondo_opponents.py",
    "mitsake/scrabble_engine/benchmark_seeds.py",
    "mitsake/scripts/ex043_macondo_panel.py",
    "mitsake/scripts/m785_seedless_transfer_pilot.py",
    "mitsake/scripts/m787_panel_entry.py",
    "mitsake/scripts/m787_run_cluster.py",
    "mitsake/scripts/m787_run_all.py",
    "mitsake/scripts/m787_aggregate.py",
    "mitsake/scripts/m787_freeze.py",
    "mitsake/tests/test_game_time_bank.py",
    "mitsake/tests/test_depth2_rollout.py",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/scrabble_native/src/lib.rs",
    "mitsake/lexicons/nwl23.txt",
    ".tools/macondo-v0.13.9/macondo.exe",
    ".tools/macondo-cgp-bot-v0.13.9.exe",
    ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.kwg",
    ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.klv2",
    "mitsake/.venv/Lib/site-packages/scrabble_native/scrabble_native.cp313-win_amd64.pyd",
)


def digest(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            hasher.update(block)
    return hasher.hexdigest()


def git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=REPO, check=True, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    ).stdout.strip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true", required=True)
    parser.add_argument("--refresh", action="store_true", help="replace an M787 freeze before panel invocation")
    args = parser.parse_args()
    if OUT.exists() and not args.refresh:
        raise SystemExit(f"refusing to overwrite freeze: {OUT}")
    hashes = {}
    for relative in SOURCES:
        path = REPO / relative
        if not path.is_file():
            raise SystemExit(f"missing freeze input: {relative}")
        hashes[relative] = digest(path)
    reservation = json.loads((EXP / "M-787_seed_reservation.json").read_text(encoding="utf-8"))
    if reservation.get("status") != "RESERVED_NOT_INVOKED" or reservation.get("cluster_seeds") != list(range(20297446, 20297451)):
        raise SystemExit("M787 reservation validation failed")
    freeze = {
        "experiment_id": "M-787",
        "status": "FROZEN_BEFORE_SEEDLESS_PANEL_PREFLIGHT",
        "preregistration": "M-787_game_time_bank_preregistration.md",
        "seed_reservation": "M-787_seed_reservation.json",
        "native_extension_loaded_by_child": "mitsake/.venv/Lib/site-packages/scrabble_native/scrabble_native.cp313-win_amd64.pyd",
        "source_hash_count": len(hashes),
        "source_hashes": dict(sorted(hashes.items())),
        "git_head": git("rev-parse", "HEAD"),
        "git_branch": git("branch", "--show-current"),
        "dirty_worktree_at_freeze": True,
        "python": sys.version,
        "platform": platform.platform(),
        "cpu_model": platform.processor(),
        "logical_cpu_count": psutil.cpu_count(logical=True),
        "physical_cpu_count": psutil.cpu_count(logical=False),
        "mitsake_workers": 1,
        "macondo_sim_threads": 1,
        "seeds": list(range(20297446, 20297451)),
        "games_per_arm": 10,
        "total_games": 20,
    }
    OUT.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"experiment_id": "M-787", "source_hash_count": len(hashes),
                      "freeze": str(OUT), "status": freeze["status"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
