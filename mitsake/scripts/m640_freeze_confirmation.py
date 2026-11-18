"""Freeze M640 confirmation scripts, fixed gamma, data, and runtime before collection."""
from __future__ import annotations

import hashlib
import importlib.metadata
import importlib.util
import json
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
PYTHON = ENGINE / ".venv/Scripts/python.exe"
TARGET = EXP / "M-640_confirmation_freeze.json"
FILES = (
    "docs/spec/RESEARCH-DIVERSITY-POLICY.md", "docs/plan/benchmark-seeds.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-640_leave_value_choice_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-640_seed_reservation.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-640_development_results.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-640_development_analysis.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-640_development_freeze_v2.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-640_analysis_freeze.json",
    "mitsake/scripts/m640_freeze_confirmation.py", "mitsake/scripts/m640_collect_confirmation.py",
    "mitsake/scripts/m640_score_confirmation.py", "mitsake/scripts/m632_score_phase_policy.py",
    "mitsake/scrabble_engine/macondo_match.py", "mitsake/scrabble_engine/macondo_opponents.py",
    "mitsake/scrabble_engine/macondo_client.py", "mitsake/scrabble_engine/macondo_cgp.py",
    "mitsake/scrabble_engine/board.py", "mitsake/scrabble_engine/evaluate.py",
    "mitsake/scrabble_engine/klv2_reader.py", "mitsake/scrabble_engine/lexicon.py",
    "mitsake/scrabble_engine/moves.py", "mitsake/scrabble_engine/rules.py",
    "mitsake/scrabble_engine/tiles.py", "mitsake/lexicons/nwl23.txt",
    ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.klv2",
    ".tools/macondo-v0.13.9/macondo.exe", ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe",
    ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if Path(sys.executable).resolve() != PYTHON.resolve():
        raise SystemExit(f"wrong Python: {sys.executable}; expected {PYTHON}")
    import scrabble_native
    for name in ("last_depth2_root_movegen_ms", "last_depth2_cvar_diagnostics"):
        if not hasattr(scrabble_native, name):
            raise SystemExit(f"native extension missing required export {name}")
    spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    if spec is None or not spec.origin:
        raise SystemExit("cannot resolve imported native extension")
    dev = json.loads((EXP / "M-640_development_analysis.json").read_text(encoding="utf-8"))
    if dev.get("status") != "PASS_VALIDATION_ADVANCE":
        raise SystemExit("development gate did not authorize confirmation")
    gamma = float(dev["selected_gamma"])
    if TARGET.exists():
        raise SystemExit("refusing to overwrite M640 confirmation freeze")
    missing = [name for name in FILES if not (ROOT / name).is_file()]
    if missing:
        raise SystemExit(f"missing confirmation inputs: {missing}")
    entries = [{"path": name, "sha256": sha(ROOT / name), "bytes": (ROOT / name).stat().st_size}
               for name in FILES]
    extension = Path(spec.origin).resolve()
    entries.append({"path": str(extension), "sha256": sha(extension), "bytes": extension.stat().st_size,
                    "kind": "imported_native_extension"})
    packages = {}
    for name in ("numpy", "scipy", "maturin"):
        try:
            packages[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            packages[name] = None
    frozen = {
        "experiment_id": "M-640", "stage": "confirmation", "status": "FROZEN_PRE_COLLECTION",
        "seed_range": [20271043, 20271062], "games": 20, "max_turns": 16,
        "deadline_seconds": 1800, "macondo_helper_timeout_seconds": 12,
        "selected_gamma": gamma, "baseline_gamma": 1.0, "temperature": 6.0,
        "development_analysis_sha256": sha(EXP / "M-640_development_analysis.json"),
        "python_executable": str(Path(sys.executable).resolve()), "python": sys.version,
        "platform": platform.platform(), "packages": packages,
        "native_extension": str(extension),
        "opponent": "Macondo v0.13.9 SIMMING_BOT / NWL23 / one thread",
        "environment": {"SCRABBLE_ENGINE": "rust", "EX043_OPPONENT_VERSION": "v0.13.9+NWL23.kwg+cgp-bot",
                        "MACONDO_DEFAULT_LEXICON": "NWL23", "MACONDO_CGP_BOT_TIMEOUT_SIM": "12",
                        "MACONDO_BOT_SIM_THREADS": "1",
                        "MACONDO_BOT_MASTER_SEED": "db4631ec4107cabeb55b5869592f9445dc65858ef3184f1b77919cd86a8eebfe"},
        "search": {"trials": 8, "candidates": 12, "depth": 2, "rollout_cap_ms": 1200,
                   "candidate_pool": "equity_score_union", "reply_eval": "max_score",
                   "rollout_utility": "legacy"},
        "bootstrap": {"replicates": 20000, "seed": 64050001}, "frozen_files": entries,
    }
    TARGET.write_text(json.dumps(frozen, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"freeze": str(TARGET.relative_to(ROOT)), "sha256": sha(TARGET),
                      "selected_gamma": gamma, "frozen_inputs": len(entries)}, indent=2))


if __name__ == "__main__":
    main()
