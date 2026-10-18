"""Export NWL23.txt from pinned Macondo NWL23.kwg (reproducible lexicon source)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.kwg_reader import KWG

DEFAULT_KWG = (
    Path(__file__).resolve().parents[2]
    / ".tools"
    / "macondo-v0.13.8"
    / "data"
    / "lexica"
    / "gaddag"
    / "NWL23.kwg"
)
DEFAULT_OUT = ROOT / "lexicons" / "nwl23.txt"


def export_wordlist(kwg_path: Path, out_path: Path) -> int:
    kwg = KWG.from_path(kwg_path)
    words = kwg.iter_words()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(words) + "\n", encoding="utf-8")
    print(f"wrote {out_path} ({len(words)} words) from {kwg_path}")
    return len(words)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Export NWL23 text word list from .kwg")
    parser.add_argument("--kwg", type=Path, default=DEFAULT_KWG)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args(argv)
    if not args.kwg.is_file():
        print(f"missing kwg: {args.kwg}", file=sys.stderr)
        return 2
    export_wordlist(args.kwg, args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
