"""Generic one-shot runner for frozen research panel commands.

Example:
  python scripts/research_panel_runner.py --state run.json --log run.log \
      --timeout-seconds 3600 -- python scripts/panel.py --seed 123
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.research_supervisor import supervise_panel


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", required=True, type=Path)
    parser.add_argument("--log", required=True, type=Path)
    parser.add_argument("--timeout-seconds", required=True, type=float)
    parser.add_argument("--heartbeat-seconds", type=float, default=5.0)
    parser.add_argument("--poll-seconds", type=float, default=0.2)
    parser.add_argument("--cwd", type=Path, default=Path.cwd())
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command:
        parser.error("provide a child command after --")
    state = supervise_panel(
        command, cwd=args.cwd.resolve(), state_path=args.state.resolve(),
        log_path=args.log.resolve(), timeout_seconds=args.timeout_seconds,
        heartbeat_seconds=args.heartbeat_seconds, poll_seconds=args.poll_seconds,
    )
    print(json.dumps(state, sort_keys=True))
    return 0 if state["status"] == "COMPLETE" else 1


if __name__ == "__main__":
    raise SystemExit(main())
