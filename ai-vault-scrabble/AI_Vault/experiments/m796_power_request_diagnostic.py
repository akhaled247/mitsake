"""Bounded seedless check of M796's reversible Windows keep-awake request."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))
from m796_run_all import system_awake_request

OUT = Path(__file__).with_name("M-796_power_request_diagnostic.json")


class _ExpectedAbort(Exception):
    pass


def main() -> int:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUT}")
    started = time.perf_counter()
    with system_awake_request() as normal:
        time.sleep(0.25)
    if not normal.get("restored"):
        raise AssertionError("normal path did not restore thread execution state")

    raised: dict = {}
    try:
        with system_awake_request() as raised:
            raise _ExpectedAbort
    except _ExpectedAbort:
        pass
    if not raised.get("restored"):
        raise AssertionError("exception path did not restore thread execution state")

    result = {
        "diagnostic": "M796 reversible Windows execution-state request",
        "normal_request_and_release": normal,
        "exception_request_and_release": raised,
        "wall_seconds": time.perf_counter() - started,
        "pass": bool(
            normal.get("request_accepted")
            and normal.get("restored")
            and raised.get("request_accepted")
            and raised.get("restored")
            and normal.get("ac_line_status") == 1
        ),
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, sort_keys=True))
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
