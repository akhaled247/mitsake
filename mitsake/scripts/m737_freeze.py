"""Freeze M737 candidate, harness, and runtime before local fixture seeds."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-737_source_freeze_v03.json"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
INPUTS = [
    "docs/spec/RESEARCH-DIVERSITY-POLICY.md",
    "CONSTRAINTS.md",
    "ai-vault-scrabble/AI_Vault/CHAMPION_REGISTRY.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-736_disposition.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-736_integrity_audit.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-737_batched_diagnostic_move_policy_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-737_tier1_validation.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-737_tier1_validation_v02.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-737_fixture_v01_disposition.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-737_fixture_v02_disposition.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-737_tier1_validation_v03.json",
    "mitsake/scrabble_engine/m737_agent.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/scrabble_engine/lexicon.py",
    "mitsake/scrabble_engine/m692_public_data.py",
    "mitsake/scrabble_engine/research_supervisor.py",
    "mitsake/scripts/m737_fixture.py",
    "mitsake/scripts/m737_freeze.py",
    "mitsake/scripts/m737_reserve.py",
    "mitsake/scripts/research_panel_runner.py",
    "mitsake/tests/test_m737_agent.py",
    "mitsake/tests/test_m736_batch_evaluator.py",
    "mitsake/scrabble_native/Cargo.toml",
    "mitsake/scrabble_native/src/lib.rs",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/scrabble_native/src/py_rng.rs",
    "mitsake/scrabble_native/src/board.rs",
    "mitsake/scrabble_native/src/movegen.rs",
    "mitsake/scrabble_native/src/game.rs",
    "mitsake/scrabble_native/src/score.rs",
    "mitsake/lexicons/nwl23.txt",
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                  ensure_ascii=True).encode("ascii")).hexdigest()


def main() -> int:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M737 source freeze")
    expected_python = (ROOT / ".venv" / "Scripts" / "python.exe").resolve()
    if Path(sys.executable).resolve() != expected_python:
        raise RuntimeError(f"run with repository venv: {expected_python}")
    prereg = (EXP / "M-737_batched_diagnostic_move_policy_preregistration.md").read_text()
    for marker in ("7370201-7370220", "exactly one common-rack 4-world batch", "1,200ms", "20296938-20296939", "paired spread >=+8"):
        if marker not in prereg:
            raise RuntimeError(f"M737 preregistration missing {marker}")
    for name in ("M-737_fixture_results_v03.json", "M-737_runtime_screen.json"):
        if (EXP / name).exists():
            raise FileExistsError(f"M737 result already exists: {name}")
    if (EXP / "M-737_fixture_reservation_v03.json").exists():
        raise FileExistsError("M737 v03 fixture reservation already exists")
    missing = [p for p in INPUTS if not (REPO / p).is_file()]
    if missing:
        raise FileNotFoundError(f"missing M737 freeze input(s): {missing}")
    native_spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    if native_spec is None or not native_spec.origin:
        raise RuntimeError("compiled native extension unavailable")
    native = Path(native_spec.origin).resolve()
    lexicon = (ROOT / "lexicons" / "nwl23.txt").resolve()
    files = [{"path": name, "bytes": (REPO / name).stat().st_size,
              "sha256": sha(REPO / name)} for name in INPUTS]
    body = {
        "experiment": "M737", "status": "FROZEN_PRE_TIER2",
        "primary_family": "Search structure and endgame solving",
        "fixture_frame": [7370201, 7370220], "decision_budget_ms": 1100.0,
        "outer_decision_cap_ms": 1200.0, "max_worlds": 4,
        "world_batch_size": 8, "local_root_quota": 6,
        "local_total_timeout_seconds": 900, "per_root_timeout_seconds": 180,
        "runtime": {"python_executable": str(expected_python),
                    "python_version": sys.version, "platform": platform.platform(),
                    "lexicon": "NWL23", "lexicon_path": str(lexicon),
                    "native_backend": "Rust", "native_extension": str(native),
                    "transition": "legal_state", "reply_model": "max_score"},
        "files": files,
        "binaries": [
            {"path": str(native.relative_to(REPO)), "bytes": native.stat().st_size,
             "sha256": sha(native)},
            {"path": str(lexicon.relative_to(REPO)), "bytes": lexicon.stat().st_size,
             "sha256": sha(lexicon)},
        ],
        "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                                    capture_output=True, text=True, check=True).stdout.strip(),
        "worktree_dirty": True,
        "interpretation": "local candidate decision feasibility only; no strength inference",
    }
    frozen = {**body, "freeze_sha256": canonical(body)}
    OUT.write_text(json.dumps(frozen, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": frozen["status"], "freeze_sha256": frozen["freeze_sha256"],
                      "file_count": len(files), "native_extension": str(native)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
