from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VAULT = ROOT.parent / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = VAULT / "M-741_implementation_freeze.json"
FIXTURE_OUT = VAULT / "M-741_deterministic_public_roots.json"

SOURCES = {
    "preregistration": VAULT / "M-741_event_keyed_rollout_coupling_preregistration.md",
    "amendment01": VAULT / "M-741_preregistration_amendment01_primitive_scope.md",
    "amendment02": VAULT / "M-741_preregistration_amendment02_seedless_fixture_construction.md",
    "amendment03": VAULT / "M-741_preregistration_amendment03_fixed_deck_ensemble.md",
    "m741_coupling.py": ROOT / "scrabble_engine" / "m741_coupling.py",
    "m741_fixtures.py": ROOT / "scrabble_engine" / "m741_fixtures.py",
    "test_m741_event_keyed_coupling.py": ROOT / "tests" / "test_m741_event_keyed_coupling.py",
    "m741_validate_tier1.py": ROOT / "scripts" / "m741_validate_tier1.py",
    "m741_capture_fixtures.py": ROOT / "scripts" / "m741_capture_fixtures.py",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if OUT.exists():
        raise SystemExit("M741 implementation freeze already exists; do not overwrite")
    if FIXTURE_OUT.exists():
        raise SystemExit("M741 fixture capture exists before source freeze")
    missing = [str(path) for path in SOURCES.values() if not path.is_file()]
    if missing:
        raise SystemExit("missing frozen source(s): " + ", ".join(missing))
    payload = {
        "experiment": "M741",
        "status": "FROZEN_PRE_FIXTURE_CAPTURE",
        "family": "Compute allocation, sampling, and metareasoning",
        "sources_sha256": {name: sha256(path) for name, path in SOURCES.items()},
        "tier1_primitive_result_sha256": sha256(VAULT / "M-741_tier1_validation.json"),
        "fixture_method": "six deterministic canonical-deck rotations, no random seeds",
        "fixture_capture_invoked": False,
        "rollout_values_computed": False,
        "source_or_macondo_seeds_reserved": False,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    }
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": payload["status"], "freeze": str(OUT), "source_count": len(SOURCES)}, indent=2))


if __name__ == "__main__":
    main()
