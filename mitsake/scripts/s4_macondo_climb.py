"""S4 ladder driver: prefix panel + gate classification (no improvement EX)."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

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

VAULT_STATE = AI_VAULT_ROOT / "S4_ladder_state.md"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="S4 Macondo ladder prefix probe")
    parser.add_argument("--base-seed", type=int, required=True)
    parser.add_argument("--games", type=int, default=10)
    parser.add_argument("--experiment-id", required=True)
    parser.add_argument("--json-out", type=Path, required=True)
    parser.add_argument("--macondo-opponent", default="macondo-hasty")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--search-trials", type=int, default=None)
    parser.add_argument("--search-candidates", type=int, default=None)
    parser.add_argument("--search-rollout-depth", type=int, default=None)
    parser.add_argument("--search-rollout-depth-ms-cap", type=float, default=None)
    parser.add_argument(
        "--search-reply-eval",
        default=None,
        choices=("max_score", "max_equity", "equity_softmax_all", "equity_softmax_stream"),
    )
    parser.add_argument(
        "--search-rollout-utility",
        default=None,
        choices=("legacy", "equity_minus_reply_score", "root_playout_spread"),
    )
    parser.add_argument(
        "--search-candidate-pool",
        default=None,
        choices=("equity", "equity_score_union", "equity_score_union_capfill", "equity4_score8", "equity4_score8_budget96", "equity4_score8_capfill", "strategic_action_abstraction"),
    )
    parser.add_argument("--search-equity-lead-floor", type=float, default=None)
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
    if args.search_trials is not None:
        cmd.extend(["--search-trials", str(args.search_trials)])
    if args.search_candidates is not None:
        cmd.extend(["--search-candidates", str(args.search_candidates)])
    if args.search_rollout_depth is not None:
        cmd.extend(["--search-rollout-depth", str(args.search_rollout_depth)])
    if args.search_rollout_depth_ms_cap is not None:
        cmd.extend(["--search-rollout-depth-ms-cap", str(args.search_rollout_depth_ms_cap)])
    if args.search_reply_eval is not None:
        cmd.extend(["--search-reply-eval", args.search_reply_eval])
    if args.search_rollout_utility is not None:
        cmd.extend(["--search-rollout-utility", args.search_rollout_utility])
    if args.search_candidate_pool is not None:
        cmd.extend(["--search-candidate-pool", args.search_candidate_pool])
    if args.search_equity_lead_floor is not None:
        cmd.extend(["--search-equity-lead-floor", str(args.search_equity_lead_floor)])
    proc = subprocess.run(cmd, cwd=ROOT)
    if proc.returncode != 0:
        return proc.returncode

    report = json.loads(args.json_out.read_text(encoding="utf-8"))
    gate = classify_prefix_panel(report)
    print(json.dumps({"gate": gate, "mean_spread": report.get("mean_spread")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
