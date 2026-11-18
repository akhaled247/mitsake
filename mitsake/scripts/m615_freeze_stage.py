"""Freeze M615 runtime, policy, and scorer inputs before one collection stage."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FILES = [
    "ai-vault-scrabble/AI_Vault/experiments/M-615_bayesian_reply_type_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-614_post_disposition_research_slate.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-565_softmax_reply_policy_confirmation_results.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-565_softmax_reply_policy_confirmation_results.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-565_implementation_freeze.json",
    "ai-vault-scrabble/AI_Vault/experiments/bench-external/M-565_macondo_simming_20269798_20games_turns.jsonl",
    "docs/plan/benchmark-seeds.md",
    "mitsake/scripts/ex043_macondo_panel.py",
    "mitsake/scripts/m615_collect_reply_type.py",
    "mitsake/scripts/m615_score_reply_type.py",
    "mitsake/scripts/m615_freeze_stage.py",
    "mitsake/scripts/m615_freeze_stage.py",
    "mitsake/scrabble_engine/macondo_match.py",
    "mitsake/scrabble_engine/macondo_client.py",
    "mitsake/scrabble_engine/macondo_opponents.py",
    "mitsake/scrabble_engine/benchmark_seeds.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_native/src/lib.rs",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/lexicons/nwl23.txt",
]
EXTERNAL_FILES = [
    ".tools/macondo-v0.13.9/macondo.exe",
    ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe",
    ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in ("development", "confirmation"):
        raise SystemExit("usage: m615_freeze_stage.py development|confirmation")
    stage = sys.argv[1]
    if stage == "confirmation":
        dev = json.loads((EXP / "M-615_reply_type_development_20270493_20270512_scoring.json").read_text(encoding="utf-8"))
        if dev.get("status") != "PASS_ADVANCE_TO_CONFIRMATION":
            raise SystemExit("confirmation cannot be frozen/launched unless the dev gate passed")
    extension_spec = importlib.util.find_spec("scrabble_native")
    if extension_spec is None or not extension_spec.origin:
        raise SystemExit("scrabble_native extension is not importable")
    paths = [ROOT / p for p in FILES] + [ROOT / p for p in EXTERNAL_FILES]
    missing = [str(p) for p in paths if not p.is_file()]
    if missing:
        raise SystemExit(f"frozen input missing: {missing}")
    entries = [
        {"path": str(path.relative_to(ROOT)), "sha256": sha(path), "bytes": path.stat().st_size}
        for path in paths
    ]
    extension = Path(extension_spec.origin)
    entries.append({"path": str(extension), "sha256": sha(extension), "bytes": extension.stat().st_size,
                    "kind": "installed_release_extension"})
    seed_range = [20270493, 20270512] if stage == "development" else [20270513, 20270532]
    git_head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    rustc = subprocess.run(["rustc", "--version"], capture_output=True, text=True, check=True).stdout.strip()
    out = {
        "experiment_id": "M-615",
        "stage": stage,
        "status": "FROZEN_PRE_COLLECTION_AND_SCORING",
        "seed_range": seed_range,
        "confirmation_is_conditional": stage == "confirmation",
        "frozen_at_local_date": "2026-11-14",
        "git_head": git_head,
        "worktree_dirty": True,
        "python_executable": sys.executable,
        "python": sys.version,
        "platform": platform.platform(),
        "rustc": rustc,
        "extension_sha256": sha(extension),
        "frozen_files": entries,
    }
    target = EXP / f"M-615_{stage}_freeze.json"
    if target.exists():
        raise SystemExit(f"refusing to overwrite {target}")
    target.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": out["status"], "stage": stage, "seed_range": seed_range,
                      "freeze_sha256": sha(target), "frozen_files": len(entries)}, indent=2))


if __name__ == "__main__":
    main()
