"""Install leave-values files so Macondo simming bots work on ENABLE1 CGP panels.

ENABLE1 has no published ``.klv2`` on the liwords CDN (Macondo ``ErrNotPublished``).
We borrow **NWL23** leave values — same pattern Macondo uses when a lexicon has no
own leaves (see ``dataloaders/leaves.go``). Relative strength vs simming is still
meaningful; absolute leave numbers are NWL-calibrated, not ENABLE-specific.
"""

from __future__ import annotations

import argparse
import sys
import urllib.request
from pathlib import Path

NWL23_LEAVES_URL = (
    "https://github.com/woogles-io/liwords/raw/refs/heads/master/"
    "liwords-ui/public/wasm/2024/NWL23.klv2"
)
DEFAULT_MACONDO = Path(__file__).resolve().parents[2] / ".tools" / "macondo-v0.13.8"


def install_leaves(macondo_dir: Path, *, dry_run: bool = False) -> list[Path]:
    gaddag_dir = macondo_dir / "data" / "lexica" / "gaddag"
    strategy_default = macondo_dir / "data" / "strategy" / "default" / "leaves.klv2"
    targets = [
        gaddag_dir / "ENABLE1.klv2",
        gaddag_dir / "enable1.klv2",
        strategy_default,
    ]
    if dry_run:
        return targets
    gaddag_dir.mkdir(parents=True, exist_ok=True)
    strategy_default.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(NWL23_LEAVES_URL, timeout=120) as resp:
        data = resp.read()
    for path in targets:
        path.write_bytes(data)
    return targets


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Vendor ENABLE1 Macondo leave files (NWL23 borrow)")
    parser.add_argument("--macondo-dir", type=Path, default=DEFAULT_MACONDO)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    if not args.macondo_dir.is_dir():
        print(f"missing macondo dir: {args.macondo_dir}", file=sys.stderr)
        return 2
    paths = install_leaves(args.macondo_dir, dry_run=args.dry_run)
    for p in paths:
        print(p)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
