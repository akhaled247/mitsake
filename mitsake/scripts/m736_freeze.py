"""Freeze M736 batch evaluator sources and runtime before fixture reservation."""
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
OUT = EXP / "M-736_source_freeze.json"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
INPUTS = [
    "docs/spec/RESEARCH-DIVERSITY-POLICY.md",
    "CONSTRAINTS.md",
    "ai-vault-scrabble/AI_Vault/CHAMPION_REGISTRY.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-735_post_disposition_three_family_slate.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-736_shared_frontier_batch_evaluator_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-736_tier1_validation.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-735_disposition.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-735_integrity_audit.json",
    "mitsake/scripts/m736_fixture.py",
    "mitsake/scripts/m736_freeze.py",
    "mitsake/scripts/m736_reserve.py",
    "mitsake/scripts/m735_discovery.py",
    "mitsake/scripts/m377_paired_sequential_move_identification.py",
    "mitsake/scripts/m310_candidate_audit.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/research_supervisor.py",
    "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/scrabble_engine/lexicon.py",
    "mitsake/scrabble_native/Cargo.toml",
    "mitsake/scrabble_native/src/lib.rs",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/scrabble_native/src/movegen.rs",
    "mitsake/scrabble_native/src/board.rs",
    "mitsake/scrabble_native/src/py_rng.rs",
    "mitsake/scrabble_native/src/game.rs",
    "mitsake/scrabble_native/src/score.rs",
    "mitsake/scrabble_native/src/trie.rs",
    "mitsake/tests/test_m736_batch_evaluator.py",
    "mitsake/lexicons/nwl23.txt",
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                  ensure_ascii=True).encode("ascii")).hexdigest()


def main() -> int:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M736 source freeze")
    expected_python = (ROOT / ".venv" / "Scripts" / "python.exe").resolve()
    if Path(sys.executable).resolve() != expected_python:
        raise RuntimeError(f"run with repository venv: {expected_python}")
    prereg = (EXP / "M-736_shared_frontier_batch_evaluator_preregistration.md").read_text()
    for text in ("7360001-7360020", "1.25x", "bit-identical", "900s aggregate"):
        if text not in prereg:
            raise RuntimeError(f"preregistration missing frozen requirement {text}")
    for output in ("M-736_fixture_roots.json", "M-736_tier2_results.json"):
        if (EXP / output).exists():
            raise FileExistsError(f"M736 output exists before freeze: {output}")
    if (EXP / "M-736_fixture_reservation.json").exists():
        raise FileExistsError("M736 fixture reservation already exists")
    missing = [name for name in INPUTS if not (REPO / name).is_file()]
    if missing:
        raise FileNotFoundError(f"missing M736 freeze input(s): {missing}")
    native_spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    if native_spec is None or not native_spec.origin:
        raise RuntimeError("compiled Rust extension unavailable")
    native = Path(native_spec.origin).resolve()
    lexicon = (ROOT / "lexicons" / "nwl23.txt").resolve()
    files = [{"path": name, "bytes": (REPO / name).stat().st_size,
              "sha256": sha(REPO / name)} for name in INPUTS]
    body = {
        "experiment": "M736", "status": "FROZEN_PRE_TIER2",
        "primary_family": "Search structure and endgame solving",
        "secondary_family": "Runtime optimization",
        "fixture_frame": [7360001, 7360020], "root_quota": 6,
        "branch_quotas": {"low": 2, "medium": 2, "high": 2},
        "candidates_per_root": 12, "common_worlds_per_root": 8,
        "timed_rounds": 3, "root_timeout_seconds": 180,
        "total_timeout_seconds": 900,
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
        "interpretation": "exact fixed-world evaluator feasibility/performance only; no strength inference",
    }
    frozen = {**body, "freeze_sha256": canonical(body)}
    OUT.write_text(json.dumps(frozen, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": frozen["status"], "freeze_sha256": frozen["freeze_sha256"],
                      "file_count": len(files), "native_extension": str(native)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
