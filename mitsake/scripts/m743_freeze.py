"""Freeze M743 implementation, engine, runtime, and opponent before collection."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import platform
import sys
from pathlib import Path

import numpy
import scipy


ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-743_implementation_freeze.json"
if str(ENGINE) not in sys.path:
    sys.path.insert(0, str(ENGINE))


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    if FREEZE.exists():
        raise FileExistsError(f"refusing to overwrite M743 implementation freeze: {FREEZE}")
    split = EXP / "M-743_seed_split.json"
    reservation = EXP / "M-743_seed_reservation.json"
    if not split.is_file() or not reservation.is_file():
        raise FileNotFoundError("M743 split and seed reservation must exist before freeze")
    split_doc = json.loads(split.read_text(encoding="utf-8"))
    reservation_doc = json.loads(reservation.read_text(encoding="utf-8"))
    if (split_doc.get("status") != "FROZEN_PRE_OUTCOME"
            or reservation_doc.get("status") != "RESERVED_PRE_IMPLEMENTATION"
            or reservation_doc.get("seed_range_inclusive") != [20297080, 20297179]):
        raise ValueError("M743 split or seed reservation does not match the preregistration")

    import scrabble_native  # noqa: F401
    from scrabble_engine.lexicon import default_lexicon_path
    from scrabble_engine.macondo_opponents import require_cgp_bot_helper

    extension_spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    if extension_spec is None or extension_spec.origin is None:
        raise RuntimeError("compiled scrabble_native extension could not be resolved")
    macondo_dir = ROOT / ".tools" / "macondo-v0.13.8"
    macondo = macondo_dir / "macondo.exe"
    helper = require_cgp_bot_helper(macondo_dir)
    lexicon = default_lexicon_path().resolve()
    klv2 = macondo_dir / "data" / "lexica" / "gaddag" / "NWL23.klv2"
    binaries = {
        path.relative_to(ROOT).as_posix(): sha(path)
        for path in (macondo, helper.resolve(), lexicon, klv2,
                     Path(extension_spec.origin).resolve())
    }
    missing = [path for path in (macondo, helper, lexicon, klv2,
                                  Path(extension_spec.origin)) if not path.is_file()]
    if missing:
        raise FileNotFoundError(f"missing frozen M743 runtime inputs: {missing}")

    source_paths = set((ENGINE / "scrabble_engine").glob("*.py"))
    source_paths.update((ENGINE / "scrabble_native" / "src").glob("*.rs"))
    source_paths.update({
        ENGINE / "scrabble_native" / "Cargo.toml",
        ENGINE / "scrabble_native" / "Cargo.lock",
        ENGINE / "scripts" / "ex043_macondo_panel.py",
        ENGINE / "scripts" / "run_bench_external.py",
        ENGINE / "scripts" / "m743_freeze.py",
        ENGINE / "scripts" / "m743_collect.py",
        ENGINE / "scripts" / "m743_seed_split.py",
        ENGINE / "scripts" / "m743_prepare_dataset.py",
        ENGINE / "scripts" / "m743_fit_model.py",
        ENGINE / "scripts" / "m743_score_test.py",
        ENGINE / "tests" / "test_m743_winprob_calibration.py",
        ENGINE / "tests" / "test_m743_calibration_data.py",
        ENGINE / "pyproject.toml",
    })
    sources = {}
    for path in sorted(source_paths):
        if not path.is_file():
            raise FileNotFoundError(f"missing M743 frozen source: {path}")
        sources[path.relative_to(ROOT).as_posix()] = sha(path)
    payload = {
        "experiment_id": "M-743",
        "status": "FROZEN_PRE_COLLECTION",
        "source_sha256": sources,
        "binary_sha256": binaries,
        "seed_split_sha256": sha(split),
        "seed_reservation_sha256": sha(reservation),
        "runtime": {
            "python": sys.version,
            "platform": platform.platform(),
            "numpy": numpy.__version__,
            "scipy": scipy.__version__,
            "native_extension_path": str(Path(extension_spec.origin).resolve()),
        },
        "court": {
            "macondo_version": "v0.13.8",
            "opponent": "macondo-simming",
            "opponent_version": "v0.13.8+NWL23.kwg+cgp-bot",
            "lexicon": "NWL23",
            "native_backend": "rust",
        },
        "collection_wall_cap_seconds": 28800,
        "panel": "EX-043 with frozen EX-182 settings; 200 seat-swapped games",
        "generated_before_seed_use": True,
    }
    payload["freeze_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    FREEZE.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": payload["status"], "freeze_sha256": payload["freeze_sha256"],
                      "source_count": len(sources), "binary_count": len(binaries)}, indent=2))


if __name__ == "__main__":
    main()
