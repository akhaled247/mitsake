"""Freeze M639 treatment, control, runtime, and opponent before collection."""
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
FILES = (
    "docs/spec/RESEARCH-DIVERSITY-POLICY.md",
    "docs/plan/benchmark-seeds.md",
    "ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-639_post_M638_research_slate.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-639_phase_aware_posterior_search_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-639_control_batch_protocol_amendment.md",
    "mitsake/scripts/m639_freeze.py",
    "mitsake/scripts/m638_collect.py",
    "mitsake/scripts/m639_collect.py",
    "mitsake/scripts/m639_analyze.py",
    "mitsake/scripts/ex043_macondo_panel.py",
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/opponent_belief.py",
    "mitsake/scrabble_engine/search_diagnostics.py",
    "mitsake/scrabble_engine/macondo_match.py",
    "mitsake/scrabble_engine/macondo_opponents.py",
    "mitsake/scrabble_engine/macondo_client.py",
    "mitsake/scrabble_engine/macondo_cgp.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/lexicon.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/rules.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_native/src/lib.rs",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/scrabble_native/src/movegen.rs",
    "mitsake/lexicons/nwl23.txt",
    "mitsake/tests/test_m639_phase_bag.py",
)
BINARIES = (
    ".tools/macondo-v0.13.9/macondo.exe",
    ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe",
    ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if Path(sys.executable).resolve() != PYTHON.resolve():
        raise SystemExit(f"wrong Python: {sys.executable}; expected {PYTHON}")
    spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    if spec is None or not spec.origin:
        raise SystemExit("cannot locate imported native extension")
    output = EXP / "M-639_implementation_freeze.json"
    if output.exists():
        raise SystemExit("refusing to overwrite M639 implementation freeze")
    frozen = []
    for relative in FILES + BINARIES:
        path = ROOT / relative
        if not path.is_file():
            raise SystemExit(f"missing frozen input: {relative}")
        frozen.append({"path": relative, "sha256": sha(path), "bytes": path.stat().st_size})
    extension = Path(spec.origin).resolve()
    frozen.append({"path": str(extension), "sha256": sha(extension), "bytes": extension.stat().st_size,
                   "kind": "imported_native_extension"})
    packages = {}
    for name in ("numpy", "scipy", "maturin"):
        try:
            packages[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            packages[name] = None
    config = {
        "experiment_id": "M-639", "status": "FROZEN_PRE_COLLECTION",
        "seeds": [20270963, 20270982], "games_per_arm": 20,
        "control": "observed_play_softmax_native_budgeted_posterior",
        "treatment": "observed_play_softmax_phase_budgeted_posterior",
        "temperatures": {"control": 3.0, "treatment_high": 6.0, "treatment_other": 3.0},
        "temperature_phase": {"observed_action_bag_minimum": 10, "current_bag_minimum": 10},
        "inference": {"particle_budget": 64, "batch_size": 64, "deadline_ms": 500,
                      "normalized_softmax": True, "deadline_aware_batch": True},
        "search": {"trials": 8, "candidates": 12, "depth": 2,
                   "rollout_depth_ms_cap": 1200, "total_decision_deadline_ms": 2500,
                   "candidate_pool": "equity_score_union", "reply_eval": "max_score",
                   "rollout_utility": "legacy"},
        "opponent": "Macondo v0.13.9 SIMMING_BOT / NWL23 / one thread",
        "helper_timeout_seconds": 1200, "arm_deadline_seconds": 7200,
        "master_seed": "db4631ec4107cabeb55b5869592f9445dc65858ef3184f1b77919cd86a8eebfe",
        "python_executable": str(Path(sys.executable).resolve()), "python": sys.version,
        "platform": platform.platform(), "packages": packages,
        "native_extension": str(extension),
        "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True,
                                    text=True, check=True).stdout.strip(),
        "frozen_files": frozen,
    }
    output.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": config["status"], "frozen_inputs": len(frozen),
                      "control": config["control"], "treatment": config["treatment"]}, indent=2))


if __name__ == "__main__":
    main()
