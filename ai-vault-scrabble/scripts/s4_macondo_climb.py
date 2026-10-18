"""S4 ladder driver: prefix panel + gate classification (no improvement EX)."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.macondo_opponents import LADDER_ORDER, MACONDO_BOT_INVENTORY
from scrabble_engine.s4_ladder_gates import classify_prefix_panel

VAULT_STATE = ROOT / "AI_Vault" / "S4_ladder_state.md"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="S4 Macondo ladder prefix probe")
    parser.add_argument("--base-seed", type=int, required=True)
    parser.add_argument("--games", type=int, default=10)
    parser.add_argument("--experiment-id", required=True)
    parser.add_argument("--json-out", type=Path, required=True)
    parser.add_argument("--macondo-opponent", default="macondo-hasty")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    if args.dry_run:
        print(json.dumps({"ladder_order": list(LADDER_ORDER), "inventory": MACONDO_BOT_INVENTORY}, indent=2))
        return 0

    cmd = [
        sys.executable,
        str(ROOT / "scripts" / "ex043_macondo_panel.py"),
        "--base-seed",
        str(args.base_seed),
        "--games",
        str(args.games),
        "--experiment-id",
        args.experiment_id,
        "--macondo-opponent",
        args.macondo_opponent,
        "--json-out",
        str(args.json_out),
    ]
    if args.overwrite:
        cmd.append("--overwrite")
    proc = subprocess.run(cmd, cwd=ROOT)
    if proc.returncode != 0:
        return proc.returncode

    report = json.loads(args.json_out.read_text(encoding="utf-8"))
    gate = classify_prefix_panel(report)
    print(json.dumps({"gate": gate, "mean_spread": report.get("mean_spread")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
