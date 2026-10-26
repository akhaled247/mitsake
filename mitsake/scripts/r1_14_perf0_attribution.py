"""R1-14 PERF-0: champion choose wall attribution (root / reply / exact / other)."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent, rust_engine_enabled
from scrabble_engine.endgame import public_view_exact_eligible
from scrabble_engine.game import Game
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.match_eval import play_series_recorded
from scrabble_engine.moves import generate_plays, notation
from scrabble_engine.search_benchmark import build_after_one_greedy_opening

from scripts.profile_search_three_positions import _empty_bag_above_exact_cap


def _agents_sha256() -> str:
    data = (ROOT / "scrabble_engine" / "agents.py").read_bytes()
    return hashlib.sha256(data).hexdigest()


def _git_head() -> str | None:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "HEAD"],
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


def _champion_agent(seed: int = 0) -> SearchAgent:
    return SearchAgent(seed=seed, candidates=6, trials=4)


def _position_row(name: str, game: Game, *, seed: int) -> dict:
    view = game.public_view(0)
    agent = _champion_agent(seed=seed)
    chosen = agent.choose(view)
    stats = agent.last_stats
    assert stats is not None
    wall = stats.wall_seconds
    other = max(0.0, wall - stats.exact_seconds - stats.root_gen_seconds - stats.reply_seconds)
    return {
        "name": name,
        "exact_eligible": public_view_exact_eligible(view),
        "chosen_notation": notation(view.board, chosen),
        "wall_seconds": round(wall, 6),
        "exact_seconds": round(stats.exact_seconds, 6),
        "root_gen_seconds": round(stats.root_gen_seconds, 6),
        "reply_seconds": round(stats.reply_seconds, 6),
        "sampling_seconds": round(stats.sampling_seconds, 6),
        "other_seconds": round(other, 6),
        "reply_fraction": round(stats.reply_seconds / wall, 4) if wall > 0 else None,
        "root_fraction": round(stats.root_gen_seconds / wall, 4) if wall > 0 else None,
        "exact_fraction": round(stats.exact_seconds / wall, 4) if wall > 0 else None,
        "opponent_reply_max_score_calls": stats.opponent_reply_max_score_calls,
        "opponent_reply_generations": stats.opponent_reply_generations,
        "root_generations": stats.root_generations,
    }


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--json-out",
        default=str(AI_VAULT_ROOT / "experiments" / "perf0_attribution_scratch.json"),
    )
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--panel-base-seed", type=int, default=20261601)
    parser.add_argument("--panel-games", type=int, default=2)
    args = parser.parse_args()
    out = Path(args.json_out)
    if out.exists() and not args.overwrite:
        print(f"refusing to overwrite {out}; pass --overwrite", file=sys.stderr)
        raise SystemExit(2)

    lexicon = get_cached_lexicon(str(ROOT / "lexicons" / "enable1.txt"))
    opening_path = AI_VAULT_ROOT / "experiments" / "sample_opening.json"
    games = {
        "opening_seed7": Game.load(str(opening_path), lexicon),
        "after_one_greedy_opening": build_after_one_greedy_opening(opening_path, lexicon),
        "empty_bag_8_rack_tiles": _empty_bag_above_exact_cap(lexicon),
    }
    seed = 0
    generate_plays(games["opening_seed7"].public_view().board, games["opening_seed7"].public_view().rack, lexicon)

    positions = [_position_row(name, game, seed=seed) for name, game in games.items()]

    panel_started = time.perf_counter()
    lex_path = str(ROOT / "lexicons" / "enable1.txt")
    panel = play_series_recorded(
        lex_path,
        "search",
        "heuristic",
        games=args.panel_games,
        seed=args.panel_base_seed,
        candidates=6,
        trials=4,
        search_reply_eval="max_score",
        search_rollout_utility="legacy",
        search_rollout_depth=1,
    )
    panel_wall = time.perf_counter() - panel_started

    report = {
        "git_revision": _git_head(),
        "agents_py_sha256": _agents_sha256(),
        "search_backend": "rust" if rust_engine_enabled() else "python",
        "movegen_backend": "native" if os.environ.get("SCRABBLE_NATIVE") == "1" else "python",
        "champion_kwargs": {
            "candidates": 6,
            "trials": 4,
            "exact_endgame": True,
            "reply_eval": "max_score",
            "rollout_utility": "legacy",
            "rollout_depth": 1,
            "reject_score_sacrifice_override": True,
        },
        "fixtures_seed": seed,
        "positions": positions,
        "panel_2game": {
            "base_seed": args.panel_base_seed,
            "games": args.panel_games,
            "total_wall_seconds": round(panel_wall, 3),
            "match_eval_total_wall_seconds": panel.get("total_wall_seconds"),
            "search_backend": panel.get("search_backend"),
            "movegen_backend": panel.get("movegen_backend"),
        },
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
