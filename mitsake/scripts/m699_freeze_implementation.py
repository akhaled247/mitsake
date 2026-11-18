"""Freeze M699 solver, collection, runtime, and native implementation."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
sys.path.insert(0, str(ENGINE))

SOURCES = (
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/endgame.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/lexicon.py",
    "mitsake/scrabble_engine/m675_exact_search.py",
    "mitsake/scrabble_engine/m675_information_set.py",
    "mitsake/scrabble_engine/m681_oracle.py",
    "mitsake/scrabble_engine/m698_search_audit.py",
    "mitsake/scrabble_engine/m699_belief_dag.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/rules.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/scrabble_native/Cargo.toml",
    "mitsake/scrabble_native/src/endgame.rs",
    "mitsake/scrabble_native/src/lib.rs",
    "mitsake/scrabble_native/src/movegen.rs",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/scripts/m699_collect_public.py",
    "mitsake/scripts/m699_freeze_cohort.py",
    "mitsake/scripts/m699_freeze_implementation.py",
    "mitsake/scripts/m699_run.py",
    "mitsake/scripts/m699_solver_worker.py",
    "mitsake/scripts/m699_validate_tier1.py",
    "mitsake/tests/test_m675_information_set.py",
    "mitsake/tests/test_m681_root_policy.py",
    "mitsake/tests/test_m698_search_audit.py",
    "mitsake/tests/test_m699_belief_dag.py",
    "ai-vault-scrabble/AI_Vault/experiments/M-699_normalized_belief_dag_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-699_preregistration_amendment_01_seed_map.md",
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    from scrabble_engine.lexicon import default_lexicon_path
    import scrabble_native.scrabble_native as native

    exp = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
    out = exp / "M-699_implementation_freeze.json"
    if out.exists():
        raise FileExistsError(f"refusing to overwrite M699 freeze: {out}")
    tier1_path = exp / "M-699_tier1_results.json"
    tier1 = json.loads(tier1_path.read_text(encoding="utf-8"))
    if tier1.get("tier1") != "PASS" or tier1.get("focused_pytest_return_code") != 0:
        raise SystemExit("M699 Tier 1 did not pass")
    extension = Path(native.__file__).resolve()
    if (str(extension) != tier1["native_extension_path"]
            or sha(extension) != tier1["native_extension_sha256"]):
        raise SystemExit("loaded native extension differs from Tier 1")
    frozen_files = [{"path": relative, "bytes": (ROOT / relative).stat().st_size,
                     "sha256": sha(ROOT / relative)} for relative in SOURCES]
    lexicon = Path(default_lexicon_path()).resolve()
    rustc = subprocess.run(["rustc", "--version"], check=True, capture_output=True,
                           text=True, timeout=15).stdout.strip()
    result = {
        "experiment": "M699", "status": "FROZEN_BEFORE_SEED_USE",
        "frozen_files": frozen_files,
        "tier1_results_sha256": sha(tier1_path),
        "python_executable": sys.executable, "python_version": sys.version,
        "platform": platform.platform(), "rustc_version": rustc,
        "native_extension_path": str(extension), "native_extension_sha256": sha(extension),
        "lexicon_path": str(lexicon), "lexicon_sha256": sha(lexicon),
        "seed_frames": {"development": [6990201, 6990500],
                        "heldout": [6991001, 6991300]},
        "solver_arms": {
            "control": "M675 exact observation-consistent fixed-action recursion, uncached",
            "treatment": "M699 exact normalized-belief DAG memoization",
            "shared": {"root_decisions": 2, "opponent": "GreedyAgent",
                       "utility": "final score spread", "root_actions": "all legal plays and pass"},
        },
        "caps": {"expansions": 250000, "seconds": 60,
                 "rss_bytes": 2147483648, "external_process_watchdog": True},
        "minimum_roots": {"development": 6, "heldout": 8},
        "seed_use_status": "NONE",
    }
    result["freeze_sha256"] = hashlib.sha256(
        json.dumps(result, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"freeze_sha256": result["freeze_sha256"],
                      "frozen_files": len(frozen_files),
                      "native_extension_sha256": result["native_extension_sha256"],
                      "lexicon_sha256": result["lexicon_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
