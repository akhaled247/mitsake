"""Create the immutable source/runtime/command freeze for M666."""

from __future__ import annotations

import hashlib
import json
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-666_implementation_freeze_retry1.json"
DATA = ROOT / "ai-vault-scrabble/AI_Vault/experiments/bench-external"
PYTHON = ROOT / "mitsake/.venv/Scripts/python.exe"
MACONDO_DIR = ROOT / ".tools/macondo-v0.13.9"
BASE_SEED = 20296028


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def record(path: Path) -> dict:
    if not path.is_file():
        raise FileNotFoundError(path)
    return {
        "path": path.relative_to(ROOT).as_posix(),
        "sha256": digest(path),
        "bytes": path.stat().st_size,
    }


def main() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to replace {OUT}")
    files = [
        "mitsake/scripts/ex043_macondo_panel.py",
        "mitsake/scripts/run_bench_external.py",
        "mitsake/scripts/m666_analyze.py",
        "mitsake/scripts/m666_freeze.py",
        "mitsake/scripts/m666_run.py",
        "mitsake/scrabble_engine/agents.py",
        "mitsake/scrabble_engine/benchmark_seeds.py",
        "mitsake/scrabble_engine/board.py",
        "mitsake/scrabble_engine/game.py",
        "mitsake/scrabble_engine/lexicon.py",
        "mitsake/scrabble_engine/macondo_match.py",
        "mitsake/scrabble_engine/macondo_opponents.py",
        "mitsake/scrabble_engine/move_gen_context.py",
        "mitsake/scrabble_engine/moves.py",
        "mitsake/scrabble_engine/macondo_move.py",
        "mitsake/scrabble_engine/native_bridge.py",
        "mitsake/scrabble_engine/search_diagnostics.py",
        "mitsake/tests/test_m666_analyze.py",
        "mitsake/pyproject.toml",
        "ai-vault-scrabble/AI_Vault/experiments/M-666_threshold8_compute_matched_strength_preregistration.md",
        "ai-vault-scrabble/AI_Vault/experiments/M-665_post_disposition_three_family_slate.md",
        "ai-vault-scrabble/AI_Vault/experiments/M-665_disposition.md",
        "ai-vault-scrabble/AI_Vault/experiments/M-595_adaptive_e4s8_ex182_confirmation_preregistration.md",
        "ai-vault-scrabble/AI_Vault/experiments/M-595_implementation_freeze.json",
        "ai-vault-scrabble/AI_Vault/experiments/M-666_implementation_freeze.json",
        "ai-vault-scrabble/AI_Vault/experiments/M-666_implementation_freeze_corrected.json",
        "ai-vault-scrabble/AI_Vault/experiments/M-666_freeze_correction_amendment.md",
        "ai-vault-scrabble/AI_Vault/experiments/M-666_freeze_correction2_amendment.md",
        "docs/plan/benchmark-seeds.md",
    ]
    files.extend(
        path.relative_to(ROOT).as_posix()
        for path in sorted((ROOT / "mitsake/scrabble_native/src").glob("*.rs"))
    )
    runtime = [
        PYTHON,
        ROOT / "mitsake/.venv/Lib/site-packages/scrabble_native/scrabble_native.cp313-win_amd64.pyd",
        ROOT / ".tools/macondo-v0.13.9/macondo.exe",
        ROOT / ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe",
        MACONDO_DIR / "data/lexica/gaddag/NWL23.kwg",
        MACONDO_DIR / "data/lexica/gaddag/NWL23.klv2",
        MACONDO_DIR / "data/strategy/default/models/macondo-tf/1/model.onnx",
        ROOT / ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
    ]
    source_hashes = [record(ROOT / rel) for rel in files]
    runtime_hashes = [record(path) for path in runtime]
    common = [
        "--base-seed", str(BASE_SEED), "--games", "40", "--seat-swap-pairs",
        "--macondo-dir", str(MACONDO_DIR), "--macondo-opponent", "macondo-simming",
        "--search-warmup-native", "--search-trials", "8", "--search-candidates", "12",
        "--search-rollout-depth", "2", "--search-rollout-depth-ms-cap", "1200",
        "--search-depth2-objective", "spread", "--search-depth2-transition", "legacy",
        "--search-depth2-rack-sampling", "uniform", "--search-clock-policy", "flat",
        "--search-depth2-allocator", "uniform", "--search-opponent-rack-model", "uniform",
        "--search-reply-eval", "max_score", "--search-rollout-utility", "legacy",
        "--search-candidate-pool", "equity4_score8_budget96",
        "--search-total-decision-deadline-ms", "2000",
        "--search-cooperative-movegen-deadline", "--search-decision-deadline-reserve-ms", "50",
    ]
    commands = {}
    for arm, threshold in (("control", 6), ("treatment", 8)):
        out_json = DATA / f"M-666_{arm}_20296028_40games.json"
        out_turns = DATA / f"M-666_{arm}_20296028_40games_turns.jsonl"
        if out_json.exists() or out_turns.exists():
            raise FileExistsError(f"M666 output exists; seed block cannot be silently reused: {out_json}")
        commands[arm] = [
            str(PYTHON), "mitsake/scripts/ex043_macondo_panel.py", *common,
            "--search-exact-endgame-tile-threshold", str(threshold),
            "--experiment-id", f"M-666-{arm}", "--json-out", str(out_json),
            "--turn-jsonl-out", str(out_turns),
        ]
    OUT.write_text(json.dumps({
        "experiment_id": "M-666",
        "status": "CORRECTED_FROZEN_BEFORE_OUTCOME_ACCESS",
        "supersedes_freeze_sha256": digest(ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-666_implementation_freeze_corrected.json"),
        "created_utc": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
        "seeds": list(range(BASE_SEED, BASE_SEED + 20)),
        "games_per_arm": 40,
        "seat_swap_pairs": True,
        "combined_wall_cap_seconds": 7200,
        "source_hashes": source_hashes,
        "runtime_hashes": runtime_hashes,
        "python_version": sys.version,
        "platform": platform.platform(),
        "commands": commands,
        "outcomes_read": False,
    }, indent=2) + "\n", encoding="utf-8")
    print(f"frozen {OUT}")


if __name__ == "__main__":
    main()
