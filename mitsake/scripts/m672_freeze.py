"""Create the one-time M672 implementation/environment source freeze."""
from __future__ import annotations

import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-672_implementation_freeze.json"
STAGES = {"screen": {"base_seed": 20296153, "games_per_arm": 5},
          "confirm": {"base_seed": 20296158, "games_per_arm": 20}}
EXTRA = {
    "mitsake/scripts/m672_freeze.py",
    "ai-vault-scrabble/AI_Vault/experiments/M-671_implementation_freeze.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-671_disposition.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-672_e4s8_protocol_repair_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-672_seed_reservation.md",
    "mitsake/scripts/m672_run.py",
    "mitsake/scripts/m672_analyze.py",
    "mitsake/tests/test_m672_protocol.py",
    "ai-vault-scrabble/AI_Vault/experiments/M-672_e4s8_protocol_repair_preregistration.md",
    "ai-vault-scrabble/AI_Vault/CHAMPION_REGISTRY.md",
    "docs/spec/SPEC-rung13-rust-court.md",
    "docs/spec/RESEARCH-EXPLORATION-POLICY.md",
    "mitsake/lexicons/nwl23.txt",
    "mitsake/scrabble_engine/macondo_match.py",
    "mitsake/scrabble_engine/macondo_opponents.py",
    "mitsake/scrabble_engine/benchmark_seeds.py",
    "mitsake/scripts/run_bench_external.py",
    "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/lexicon.py",
    "mitsake/scrabble_engine/rules.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/scrabble_native/Cargo.toml",
    "mitsake/scrabble_native/src/lib.rs",
    "mitsake/scrabble_native/src/board.rs",
    "mitsake/scrabble_native/src/endgame.rs",
    ".tools/macondo-v0.13.9/macondo.exe",
    ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe",
    ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.kwg",
    ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.klv2",
    ".tools/macondo-v0.13.9/data/strategy/default/models/macondo-tf/1/model.onnx",
    ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if OUT.exists():
        raise SystemExit("M672 implementation freeze already exists; do not overwrite it")
    paths = set(EXTRA)
    for historical in ("M-595_implementation_freeze.json", "M-670_source_freeze.json"):
        freeze = json.loads((EXP / historical).read_text(encoding="utf-8"))
        entries = freeze.get("files")
        if entries is None:
            entries = [{"path": key} for key in freeze.get("source_sha256", {})]
        paths.update(item["path"] for item in entries)
    files = []
    missing = []
    for name in sorted(paths):
        path = REPO / name
        if not path.is_file():
            missing.append(name)
            continue
        files.append({"path": name, "sha256": sha(path), "bytes": path.stat().st_size})
    if missing:
        raise SystemExit(f"M672 freeze missing files: {missing}")
    rustc = subprocess.run(["rustc", "--version", "--verbose"], capture_output=True, text=True, check=False)
    cargo_lock = REPO / "mitsake/scrabble_native/Cargo.lock"
    payload = {
        "experiment": "M672",
        "status": "PRE_PANEL_IMPLEMENTATION_AND_RUNTIME_FREEZE",
        "created_on": "2026-11-16",
        "scope": "champion-relative exploration/adoption diagnostic; not formal EX-182",
        "source_history_note": "M595/M596 source hashes for agents.py and ex043 runner differ from current checkout; historical source blobs are unavailable. Inference is limited to the newly frozen current implementation.",
        "stages": STAGES,
        "arms": {
            "control": {"champion_id": "champion-guarded-legacy-depth1", "candidate_pool": "equity", "candidates": 6, "trials": 4, "rollout_depth": 1},
            "treatment": {"candidate_pool": "equity4_score8_budget96", "candidates": 12, "trials": 8, "rollout_depth": 2},
            "common": {"rollout_depth_ms_cap": 1200, "reply_eval": "max_score", "rollout_utility": "legacy", "opponent_rack_model": "uniform", "exact_endgame_tile_threshold": 6, "opponent": "macondo-simming", "opponent_version": "v0.13.9+NWL23.kwg+cgp-bot", "seat_swap_pairs": False},
        },
        "environment": {"platform": platform.platform(), "python": sys.version, "rustc": rustc.stdout.strip(),
                        "cargo_lock_sha256": sha(cargo_lock)},
        "runner": "mitsake/scripts/m672_run.py",
        "analyzer": "mitsake/scripts/m672_analyze.py",
        "test_command": "cd mitsake; .venv/Scripts/python.exe -m pytest -q -o addopts= tests/test_m672_protocol.py tests/test_rust_union_candidate_parity.py and targeted E4+S8 tests in test_depth2_rollout.py",
        "files": files,
        "champion_change_authorized": False,
    }
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"experiment": "M672", "files": len(files), "freeze": str(OUT.relative_to(REPO)),
                      "sha256": sha(OUT)}, indent=2))


if __name__ == "__main__":
    main()
