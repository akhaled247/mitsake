"""Create or verify the immutable M675 code/configuration freeze."""
from __future__ import annotations

import hashlib
import importlib.metadata
import json
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-675_implementation_freeze.json"
FILES = [
    *sorted(Path("mitsake/scrabble_engine").glob("*.py")),
    Path("mitsake/scripts/m675_collect_states.py"),
    Path("mitsake/scripts/m675_freeze.py"),
    Path("mitsake/tests/test_m675_information_set.py"),
    Path("mitsake/pyproject.toml"),
    Path("mitsake/requirements-dev.txt"),
    Path("docs/spec/RESEARCH-DIVERSITY-POLICY.md"),
    Path("ai-vault-scrabble/AI_Vault/experiments/M-675_observation_consistent_search_preregistration.md"),
    Path("ai-vault-scrabble/AI_Vault/experiments/M-675_preregistration_amendment_01.md"),
    Path("ai-vault-scrabble/AI_Vault/experiments/M-675_preregistration_amendment_02.md"),
]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def document() -> dict:
    return {
        "experiment": "M675",
        "purpose": "exact observation-consistency diagnostic; no production integration",
        "python": platform.python_version(),
        "psutil": importlib.metadata.version("psutil"),
        "source_sha256": {str(path).replace("\\", "/"): digest(ROOT / path) for path in FILES},
        "seed_range": [6750201, 6750240],
        "development_seed_range": [6750201, 6750220],
        "heldout_seed_range": [6750221, 6750240],
        "horizon_root_decisions": 2,
        "max_expansions_per_fixture": 250000,
        "max_seconds_per_fixture": 60,
        "max_rss_bytes_per_fixture": 2 * 1024**3,
    }


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else "freeze"
    expected = document()
    if mode == "freeze":
        if FREEZE.exists():
            raise FileExistsError(f"refusing to overwrite {FREEZE}")
        encoded = json.dumps(expected, sort_keys=True, separators=(",", ":")).encode()
        expected["freeze_sha256"] = hashlib.sha256(encoded).hexdigest()
        FREEZE.write_text(json.dumps(expected, sort_keys=True, indent=2) + "\n", encoding="utf-8")
        print(expected["freeze_sha256"])
    elif mode == "verify":
        frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
        recorded = frozen.pop("freeze_sha256")
        encoded = json.dumps(frozen, sort_keys=True, separators=(",", ":")).encode()
        actual = hashlib.sha256(encoded).hexdigest()
        if actual != recorded or frozen != expected:
            raise SystemExit("M675 source/configuration freeze mismatch")
        print(recorded)
    else:
        raise SystemExit("usage: python scripts/m675_freeze.py [freeze|verify]")


if __name__ == "__main__":
    main()
