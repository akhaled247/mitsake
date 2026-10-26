"""Micro-benchmark EX-166/178 court: median ms/decision Python vs rust union depth-2."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

import argparse
import json
import os
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.search_benchmark import build_after_one_greedy_opening
from scripts.profile_search_three_positions import _empty_bag_above_exact_cap

EX166_CANDIDATES = 8
EX166_TRIALS = 8
EX166_ROLLOUT_DEPTH = 2
EX166_MS_CAP = 1200.0
EX166_POOL = "equity_score_union"


def _git_head() -> str | None:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            capture_output=True,
            text=True,
            check=False,
            cwd=ROOT.parent,
        )
        if out.returncode == 0:
            return out.stdout.strip()
    except OSError:
        return None
    return None


def _court_agent(seed: int) -> SearchAgent:
    return SearchAgent(
        seed=seed,
        candidates=EX166_CANDIDATES,
        trials=EX166_TRIALS,
        rollout_depth=EX166_ROLLOUT_DEPTH,
        rollout_depth_ms_cap=EX166_MS_CAP,
        candidate_pool=EX166_POOL,
        reply_eval="max_score",
        rollout_utility="legacy",
        reject_score_sacrifice_override=True,
    )


def _opening_path() -> Path:
    return AI_VAULT_ROOT / "experiments" / "sample_opening.json"


def _positions(lexicon) -> list[tuple[str, Game]]:
    opening_path = _opening_path()
    opening = build_after_one_greedy_opening(opening_path, lexicon)
    crowded = build_after_one_greedy_opening(opening_path, lexicon)
    return [
        ("opening_after_greedy", opening),
        ("crowded_midgame", crowded),
        ("empty_bag_rollout", _empty_bag_above_exact_cap(lexicon)),
    ]


def _bench_backend(
    *,
    use_rust: bool,
    repeats: int,
    lexicon,
) -> dict:
    prev = os.environ.get("SCRABBLE_ENGINE")
    os.environ["SCRABBLE_ENGINE"] = "rust" if use_rust else "python"
    try:
        per_decision_ms: list[float] = []
        positions = _positions(lexicon)
        for rep in range(repeats):
            for _name, game in positions:
                agent = _court_agent(1000 + rep)
                view = game.public_view(0)
                started = time.perf_counter()
                agent.choose(view)
                elapsed_ms = (time.perf_counter() - started) * 1000.0
                per_decision_ms.append(elapsed_ms)
        return {
            "backend": "rust" if use_rust else "python",
            "decisions": len(per_decision_ms),
            "median_ms_per_decision": round(statistics.median(per_decision_ms), 3),
            "mean_ms_per_decision": round(statistics.mean(per_decision_ms), 3),
        }
    finally:
        if prev is None:
            os.environ.pop("SCRABBLE_ENGINE", None)
        else:
            os.environ["SCRABBLE_ENGINE"] = prev


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Union court micro-bench (M-75)")
    parser.add_argument("--repeats", type=int, default=5, help="repeats per fixture position")
    parser.add_argument("--json-out", type=Path, default=None)
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    args = parser.parse_args(argv)

    lexicon = get_cached_lexicon(args.lexicon)
    py = _bench_backend(use_rust=False, repeats=args.repeats, lexicon=lexicon)
    rust = _bench_backend(use_rust=True, repeats=args.repeats, lexicon=lexicon)
    ratio = py["median_ms_per_decision"] / rust["median_ms_per_decision"]
    payload = {
        "court": {
            "candidates": EX166_CANDIDATES,
            "trials": EX166_TRIALS,
            "rollout_depth": EX166_ROLLOUT_DEPTH,
            "rollout_depth_ms_cap": EX166_MS_CAP,
            "candidate_pool": EX166_POOL,
        },
        "git_revision": _git_head(),
        "python": py,
        "rust": rust,
        "median_speedup_python_over_rust": round(ratio, 3),
        "oq_t1_micro_pass": ratio >= 1.3,
    }
    text = json.dumps(payload, indent=2)
    print(text)
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
