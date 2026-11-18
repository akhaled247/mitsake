"""Verify the immutable inputs recorded for M649 before collection or scoring."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FREEZE = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-649_implementation_freeze.json"


def verify() -> list[str]:
    manifest = json.loads(FREEZE.read_text(encoding="utf-8"))
    failures = []
    for item in manifest["files"]:
        path = ROOT / item["path"]
        if not path.is_file():
            failures.append(f"missing: {item['path']}")
            continue
        content = path.read_bytes()
        digest = hashlib.sha256(content).hexdigest()
        if digest != item["sha256"] or len(content) != item["bytes"]:
            failures.append(f"hash/size mismatch: {item['path']}")
    return failures


def main() -> None:
    failures = verify()
    print(json.dumps({"freeze_verified": not failures, "failures": failures}, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
