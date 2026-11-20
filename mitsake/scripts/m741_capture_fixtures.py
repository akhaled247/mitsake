from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from scrabble_engine.m741_fixtures import seedless_public_roots
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT.parent / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-741_deterministic_public_roots.json"


def main() -> int:
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    result = seedless_public_roots(lexicon)
    result["lexicon"] = {"name": lexicon.name, "word_count": len(lexicon)}
    result["source_sha256"] = {
        "m741_fixtures.py": hashlib.sha256((ROOT / "scrabble_engine" / "m741_fixtures.py").read_bytes()).hexdigest(),
        "m741_coupling.py": hashlib.sha256((ROOT / "scrabble_engine" / "m741_coupling.py").read_bytes()).hexdigest(),
        "m741_capture_fixtures.py": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    result["timestamp_utc"] = datetime.now(timezone.utc).isoformat()
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in ("status", "turns_processed", "roots_captured", "bag_strata_captured", "no_value_evaluations")}, indent=2))
    return 0 if result["status"] == "PASS_FIXTURE_GATE" else 1


if __name__ == "__main__":
    raise SystemExit(main())
