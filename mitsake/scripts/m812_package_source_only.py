"""Package the exact context-bound Macondo Go source with a strict allowlist."""

from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MACONDO = ROOT / ".tools" / "macondo-v0.13.9-context-bound"
HELPER = ROOT / "mitsake" / "cmd" / "macondo-cgp-bot-v0.13.9-context-bound"
FRAND = ROOT / "mitsake" / "third_party" / "frand-seedable"
OUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "external_runs" / "M812"
ARCHIVE = OUT / "m812-source-only.zip"
MANIFEST = OUT / "m812-source-only-manifest.json"


def permitted(relative: str) -> bool:
    rel = relative.lower()
    parts = rel.split("/")
    if any(p in {".git", "data", "testdata", "fixtures", "models", "lexicons"} for p in parts):
        return False
    if rel.endswith("_test.go"):
        return False
    return rel.endswith((".go", ".mod", ".sum", "/license.md", "/license"))


def main() -> None:
    if not (MACONDO / "go.mod").is_file() or not (MACONDO / "LICENSE.md").is_file():
        raise SystemExit("pinned Macondo source or GPL license missing")
    if "module github.com/domino14/macondo" not in (MACONDO / "go.mod").read_text(encoding="utf-8"):
        raise SystemExit("unexpected Macondo module identity")
    if "v0.13.9" not in (HELPER / "go.mod").read_text(encoding="utf-8"):
        raise SystemExit("helper module is not pinned to Macondo v0.13.9")

    OUT.mkdir(parents=True, exist_ok=True)
    candidates: list[tuple[Path, str]] = []
    for path in MACONDO.rglob("*.go"):
        if path.is_file():
            candidates.append((path, "macondo-source/" + path.relative_to(MACONDO).as_posix()))
    for name in ("go.mod", "go.sum", "LICENSE.md"):
        candidates.append((MACONDO / name, "macondo-source/" + name))
    for path in HELPER.rglob("*.go"):
        candidates.append((path, "mitsake/cmd/macondo-cgp-bot-v0.13.9-context-bound/" + path.relative_to(HELPER).as_posix()))
    for name in ("go.mod", "go.sum"):
        candidates.append((HELPER / name, "mitsake/cmd/macondo-cgp-bot-v0.13.9-context-bound/" + name))
    for path in FRAND.glob("*.go"):
        candidates.append((path, "mitsake/third_party/frand-seedable/" + path.name))
    for name in ("go.mod", "LICENSE"):
        candidates.append((FRAND / name, "mitsake/third_party/frand-seedable/" + name))
    selected = sorted((p, rel) for p, rel in candidates if p.is_file() and permitted(rel))
    if not selected:
        raise SystemExit("empty source allowlist")

    records = []
    with zipfile.ZipFile(ARCHIVE, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for path, rel in selected:
            payload = path.read_bytes()
            zf.writestr(rel, payload)
            records.append({"path": rel, "size": len(payload), "sha256": hashlib.sha256(payload).hexdigest()})
    archive_sha = hashlib.sha256(ARCHIVE.read_bytes()).hexdigest()
    manifest = {
        "experiment": "M812",
        "archive": ARCHIVE.name,
        "archive_sha256": archive_sha,
        "file_count": len(records),
        "files": records,
        "macondo_module": "github.com/domino14/macondo v0.13.9 context-bound source",
        "macondo_go_source_count": sum(r["path"].startswith("macondo-source/") and r["path"].endswith(".go") for r in records),
        "excluded": ["all data and testdata trees", "lexicon tree", "fixtures", "models", "binaries", "compiled objects", "M811 module cache"],
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"archive": str(ARCHIVE), "sha256": archive_sha, "file_count": len(records), "macondo_go_source_count": manifest["macondo_go_source_count"], "size": ARCHIVE.stat().st_size, "manifest": str(MANIFEST)}, indent=2))


if __name__ == "__main__":
    main()
