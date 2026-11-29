"""Package Python source only for the asset-free M814 helper launch check."""

from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "external_runs" / "M814"
ARCHIVE = OUT / "m814-python-source.zip"
MANIFEST = OUT / "m814-python-source-manifest.json"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    source = ROOT / "mitsake" / "scrabble_engine"
    files = sorted(source.rglob("*.py"))
    records = []
    with zipfile.ZipFile(ARCHIVE, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for path in files:
            rel = "scrabble_engine/" + path.relative_to(source).as_posix()
            payload = path.read_bytes()
            zf.writestr(rel, payload)
            records.append({"path": rel, "size": len(payload), "sha256": hashlib.sha256(payload).hexdigest()})
    archive_hash = hashlib.sha256(ARCHIVE.read_bytes()).hexdigest()
    manifest = {"experiment": "M814", "archive": ARCHIVE.name, "archive_sha256": archive_hash, "file_count": len(records), "files": records, "scope": "mitsake/scrabble_engine Python source only; no data or lexicon assets"}
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"archive": str(ARCHIVE), "sha256": archive_hash, "file_count": len(records), "size": ARCHIVE.stat().st_size, "manifest": str(MANIFEST)}, indent=2))


if __name__ == "__main__":
    main()
