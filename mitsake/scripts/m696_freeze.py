"""Freeze M696 collector/scorer, model inputs and pinned runtime before seeds."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PYTHON = ENGINE / ".venv" / "Scripts" / "python.exe"
MACONDO_DIR = ROOT / ".tools" / "macondo-v0.13.9"
MACONDO_EXE = MACONDO_DIR / "macondo.exe"
BOT = ROOT / ".tools" / "macondo-cgp-bot-v0.13.9-cgo-1p2.exe"
ONNX = ROOT / ".tools" / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"
MACONDO_KWG = MACONDO_DIR / "data" / "lexica" / "gaddag" / "NWL23.kwg"
MACONDO_KLV = MACONDO_DIR / "data" / "lexica" / "gaddag" / "NWL23.klv2"
SOURCES = (
    "scripts/ex043_macondo_panel.py",
    "scripts/m696_collect.py",
    "scripts/m696_score.py",
    "scripts/m696_freeze.py",
    "scripts/m632_score_phase_policy.py",
    "scrabble_engine/macondo_match.py",
    "tests/test_m696_cross_profile.py",
)
VAULT_INPUTS = (
    "M-696_cross-profile_action-model_transfer_preregistration.md",
    "M-695_post_disposition_three_family_slate.md",
    "M-632_phase_conditioned_choice_preregistration.md",
    "M-632_confirmation_analysis.json",
)
BINARIES = {
    "macondo": MACONDO_EXE,
    "macondo_cgp_bot": BOT,
    "onnxruntime": ONNX,
    "macondo_nwl23_kwg": MACONDO_KWG,
    "macondo_nwl23_klv2": MACONDO_KLV,
    "mitsake_nwl23_text": ENGINE / "lexicons" / "nwl23.txt",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    if Path(sys.executable).resolve() != PYTHON.resolve():
        raise SystemExit(f"run using {PYTHON}")
    if (EXP / "M-696_collection_manifest.json").exists() or (EXP / "M-696_cross_profile_analysis.json").exists():
        raise SystemExit("M696 collection or analysis has already started")
    for path in BINARIES.values():
        if not path.is_file():
            raise SystemExit(f"required pinned input is missing: {path}")
    import scrabble_native
    import numpy
    from m696_collect import PANEL_ARGS, PROFILE_MAP, WALL_CAP_SECONDS

    spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    extension = str(Path(spec.origin).resolve()) if spec and spec.origin else None
    if extension is None:
        raise SystemExit("native extension cannot be located")
    frozen_files = []
    for relative in SOURCES:
        path = ENGINE / relative
        frozen_files.append({"path": str(path.relative_to(ROOT)), "sha256": sha256(path),
                             "bytes": path.stat().st_size})
    for relative in VAULT_INPUTS:
        path = EXP / relative
        frozen_files.append({"path": str(path.relative_to(ROOT)), "sha256": sha256(path),
                             "bytes": path.stat().st_size})
    binary_hashes = {name: {"path": str(path.relative_to(ROOT)), "sha256": sha256(path),
                            "bytes": path.stat().st_size}
                     for name, path in BINARIES.items()}
    extension_path = Path(extension)
    frozen_files.append({"path": str(extension_path), "sha256": sha256(extension_path),
                         "bytes": extension_path.stat().st_size})
    for symbol in ("last_depth2_root_movegen_ms", "last_depth2_cvar_diagnostics"):
        if not hasattr(scrabble_native, symbol):
            raise SystemExit(f"native extension missing export {symbol}")
    expected_profiles = {name: [base, base + 19] for name, base in PROFILE_MAP}
    if expected_profiles != {"macondo-hasty": [20296418, 20296437],
                             "macondo-simming": [20296438, 20296457]}:
        raise SystemExit("collector profile/seed constants differ from M696 preregistration")
    frozen_panel_args = [
        "--games", "20", "--search-trials", "8", "--search-candidates", "12",
        "--search-rollout-depth", "2", "--search-rollout-depth-ms-cap", "1200",
        "--search-candidate-pool", "equity_score_union", "--search-reply-eval", "max_score",
        "--search-rollout-utility", "legacy", "--search-warmup-native",
    ]
    if list(PANEL_ARGS) != frozen_panel_args or WALL_CAP_SECONDS != 3600:
        raise SystemExit("collector command or wall cap differs from M696 preregistration")
    prereg = EXP / VAULT_INPUTS[0]
    record = {
        "experiment_id": "M-696",
        "status": "FROZEN_PRE_COLLECTION",
        "frozen_at_local": "2026-11-17",
        "python_executable": str(PYTHON.resolve()),
        "python_version": sys.version,
        "platform": platform.platform(),
        "numpy_version": numpy.__version__,
        "native_extension": extension,
        "native_exports_verified": ["last_depth2_root_movegen_ms", "last_depth2_cvar_diagnostics"],
        "opponent_version": "v0.13.9+NWL23.kwg+cgp-bot",
        "profiles": expected_profiles,
        "games_per_profile": 20,
        "wall_cap_seconds": WALL_CAP_SECONDS,
        "panel_args": list(PANEL_ARGS),
        "frozen_temperatures": {"bag_count_before_ge_10": 6, "bag_count_before_lt_10": 4},
        "phase_boundary": 10,
        "bootstrap_replicates": 20000,
        "bootstrap_seed": 69620261117,
        "binary_hashes": binary_hashes,
        "frozen_files": frozen_files,
        "preregistration_sha256": sha256(prereg),
    }
    aggregate = hashlib.sha256("\n".join(
        f"{row['path']} {row['sha256']}" for row in frozen_files
    ).encode("utf-8")).hexdigest()
    record["aggregate_sha256"] = aggregate
    out = EXP / "M-696_implementation_freeze.json"
    out.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(record, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
