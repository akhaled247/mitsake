"""Create the M811 source-only Colab preflight archive from an explicit allowlist."""

from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "external_runs" / "M811"
ARCHIVE = OUT / "m811-source.zip"
MANIFEST = OUT / "m811-source-manifest.json"


def allowed(path: Path) -> bool:
    rel = path.relative_to(ROOT).as_posix().lower()
    parts = rel.split("/")
    if any(p in {".git", ".venv", ".tools", "lexicons", "data", "datasets", "fixtures"} for p in parts):
        return False
    if path.suffix.lower() in {".kwg", ".klv2", ".exe", ".dll", ".pyd", ".so", ".dylib", ".parquet", ".sqlite", ".db"}:
        return False
    return True


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    candidates: set[Path] = set()
    for pattern in ("*.py",):
        candidates.update((ROOT / "mitsake" / "scrabble_engine").rglob(pattern))
    candidates.update((ROOT / "mitsake" / "scrabble_native").rglob("*.rs"))
    candidates.update((ROOT / "mitsake" / "scrabble_native").glob("Cargo.toml"))
    candidates.update((ROOT / "mitsake" / "scrabble_native").glob("Cargo.lock"))
    candidates.update((ROOT / "mitsake" / "scrabble_native").glob("build.rs"))
    candidates.update((ROOT / "mitsake" / "cmd" / "macondo-cgp-bot-v0.13.9-context-bound").rglob("*.go"))
    candidates.update((ROOT / "mitsake" / "cmd" / "macondo-cgp-bot-v0.13.9-context-bound").glob("go.mod"))
    candidates.update((ROOT / "mitsake" / "cmd" / "macondo-cgp-bot-v0.13.9-context-bound").glob("go.sum"))
    candidates.update((ROOT / "mitsake" / "third_party" / "frand-seedable").glob("*.go"))
    candidates.update((ROOT / "mitsake" / "third_party" / "frand-seedable").glob("go.mod"))
    candidates.update((ROOT / "mitsake" / "third_party" / "frand-seedable").glob("LICENSE"))
    candidates.update(
        {
            ROOT / "mitsake" / "pyproject.toml",
            ROOT / "mitsake" / "README.md",
            ROOT / "mitsake" / "scripts" / "ex043_macondo_panel.py",
            ROOT / "mitsake" / "scripts" / "run_bench_external.py",
        }
    )
    files = sorted(p for p in candidates if p.is_file() and allowed(p))
    if not files:
        raise SystemExit("allowlist unexpectedly produced an empty archive")

    records = []
    with zipfile.ZipFile(ARCHIVE, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for path in files:
            rel = path.relative_to(ROOT).as_posix()
            payload = path.read_bytes()
            zf.writestr(rel, payload)
            records.append({"path": rel, "size": len(payload), "sha256": hashlib.sha256(payload).hexdigest()})
    archive_sha = hashlib.sha256(ARCHIVE.read_bytes()).hexdigest()
    manifest = {
        "experiment": "M811",
        "archive": ARCHIVE.name,
        "archive_sha256": archive_sha,
        "file_count": len(records),
        "files": records,
        "excluded_classes": ["lexicon assets", "Macondo source/data/binaries", "match artifacts", "seed ledgers", "build outputs", "virtual environments"],
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"archive": str(ARCHIVE), "archive_sha256": archive_sha, "file_count": len(records), "size": ARCHIVE.stat().st_size, "manifest": str(MANIFEST)}, indent=2))


if __name__ == "__main__":
    main()
