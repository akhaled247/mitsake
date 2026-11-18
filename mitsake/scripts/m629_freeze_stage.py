"""Freeze M629 collector, posterior, replay inputs, and runtime by stage."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXPERIMENTS = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FILES = [
    "ai-vault-scrabble/AI_Vault/experiments/M-629_action_conditioned_rack_posterior_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-628_post_disposition_research_slate.md",
    "docs/plan/benchmark-seeds.md",
    "mitsake/scripts/ex043_macondo_panel.py",
    "mitsake/scripts/m629_collect_action_conditioned_rack_posterior.py",
    "mitsake/scripts/m629_action_conditioned_rack_posterior.py",
    "mitsake/scripts/m629_freeze_stage.py",
    "mitsake/tests/test_m629_action_conditioned_rack_posterior.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/macondo_match.py",
    "mitsake/scrabble_engine/macondo_client.py",
    "mitsake/scrabble_engine/macondo_opponents.py",
    "mitsake/scrabble_engine/benchmark_seeds.py",
    "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/evaluate.py",
    "mitsake/scrabble_engine/lexicon.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/rules.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/lexicons/nwl23.txt",
]
EXTERNAL_FILES = [
    ".tools/macondo-v0.13.9/macondo.exe",
    ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe",
    ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in ("development", "confirmation"):
        raise SystemExit("usage: m629_freeze_stage.py development|confirmation")
    stage = sys.argv[1]
    if stage == "confirmation":
        dev_path = EXPERIMENTS / "M-629_action_conditioned_development_20270733_20270752_analysis.json"
        dev_freeze = EXPERIMENTS / "M-629_development_freeze.json"
        if not dev_path.is_file():
            raise SystemExit("development analysis is missing")
        dev = json.loads(dev_path.read_text(encoding="utf-8"))
        if dev.get("status") != "PASS_ADVANCE_TO_CONFIRMATION":
            raise SystemExit("confirmation cannot be frozen unless the development gate passed")
        if not dev_freeze.is_file():
            raise SystemExit("development freeze is missing")
    files = list(FILES + EXTERNAL_FILES)
    if stage == "confirmation":
        files.extend(
            [
                "ai-vault-scrabble/AI_Vault/experiments/M-629_development_freeze.json",
                "ai-vault-scrabble/AI_Vault/experiments/M-629_action_conditioned_development_20270733_20270752_analysis.json",
                "ai-vault-scrabble/AI_Vault/experiments/bench-external/M-629_action_conditioned_development_20270733_20270752.json",
                "ai-vault-scrabble/AI_Vault/experiments/bench-external/M-629_action_conditioned_development_20270733_20270752_turns.jsonl",
            ]
        )
    entries = []
    for relative in files:
        path = ROOT / relative
        if not path.is_file():
            raise FileNotFoundError(path)
        entries.append(
            {"path": relative, "sha256": digest(path), "bytes": path.stat().st_size}
        )
    extension_spec = importlib.util.find_spec("scrabble_native")
    if extension_spec is None or not extension_spec.origin:
        raise SystemExit("scrabble_native extension is not importable")
    extension = Path(extension_spec.origin)
    entries.append(
        {"path": str(extension), "sha256": digest(extension), "bytes": extension.stat().st_size,
         "kind": "installed_release_extension"}
    )
    seeds = [20270733, 20270752] if stage == "development" else [20270753, 20270772]
    git_head = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.strip()
    rustc = subprocess.run(["rustc", "--version"], capture_output=True, text=True, check=True).stdout.strip()
    out = {
        "experiment_id": "M-629",
        "stage": stage,
        "status": "FROZEN_PRE_COLLECTION_AND_SCORING",
        "seed_range": seeds,
        "confirmation_is_conditional": stage == "confirmation",
        "frozen_at_local_date": "2026-11-14",
        "git_head": git_head,
        "worktree_dirty": True,
        "python_executable": sys.executable,
        "python": sys.version,
        "platform": platform.platform(),
        "rustc": rustc,
        "extension_sha256": digest(extension),
        "environment": {
            "opponent": "Macondo v0.13.9 SIMMING_BOT",
            "lexicon": "NWL23",
            "helper_timeout_seconds": 12,
            "macondo_threads": 1,
            "master_seed": "db4631ec4107cabeb55b5869592f9445dc65858ef3184f1b77919cd86a8eebfe",
            "search_trials": 8,
            "search_candidates": 12,
            "rollout_depth": 2,
            "rollout_depth_ms_cap": 1200,
            "candidate_pool": "equity_score_union",
            "reply_eval": "max_score",
            "rollout_utility": "legacy",
            "depth2_objective": "spread",
            "native_warmup": True,
        },
        "posterior": {
            "eligible_action": "Macondo play consumes six tiles from a seven-tile rack",
            "prior": "count(token) / total remaining unseen tokens after subtracting the six revealed tiles",
            "likelihood": "softmax(static equity / 4) over all legal plays for each candidate rack",
            "label_boundary": "posterior gets PublicView and observed placement only; true rack used after prediction for scoring",
            "bootstrap_replicates": 20000,
            "bootstrap_seed": 629,
        },
        "frozen_files": entries,
    }
    target = EXPERIMENTS / f"M-629_{stage}_freeze.json"
    if target.exists():
        raise SystemExit(f"refusing to overwrite {target}")
    target.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": out["status"], "stage": stage, "seed_range": seeds,
                      "freeze_sha256": digest(target), "frozen_files": len(entries)}, sort_keys=True))


if __name__ == "__main__":
    main()
