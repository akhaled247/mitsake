"""Run search vs heuristic with champion defaults and benchmark seed guards.

See docs/plan/benchmark-seeds.md in the repo root.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.benchmark_seeds import panel_game_seeds, validate_panel_seeds

CHAMPION_CANDIDATES = 6
CHAMPION_TRIALS = 4


def _build_match_eval_cmd(args: argparse.Namespace) -> list[str]:
    cmd = [
        sys.executable,
        "-m",
        "scrabble_engine.match_eval",
        "--agent-a",
        "search",
        "--agent-b",
        "heuristic",
        "--games",
        str(args.games),
        "--seed",
        str(args.base_seed),
        "--candidates",
        str(CHAMPION_CANDIDATES),
        "--trials",
        str(CHAMPION_TRIALS),
        "--search-reply-eval",
        "max_score",
        "--search-rollout-utility",
        "legacy",
        "--search-rollout-depth",
        str(args.search_rollout_depth),
    ]
    if args.json_out:
        cmd.extend(["--json-out", str(args.json_out)])
    if args.overwrite:
        cmd.append("--overwrite")
    if args.lexicon:
        cmd.extend(["--lexicon", args.lexicon])
    return cmd


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Champion panel: search vs heuristic (6 candidates, 4 trials, "
            "max_score reply, legacy rollout, --search-rollout-depth default 1, "
            "exact endgame on)."
        )
    )
    parser.add_argument("--base-seed", type=int, required=True, help="first game seed (game i uses base_seed + i)")
    parser.add_argument("--games", type=int, default=40)
    parser.add_argument(
        "--search-rollout-depth",
        type=int,
        default=1,
        help="search rollout depth passed to match_eval (default 1)",
    )
    parser.add_argument("--json-out", type=Path, default=None)
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--lexicon", default="", help="optional lexicon path (default: engine NWL23)")
    parser.add_argument(
        "--search-engine",
        choices=("python", "rust"),
        default=None,
        help="set SCRABBLE_ENGINE for the match_eval child (rust => native movegen on champion path; default: inherit environment)",
    )
    parser.add_argument(
        "--native-movegen",
        action="store_true",
        help="set SCRABBLE_NATIVE=1 for the match_eval child (reply max-score helpers)",
    )
    args = parser.parse_args(argv)

    err = validate_panel_seeds(args.base_seed, args.games)
    if err:
        print(err, file=sys.stderr)
        return 2

    cmd = _build_match_eval_cmd(args)
    env = os.environ.copy()
    if args.search_engine is not None:
        env["SCRABBLE_ENGINE"] = args.search_engine
    if args.native_movegen:
        env["SCRABBLE_NATIVE"] = "1"
    started = time.perf_counter()
    result = subprocess.run(cmd, cwd=ROOT, env=env)
    elapsed = time.perf_counter() - started
    print(f"wall_seconds={elapsed:.3f}")
    return int(result.returncode)


if __name__ == "__main__":
    raise SystemExit(main())
