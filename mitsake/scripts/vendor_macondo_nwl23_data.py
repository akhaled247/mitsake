"""Download NWL23 Macondo lexicon data (kwg + klv2) into a Macondo data tree.

URLs match Macondo ``lexicon/download.go`` (liwords wasm/2024 publish path).
"""

from __future__ import annotations

import argparse
import sys
import urllib.error
import urllib.request
from pathlib import Path

# Same base as .tools/macondo-src/lexicon/download.go
LEXICON_FILE_URL_BASE = (
    "https://github.com/woogles-io/liwords/raw/refs/heads/master/"
    "liwords-ui/public/wasm/2024/"
)
NWL23_FILES = ("NWL23.kwg", "NWL23.klv2")
DEFAULT_MACONDO = Path(__file__).resolve().parents[2] / ".tools" / "macondo-v0.13.8"


def url_for(lexname: str, ext: str) -> str:
    return f"{LEXICON_FILE_URL_BASE}{lexname}{ext}"


def _target_path(macondo_dir: Path, filename: str) -> Path:
    return macondo_dir / "data" / "lexica" / "gaddag" / filename


def install_nwl23_data(macondo_dir: Path, *, dry_run: bool = False) -> list[Path]:
    targets = [_target_path(macondo_dir, name) for name in NWL23_FILES]
    if dry_run:
        return targets
    gaddag_dir = targets[0].parent
    gaddag_dir.mkdir(parents=True, exist_ok=True)
    for filename in NWL23_FILES:
        dest = _target_path(macondo_dir, filename)
        if dest.is_file() and dest.stat().st_size > 0:
            print(f"skip existing {dest} ({dest.stat().st_size} bytes)")
            continue
        url = url_for("NWL23", Path(filename).suffix)
        with urllib.request.urlopen(url, timeout=180) as resp:
            data = resp.read()
        dest.write_bytes(data)
        print(f"wrote {dest} ({len(data)} bytes) from {url}")
    return targets


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Vendor NWL23.kwg and NWL23.klv2 for Macondo")
    parser.add_argument("--macondo-dir", type=Path, default=DEFAULT_MACONDO)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    if not args.macondo_dir.is_dir():
        print(f"missing macondo dir: {args.macondo_dir}", file=sys.stderr)
        return 2
    try:
        paths = install_nwl23_data(args.macondo_dir, dry_run=args.dry_run)
    except urllib.error.URLError as err:
        print(f"download failed: {err}", file=sys.stderr)
        return 1
    for p in paths:
        print(p)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
