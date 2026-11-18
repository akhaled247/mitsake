"""Build and hash the complete M690 source/native environment before data use."""
from __future__ import annotations

import hashlib
import importlib
import importlib.util
import json
from pathlib import Path
import platform
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-690_implementation_freeze.json"

FIXED_FILES = [
    "ai-vault-scrabble/AI_Vault/experiments/M-689_post_disposition_research_slate.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-690_paired_scenario_successive_halving_preregistration.md",
    *[f"ai-vault-scrabble/AI_Vault/experiments/M-690_preregistration_amendment{n:02d}.md"
      for n in range(1, 8)],
    "ai-vault-scrabble/AI_Vault/experiments/M-690_allocator_core_validation.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-690_tier1_results.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-690_tier1_pytest.log",
    "mitsake/scrabble_engine/m690_allocator.py",
    "mitsake/scrabble_engine/m690_rollout.py",
    "mitsake/scrabble_engine/m688_public_search.py",
    "mitsake/scrabble_engine/m683_rollout.py",
    "mitsake/scrabble_engine/m683_information_mcts.py",
    "mitsake/scrabble_engine/m689_support_search.py",
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/endgame.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/rules.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/evaluate.py",
    "mitsake/scrabble_engine/lexicon.py",
    "mitsake/scrabble_engine/klv2_reader.py",
    "mitsake/scrabble_engine/kwg_reader.py",
    "mitsake/scrabble_engine/move_gen_context.py",
    "mitsake/scripts/m690_collect_positions.py",
    "mitsake/scripts/m690_freeze_cohort.py",
    "mitsake/scripts/m690_position_worker.py",
    "mitsake/scripts/m690_runtime_preflight.py",
    "mitsake/scripts/m690_evaluate_cohort.py",
    "mitsake/scripts/m690_analyze.py",
    "mitsake/scripts/m690_validate_tier1.py",
    "mitsake/scripts/m690_freeze.py",
    "mitsake/tests/test_m690_allocator.py",
    "mitsake/pyproject.toml",
    "mitsake/scrabble_native/Cargo.toml",
    "mitsake/scrabble_native/Cargo.lock",
    "mitsake/lexicons/nwl23.txt",
    ".tools/macondo-v0.13.8/data/lexica/gaddag/NWL23.klv2",
]


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite M690 implementation freeze: {OUT}")
    files = sorted(set(FIXED_FILES + [
        path.relative_to(ROOT).as_posix()
        for path in (ENGINE / "scrabble_native/src").glob("*.rs")
    ]))
    missing = [name for name in files if not (ROOT / name).is_file()]
    if missing:
        raise FileNotFoundError(f"M690 freeze inputs are missing: {missing}")

    command = [sys.executable, "-m", "maturin", "develop", "--release"]
    built = subprocess.run(command, cwd=ENGINE, capture_output=True, timeout=900)
    build_text = (built.stdout + built.stderr).decode("utf-8", errors="replace")
    if built.returncode:
        raise RuntimeError(f"M690 native release build failed ({built.returncode}):\n{build_text[-4000:]}")
    importlib.invalidate_caches()
    importlib.import_module("scrabble_native")
    spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    if spec is None or not spec.origin:
        raise RuntimeError("cannot identify the loaded scrabble_native extension binary")
    extension = Path(spec.origin).resolve()
    if extension.suffix.lower() not in {".pyd", ".so", ".dylib"}:
        raise RuntimeError(f"expected a native extension binary, got {extension}")

    def version(command_args: list[str]) -> str:
        result = subprocess.run(command_args, capture_output=True,
                                timeout=30, check=True)
        return (result.stdout + result.stderr).decode("utf-8", errors="replace").strip()

    git_head = version(["git", "rev-parse", "HEAD"])
    frozen_status = subprocess.run(
        ["git", "status", "--short", "--", *files], cwd=ROOT,
        capture_output=True, timeout=30, check=True,
    ).stdout.decode("utf-8", errors="replace")
    payload = {
        "experiment": "M690",
        "kind": "pre-pilot source, native binary, data, and runtime freeze",
        "created_local_date": "2026-11-16",
        "git_head": git_head,
        "git_status_for_frozen_inputs": frozen_status.splitlines(),
        "source_sha256": {name: _sha(ROOT / name) for name in files},
        "native_build": {
            "command": command,
            "return_code": built.returncode,
            "build_output_sha256": hashlib.sha256(build_text.encode()).hexdigest(),
            "rustc_version": version(["rustc", "--version"]),
            "cargo_version": version(["cargo", "--version"]),
            "maturin_version": version([sys.executable, "-m", "maturin", "--version"]),
        },
        "python": sys.version,
        "platform": platform.platform(),
        "native_extension": {"path": str(extension), "sha256": _sha(extension),
                             "size_bytes": extension.stat().st_size},
        "seed_frames_not_yet_invoked": {
            "tier2_pilot": [6901101, 6901300],
            "development": [6900001, 6900200],
            "heldout": [6900201, 6900400],
        },
        "external_seeds_used": False,
    }
    payload["freeze_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"freeze": str(OUT), "freeze_sha256": payload["freeze_sha256"],
                      "native_extension": payload["native_extension"],
                      "source_file_count": len(files)}, indent=2))


if __name__ == "__main__":
    main()
