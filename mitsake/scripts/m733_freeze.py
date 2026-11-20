"""Freeze M733 implementation, data, and analysis before source-seed use."""
from __future__ import annotations

import hashlib
import importlib.metadata
import importlib.util
import json
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-733_implementation_freeze.json"
INPUTS = [
    "docs/spec/RESEARCH-DIVERSITY-POLICY.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-732_disposition.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-732_post_disposition_three_family_slate.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-733_disagreement_directed_position_discovery_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-733_tier1_validation.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-733_tier2_fixture_7330002.json",
    "mitsake/scripts/m733_disagreement.py",
    "mitsake/scripts/m733_preflight.py",
    "mitsake/scripts/m733_collect.py",
    "mitsake/scripts/m733_freeze.py",
    "mitsake/scripts/m733_reserve.py",
    "mitsake/tests/test_m733_disagreement.py",
    "mitsake/scripts/m377_paired_sequential_move_identification.py",
    "mitsake/scripts/m310_candidate_audit.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/lexicon.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/scrabble_native/Cargo.toml",
    "mitsake/scrabble_native/src/lib.rs",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/lexicons/nwl23.txt",
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                  ensure_ascii=True).encode("ascii")).hexdigest()


def main() -> int:
    if OUT.exists():
        raise SystemExit("refusing to overwrite M733 implementation freeze")
    expected_python = (ROOT / ".venv" / "Scripts" / "python.exe").resolve()
    if Path(sys.executable).resolve() != expected_python:
        raise SystemExit(f"run from repository venv: {expected_python}")
    source_frame = range(7330201, 7330601)
    if len(source_frame) != 400 or source_frame.start != 7330201:
        raise SystemExit("M733 source frame drift")
    for name in (
        "M-733_public_cohort.json", "M-733_pilot_scores.json",
        "M-733_holdout_results.json", "M-733_analysis.json",
    ):
        if (EXP / name).exists():
            raise SystemExit(f"M733 output already exists before freeze: {name}")
    for fixture_seed in (7330001, 7330002):
        if fixture_seed in source_frame:
            raise SystemExit("M733 fixture/source seed collision")
    missing = [name for name in INPUTS if not (REPO / name).is_file()]
    if missing:
        raise SystemExit(f"missing M733 freeze input: {missing}")

    sys.path.insert(0, str(ROOT))
    from scripts.m733_disagreement import (  # noqa: E402
        candidate0_holdout_regret,
        pilot_disagreement,
        select_cohorts,
    )
    if pilot_disagreement([[0.0] * 8 for _ in range(12)])["pilot_choice"] != 0:
        raise SystemExit("M733 pure-mechanism smoke failed")
    if candidate0_holdout_regret([[0.0] * 256 for _ in range(12)])["holdout_oracle"] != 0:
        raise SystemExit("M733 holdout smoke failed")
    if len(select_cohorts([
        {"seed": i, "game_index": 0, "disagreement_gap": float(i)}
        for i in range(60)
    ])["random"]) != 20:
        raise SystemExit("M733 cohort selection smoke failed")

    native_spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    if native_spec is None or not native_spec.origin:
        raise SystemExit("compiled native extension cannot be resolved")
    native = Path(native_spec.origin).resolve()
    lexicon = (ROOT / "lexicons" / "nwl23.txt").resolve()
    files = [{"path": name, "bytes": (REPO / name).stat().st_size,
              "sha256": sha(REPO / name)} for name in INPUTS]
    packages = {}
    for package in ("numpy", "maturin"):
        try:
            packages[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            packages[package] = None
    rustc = subprocess.run(["rustc", "--version"], capture_output=True,
                           text=True, check=True).stdout.strip()
    body = {
        "experiment": "M733", "status": "FROZEN_PRE_COLLECTION",
        "primary_family": "Other: adversarial diagnostic position generation",
        "family_streak": 1,
        "source_frame": [source_frame.start, source_frame.stop - 1],
        "required_roots": 60, "mined_roots": 20, "random_roots": 20,
        "candidate_count": 12, "pilot_worlds": 8, "holdout_worlds": 256,
        "pilot_calls_per_root": 96, "holdout_calls_per_selected_root": 3072,
        "random_selection_seed": 7331900, "bootstrap_seed": 7331901,
        "root_timeout_seconds": 180, "total_timeout_seconds": 7200,
        "fixture_seeds_retired": [7330001, 7330002],
        "python_executable": str(expected_python), "python_version": sys.version,
        "platform": platform.platform(), "rustc": rustc, "packages": packages,
        "lexicon_path": str(lexicon), "lexicon_bytes": lexicon.stat().st_size,
        "lexicon_sha256": sha(lexicon),
        "native_extension": str(native), "native_bytes": native.stat().st_size,
        "native_sha256": sha(native),
        "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                                    capture_output=True, text=True, check=True).stdout.strip(),
        "worktree_dirty": True, "frozen_files": files,
        "source_states_public_only": True,
        "outcome_limit": "diagnostic enrichment under the frozen 12-action depth-2 evaluator; no strength claim",
    }
    payload = {**body, "freeze_sha256": canonical_sha(body)}
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": payload["status"],
                      "freeze_sha256": payload["freeze_sha256"],
                      "input_count": len(files) + 2,
                      "native_extension": str(native)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
