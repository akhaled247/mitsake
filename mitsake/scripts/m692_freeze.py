"""Build and hash the complete M692 source/native/data/runtime input set."""
from __future__ import annotations

import hashlib
import importlib
import importlib.metadata
import importlib.util
import json
from pathlib import Path
import platform
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-692_implementation_freeze.json"
FILES = [
    "ai-vault-scrabble/AI_Vault/experiments/M-691_disposition.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-691_post_disposition_three_family_slate.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-692_exact_low_bag_local_prediction_preregistration.md",
    *[f"ai-vault-scrabble/AI_Vault/experiments/M-692_preregistration_amendment{n:02d}.md"
      for n in range(1, 6)],
    "ai-vault-scrabble/AI_Vault/experiments/M-692_interface_audit.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-692_tier1_results.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-692_tier1_pytest.log",
    "ai-vault-scrabble/AI_Vault/experiments/M-692_tier1_initial_result_audit.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-692_tier1_retry1_amendment.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-692_tier1_retry1_results.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-692_tier1_retry1_pytest.log",
    "ai-vault-scrabble/AI_Vault/experiments/M-692_tier1_retry2_amendment.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-692_tier1_retry2_results.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-692_tier1_retry2_pytest.log",
    "ai-vault-scrabble/AI_Vault/experiments/M-680_correctness_amendment_01.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-680_exact_low_bag_composition_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-680_runtime_freeze_v2.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-679_runtime_freeze.json",
    "mitsake/scrabble_engine/m692_public_data.py",
    "mitsake/scrabble_engine/m680_composition_belief.py",
    "mitsake/scrabble_engine/exact_rack_belief.py",
    "mitsake/scrabble_engine/opponent_belief.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/rules.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/lexicon.py",
    "mitsake/scripts/m692_collect_public.py",
    "mitsake/scripts/m692_prediction_worker.py",
    "mitsake/scripts/m692_predict_public.py",
    "mitsake/scripts/m692_release_labels.py",
    "mitsake/scripts/m692_score.py",
    "mitsake/scripts/m692_validate_tier1.py",
    "mitsake/scripts/m692_validate_tier1_retry1.py",
    "mitsake/scripts/m692_validate_tier1_retry2.py",
    "mitsake/scripts/m692_freeze.py",
    "mitsake/tests/test_m692_public_data.py",
    "mitsake/tests/test_m680_exact_composition.py",
    "mitsake/tests/test_m679_shared_superrack.py",
    "mitsake/pyproject.toml",
    "mitsake/scrabble_native/Cargo.toml",
    "mitsake/scrabble_native/Cargo.lock",
    "mitsake/scrabble_native/src/lib.rs",
    "mitsake/scrabble_native/src/movegen.rs",
    "mitsake/lexicons/nwl23.txt",
    ".tools/macondo-v0.13.8/data/lexica/gaddag/NWL23.klv2",
]


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _decode(run: subprocess.CompletedProcess) -> str:
    return (run.stdout + run.stderr).decode("utf-8", errors="replace")


def main() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite M692 implementation freeze: {OUT}")
    tier1 = json.loads((EXP / "M-692_tier1_retry2_results.json").read_text(encoding="utf-8"))
    if tier1.get("status") != "PASS":
        raise RuntimeError("M692 Tier 1 must pass before implementation freeze")
    files = sorted(set(FILES + [
        path.relative_to(ROOT).as_posix()
        for path in (ENGINE / "scrabble_native/src").glob("*.rs")
    ]))
    missing = [name for name in files if not (ROOT / name).is_file()]
    if missing:
        raise FileNotFoundError(f"M692 freeze inputs missing: {missing}")
    command = [sys.executable, "-m", "maturin", "develop", "--release"]
    build = subprocess.run(command, cwd=ENGINE, capture_output=True, timeout=900)
    build_text = _decode(build)
    if build.returncode:
        raise RuntimeError(f"M692 native release build failed ({build.returncode}):\n{build_text[-4000:]}")
    importlib.invalidate_caches()
    importlib.import_module("scrabble_native")
    spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    if spec is None or not spec.origin:
        raise RuntimeError("cannot identify loaded M692 native extension")
    extension = Path(spec.origin).resolve()
    if extension.suffix.lower() not in {".pyd", ".so", ".dylib"}:
        raise RuntimeError(f"expected native extension binary, got {extension}")

    def version(args: list[str]) -> str:
        result = subprocess.run(args, cwd=ROOT, capture_output=True, timeout=30, check=True)
        return _decode(result).strip()

    head = version(["git", "rev-parse", "HEAD"])
    status = subprocess.run(["git", "status", "--short", "--", *files], cwd=ROOT,
                            capture_output=True, timeout=30, check=True)
    payload = {
        "experiment": "M692",
        "kind": "pre-collection source/native/lexicon/runtime freeze",
        "git_head": head,
        "git_status_for_frozen_inputs": _decode(status).splitlines(),
        "source_sha256": {name: _sha(ROOT / name) for name in files},
        "native_build": {
            "command": command, "return_code": build.returncode,
            "output_sha256": hashlib.sha256(build_text.encode()).hexdigest(),
            "rustc": version(["rustc", "--version"]),
            "cargo": version(["cargo", "--version"]),
            "maturin": version([sys.executable, "-m", "maturin", "--version"]),
        },
        "runtime": {"python": sys.version, "platform": platform.platform(),
                    "numpy": importlib.metadata.version("numpy")},
        "native_extension": {"path": str(extension), "sha256": _sha(extension),
                             "size_bytes": extension.stat().st_size},
        "seed_frame": [6920201, 6920240],
        "source_seeds_invoked": False,
    }
    payload["freeze_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"freeze": str(OUT), "freeze_sha256": payload["freeze_sha256"],
                      "native_extension": payload["native_extension"],
                      "source_count": len(files)}, indent=2))


if __name__ == "__main__":
    main()
