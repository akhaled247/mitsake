"""Smoke: every CGP-bot opponent returns PLAY on a fixed opening CGP."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.macondo_client import macondo_bot_play
from scrabble_engine.macondo_opponents import (
    cgp_bot_timeout_seconds,
    iter_cgp_bot_opponents,
    require_cgp_bot_helper,
)

DEFAULT_MACONDO = Path(__file__).resolve().parents[2] / ".tools" / "macondo-v0.13.8"
OPENING_CGP = (
    "15/15/15/15/15/15/15/15/15/15/15/15/15/15/15 "
    "HAAELRN/ 0/0 0 lex ENABLE1; ld english;"
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--macondo-dir", type=Path, default=DEFAULT_MACONDO)
    parser.add_argument("--cgp", default=OPENING_CGP)
    parser.add_argument("--opponent", action="append", dest="opponents", help="subset of opponent ids")
    parser.add_argument(
        "--fast-only",
        action="store_true",
        help="exclude simming / elite bots (Track A A-8 smoke)",
    )
    args = parser.parse_args(argv)

    try:
        bot_exe = require_cgp_bot_helper(args.macondo_dir)
    except FileNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    specs = iter_cgp_bot_opponents(panel_ready_only=True, fast_only=args.fast_only)
    if args.opponents:
        want = {o.strip().lower() for o in args.opponents}
        specs = tuple(s for s in specs if s.opponent_id in want)

    failed = 0
    for spec in specs:
        timeout = cgp_bot_timeout_seconds(spec)
        try:
            plays = macondo_bot_play(
                args.cgp,
                bot_code=spec.bot_code,
                cgp_bot_exe=bot_exe,
                macondo_data_dir=args.macondo_dir,
                timeout=timeout,
            )
            print(f"OK {spec.opponent_id} bot_code={spec.bot_code} play={plays[0]!r} timeout={timeout}s")
        except Exception as exc:  # noqa: BLE001 — smoke aggregator
            failed += 1
            print(f"FAIL {spec.opponent_id} bot_code={spec.bot_code}: {exc}", file=sys.stderr)

    if failed:
        print(f"{failed}/{len(specs)} opponents failed", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
