"""M-118: EX-182 court cap-hit profile — opening vs midgame on a fixed self-play trace."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.endgame import public_view_exact_eligible
from scrabble_engine.game import Game, PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import notation
from scripts.profile_search_three_positions import profile_one

EX182_CANDIDATES = 12
EX182_TRIALS = 8
EX182_ROLLOUT_DEPTH = 2
EX182_MS_CAP = 1200.0
EX182_POOL = "equity_score_union"
SELF_PLAY_BASE_SEED = 20263241
SELF_PLAY_MAX_DECISIONS = 24
OPENING_SEGMENT_END = 8  # decisions [0, OPENING_SEGMENT_END) = opening; rest = midgame
MIDGAME_FIXTURE_PLY = 12  # game state after this many plies applied (0 = opening position)
OPENING_REL = AI_VAULT_ROOT / "experiments" / "sample_opening.json"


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


def _ex182_agent(seed: int) -> SearchAgent:
    return SearchAgent(
        seed=seed,
        candidates=EX182_CANDIDATES,
        trials=EX182_TRIALS,
        rollout_depth=EX182_ROLLOUT_DEPTH,
        rollout_depth_ms_cap=EX182_MS_CAP,
        candidate_pool=EX182_POOL,
        reply_eval="max_score",
        rollout_utility="legacy",
    )


def _copy_view(view: PublicView) -> PublicView:
    from collections import Counter

    return PublicView(
        board=view.board.copy(),
        rack=tuple(view.rack),
        unseen=Counter(view.unseen),
        opponent_rack_size=view.opponent_rack_size,
        bag_count=view.bag_count,
        scores=view.scores,
        player=view.player,
        lexicon=view.lexicon,
        endgame_mode=view.endgame_mode,
        consecutive_zeros=view.consecutive_zeros,
    )


def _collect_trace(lexicon) -> list[PublicView]:
    opening_path = ROOT / OPENING_REL
    game = Game.load(str(opening_path), lexicon)
    agents = [
        _ex182_agent(SELF_PLAY_BASE_SEED),
        _ex182_agent(SELF_PLAY_BASE_SEED + 1),
    ]
    trace: list[PublicView] = []
    decisions = 0
    while not game.over and decisions < SELF_PLAY_MAX_DECISIONS:
        player = game.turn
        view = game.public_view(player)
        trace.append(_copy_view(view))
        move = agents[player].choose(view)
        game.apply(move)
        decisions += 1
    return trace


def _game_after_plies(lexicon, plies: int) -> Game:
    opening_path = ROOT / OPENING_REL
    game = Game.load(str(opening_path), lexicon)
    agents = [
        _ex182_agent(SELF_PLAY_BASE_SEED),
        _ex182_agent(SELF_PLAY_BASE_SEED + 1),
    ]
    for _ in range(plies):
        if game.over:
            break
        player = game.turn
        move = agents[player].choose(game.public_view(player))
        game.apply(move)
    return game


def _profile_trace_segments(trace: list[PublicView]) -> dict:
    segments = {
        "opening": {"indices": [], "cap_hits": 0, "rollout_ms_sum": 0.0, "rust_eligible": 0},
        "midgame": {"indices": [], "cap_hits": 0, "rollout_ms_sum": 0.0, "rust_eligible": 0},
    }
    per_decision: list[dict] = []
    wall_started = time.perf_counter()
    for idx, view in enumerate(trace):
        label = "opening" if idx < OPENING_SEGMENT_END else "midgame"
        seg = segments[label]
        seg["indices"].append(idx)
        seed = SELF_PLAY_BASE_SEED + view.player
        agent = _ex182_agent(seed)
        rust_ok = agent._rust_rollout_eligible()
        if rust_ok:
            seg["rust_eligible"] += 1
        agent.choose(view)
        stats = agent.last_stats
        assert stats is not None
        if stats.depth2_cap_hit:
            seg["cap_hits"] += 1
        seg["rollout_ms_sum"] += stats.rollout_elapsed_ms
        per_decision.append(
            {
                "index": idx,
                "segment": label,
                "bag_count": view.bag_count,
                "placed_tiles": view.board.tile_count(),
                "depth2_cap_hit": stats.depth2_cap_hit,
                "rollout_elapsed_ms": round(stats.rollout_elapsed_ms, 3),
                "rust_rollout_eligible": rust_ok,
                "search_path": "rust" if rust_ok else "python",
            }
        )
    wall_seconds = time.perf_counter() - wall_started

    def _summarize(name: str, seg: dict) -> dict:
        n = len(seg["indices"])
        return {
            "decisions": n,
            "depth2_cap_hits": seg["cap_hits"],
            "depth2_cap_hit_fraction": round(seg["cap_hits"] / n, 4) if n else None,
            "rust_rollout_eligible_decisions": seg["rust_eligible"],
            "rust_path_fraction": round(seg["rust_eligible"] / n, 4) if n else None,
            "mean_rollout_elapsed_ms_per_decision": round(seg["rollout_ms_sum"] / n, 3) if n else None,
        }

    return {
        "ms_cap": EX182_MS_CAP,
        "segment_rule": f"opening=decision_index<[0,{OPENING_SEGMENT_END}); midgame=rest",
        "opening": _summarize("opening", segments["opening"]),
        "midgame": _summarize("midgame", segments["midgame"]),
        "all_decisions": _summarize("all", {
            "indices": list(range(len(trace))),
            "cap_hits": sum(1 for r in per_decision if r["depth2_cap_hit"]),
            "rollout_ms_sum": sum(r["rollout_elapsed_ms"] for r in per_decision),
            "rust_eligible": sum(1 for r in per_decision if r["rust_rollout_eligible"]),
        }),
        "wall_seconds": round(wall_seconds, 3),
        "per_decision": per_decision,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--json-out",
        type=Path,
        default=AI_VAULT_ROOT / "experiments" / "M-118_profile_midgame_cap_hit.json",
    )
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    if args.json_out.exists() and not args.overwrite:
        print(f"refusing to overwrite {args.json_out}; pass --overwrite", file=sys.stderr)
        raise SystemExit(2)

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    trace = _collect_trace(lexicon)
    midgame_game = _game_after_plies(lexicon, MIDGAME_FIXTURE_PLY)
    midgame_view = midgame_game.public_view(0)
    fixture_row = profile_one(
        f"midgame_after_{MIDGAME_FIXTURE_PLY}_plies_ex182",
        midgame_game,
        seed=0,
        candidates=EX182_CANDIDATES,
        trials=EX182_TRIALS,
        rollout_depth=EX182_ROLLOUT_DEPTH,
        rollout_depth_ms_cap=EX182_MS_CAP,
        candidate_pool=EX182_POOL,
    )
    fixture_row["rust_rollout_eligible"] = _ex182_agent(0)._rust_rollout_eligible()
    fixture_row["search_path"] = "rust" if fixture_row["rust_rollout_eligible"] else "python"
    fixture_row["exact_eligible"] = public_view_exact_eligible(midgame_view)
    fixture_row["bag_count"] = midgame_view.bag_count
    fixture_row["placed_tiles"] = midgame_view.board.tile_count()

    report = {
        "git_head": _git_head(),
        "scrabble_engine": os.environ.get("SCRABBLE_ENGINE", "rust"),
        "movegen_backend": "native" if os.environ.get("SCRABBLE_NATIVE") == "1" else "python",
        "lexicon": lexicon.name,
        "frozen_court": "EX-182",
        "kwargs": {
            "search_candidates": EX182_CANDIDATES,
            "search_trials": EX182_TRIALS,
            "search_rollout_depth": EX182_ROLLOUT_DEPTH,
            "search_rollout_depth_ms_cap": EX182_MS_CAP,
            "search_candidate_pool": EX182_POOL,
        },
        "protocol": {
            "opening_json": str(OPENING_REL),
            "self_play_base_seed": SELF_PLAY_BASE_SEED,
            "trace_decisions": len(trace),
            "midgame_fixture_plies": MIDGAME_FIXTURE_PLY,
        },
        "m110_baseline_self_play_opening_only": {
            "note": "M-110 profile_union_court_cap_hits.py — full 24 decisions undifferentiated",
            "depth2_cap_hit_fraction": 0.7083,
            "decisions": 24,
        },
        "trace_segments_at_1200ms": _profile_trace_segments(trace),
        "midgame_fixture_one_shot": fixture_row,
    }
    args.json_out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
