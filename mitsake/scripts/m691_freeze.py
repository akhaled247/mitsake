"""Freeze M691 preregistration, Python implementation, and Tier 1 artifacts."""
from __future__ import annotations

import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-691_implementation_freeze.json"
FILES = [
    "ai-vault-scrabble/AI_Vault/experiments/M-690_disposition.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-690_post_disposition_three_family_slate.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-691_paired_scenario_value_of_computation_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-691_preregistration_amendment01.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-691_preregistration_amendment02.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-691_tier1_results.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-691_tier1_pytest.log",
    "mitsake/scrabble_engine/m691_voc.py",
    "mitsake/tests/test_m691_voc.py",
    "mitsake/scripts/m691_synthetic.py",
    "mitsake/scripts/m691_validate_tier1.py",
    "mitsake/scripts/m691_freeze.py",
]


def main() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite M691 freeze: {OUT}")
    result = json.loads((EXP / "M-691_tier1_results.json").read_text(encoding="utf-8"))
    if result.get("status") != "PASS":
        raise RuntimeError("M691 Tier 1 must pass before freezing")
    missing = [name for name in FILES if not (ROOT / name).is_file()]
    if missing:
        raise FileNotFoundError(f"M691 freeze inputs missing: {missing}")
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                          capture_output=True, timeout=30, check=True)
    payload = {
        "experiment": "M691",
        "kind": "pre-synthetic source, implementation, and runtime freeze",
        "git_head": head.stdout.decode("utf-8", errors="replace").strip(),
        "source_sha256": {
            name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
            for name in sorted(FILES)
        },
        "runtime": {
            "python": sys.version,
            "platform": platform.platform(),
            "numpy": importlib.metadata.version("numpy"),
            "bootstrap_replicates": 10_000,
            "synthetic_draw_parameters": {
                "current_posterior": 1024,
                "predictive_scenarios": 32,
                "future_posterior_per_scenario": 128,
                "discrete_brier_posterior": 4096,
            },
        },
        "synthetic_outcomes_generated": False,
        "scrabble_source_seeds_reserved_or_used": False,
        "external_model_oracle_used": False,
    }
    payload["freeze_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"freeze": str(OUT), "freeze_sha256": payload["freeze_sha256"],
                      "source_count": len(FILES), "numpy": payload["runtime"]["numpy"]}, indent=2))


if __name__ == "__main__":
    main()
