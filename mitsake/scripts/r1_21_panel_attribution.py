"""R1-21: panel PERF-1 attribution — SearchStats per search ply on rust champion path."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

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
from scrabble_engine.game import TURN_GUARD, Game, play_match
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.match_eval import _make_side

PANEL_TREATMENT_JSON = (
    AI_VAULT_ROOT / "experiments" / "R1-25_treatment_rust_20261601_40games.json"
)
PANEL_BASE_SEED = 20261601
MANDATORY_SEEDS = {PANEL_BASE_SEED, 20261612}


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


def _top_wall_seeds(path: Path, n: int = 5) -> list[int]:
    data = json.loads(path.read_text(encoding="utf-8"))
    rows = sorted(data["games_detail"], key=lambda r: r["wall_seconds"], reverse=True)
    return [int(r["seed"]) for r in rows[:n]]


def _target_seeds() -> list[int]:
    top5 = _top_wall_seeds(PANEL_TREATMENT_JSON, 5)
    merged = list(MANDATORY_SEEDS) + [s for s in top5 if s not in MANDATORY_SEEDS]
    return sorted(set(merged), key=lambda s: (s not in MANDATORY_SEEDS, s))


class _SearchStatsRecorder:
    """Wrap SearchAgent; collect last_stats after each choose."""

    def __init__(self, agent: SearchAgent) -> None:
        self._agent = agent
        self.ply_rows: list[dict] = []

    def choose(self, view):
        move = self._agent.choose(view)
        stats = self._agent.last_stats
        if stats is not None:
            wall = stats.wall_seconds
            rollout_wall = max(
                0.0,
                wall - stats.exact_seconds - stats.root_gen_seconds,
            )
            exact_ply = stats.exact_seconds > 0 and stats.simulations == 0
            self.ply_rows.append(
                {
                    "exact_eligible": public_view_exact_eligible(view),
                    "wall_seconds": round(wall, 6),
                    "exact_seconds": round(stats.exact_seconds, 6),
                    "root_gen_seconds": round(stats.root_gen_seconds, 6),
                    "reply_seconds": round(stats.reply_seconds, 6),
                    "sampling_seconds": round(stats.sampling_seconds, 6),
                    "rollout_wall_seconds": round(rollout_wall, 6),
                    "exact_ply": exact_ply,
                    "rollout_ply": not exact_ply and wall > 0,
                    "simulations": stats.simulations,
                }
            )
        return move

    def __getattr__(self, name: str):
        return getattr(self._agent, name)


def _play_attributed_game(
    lexicon_path: str,
    game_seed: int,
    game_index: int,
) -> dict:
    lexicon = get_cached_lexicon(lexicon_path)
    first_is_a = game_index % 2 == 0
    game = Game.new(lexicon, seed=game_seed, endgame_mode="wespa_double")
    search_left = _make_side(
        "search",
        game_seed,
        6,
        4,
        True,
        "max_score",
        "legacy",
        False,
        False,
        1,
        2500.0,
        None,
        False,
        "all",
        True,
    )
    heuristic_right = _make_side(
        "heuristic",
        game_seed + 10000,
        6,
        4,
        True,
        "max_score",
        "legacy",
        False,
        False,
        1,
        2500.0,
        None,
        False,
        "all",
        True,
    )
    if first_is_a:
        left_rec = _SearchStatsRecorder(search_left)
        right = heuristic_right
        agents = (left_rec, right)
    else:
        left_rec = None
        right_rec = _SearchStatsRecorder(search_left)
        agents = (heuristic_right, right_rec)

    def agent_for_turn(player: int):
        return agents[0] if player == 0 else agents[1]

    started = time.perf_counter()
    play_match(game, agent_for_turn, max_turns=TURN_GUARD)
    wall = time.perf_counter() - started
    recorder = left_rec if first_is_a else right_rec
    assert recorder is not None
    rows = recorder.ply_rows
    search_wall = sum(r["wall_seconds"] for r in rows)
    exact_seconds = sum(r["exact_seconds"] for r in rows)
    exact_ply_count = sum(1 for r in rows if r["exact_ply"])
    rollout_ply_count = sum(1 for r in rows if r["rollout_ply"])
    rollout_wall = sum(r["rollout_wall_seconds"] for r in rows)
    exact_eligible_plies = sum(1 for r in rows if r["exact_eligible"])
    return {
        "seed": game_seed,
        "game_index": game_index,
        "agent_a_starts": first_is_a,
        "match_wall_seconds": round(wall, 6),
        "search_wall_seconds": round(search_wall, 6),
        "exact_seconds": round(exact_seconds, 6),
        "rollout_wall_seconds": round(rollout_wall, 6),
        "exact_ply_count": exact_ply_count,
        "rollout_ply_count": rollout_ply_count,
        "exact_eligible_ply_count": exact_eligible_plies,
        "search_ply_count": len(rows),
        "exact_fraction_of_search_wall": (
            round(exact_seconds / search_wall, 4) if search_wall > 0 else None
        ),
        "turns": len(game.history),
        "end_reason": game.end_reason,
        "plies": rows,
    }


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--json-out",
        default=str(AI_VAULT_ROOT / "experiments" / "panel_attribution_scratch.json"),
    )
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    parser.add_argument("--panel-base-seed", type=int, default=PANEL_BASE_SEED)
    parser.add_argument("--only-seed", type=int, default=None, help="Run a single panel seed")
    args = parser.parse_args()
    out = Path(args.json_out)
    if out.exists() and not args.overwrite:
        print(f"refusing to overwrite {out}; pass --overwrite", file=sys.stderr)
        raise SystemExit(2)

    seeds = [args.only_seed] if args.only_seed is not None else _target_seeds()
    games: list[dict] = []
    for seed in seeds:
        idx = seed - args.panel_base_seed
        print(f"R1-21 attributing seed={seed} (index={idx}) ...", file=sys.stderr)
        games.append(_play_attributed_game(args.lexicon, seed, idx))

    report = {
        "git_revision": _git_head(),
        "search_backend": "rust" if rust_engine_enabled() else "python",
        "movegen_backend": "native" if os.environ.get("SCRABBLE_NATIVE") == "1" or rust_engine_enabled() else "python",
        "panel_base_seed": args.panel_base_seed,
        "panel_treatment_json": str(PANEL_TREATMENT_JSON.relative_to(ROOT)),
        "target_seeds": seeds,
        "champion_kwargs": {
            "candidates": 6,
            "trials": 4,
            "exact_endgame": True,
            "reply_eval": "max_score",
            "rollout_utility": "legacy",
            "rollout_depth": 1,
            "reject_score_sacrifice_override": True,
        },
        "matchup": "search vs heuristic (SC-PERF-1 panel)",
        "games": games,
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({k: report[k] for k in report if k != "games"}, indent=2))
    for g in games:
        print(
            f"seed={g['seed']} search_wall={g['search_wall_seconds']}s "
            f"exact={g['exact_seconds']}s exact_plies={g['exact_ply_count']}",
            file=sys.stderr,
        )


if __name__ == "__main__":
    main()
