"""Outcome-blind M1365 screen: native D1 max-score vs Rao-Blackwellized T6 replies."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXP / "M1365_rao_blackwell_reply_expectation_preregistration.md"
DEFAULT_OUTPUT = EXP / "M1365_rao_blackwell_reply_expectation_screen.json"
SEEDS = tuple(range(13650101, 13650121))
DECISION_MS = 2000.0

sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.moves import notation, pass_move  # noqa: E402
from scrabble_engine.native_bridge import native_best_play, native_list_plays  # noqa: E402


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def collect(seed: int, lexicon):
    game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
    for ply in range(120):
        if game.over:
            return None
        view = game.public_view()
        if view.player == 0 and 20 <= view.bag_count <= 45 and view.board.tile_count() >= 10:
            return seed, ply, view
        best = native_best_play(view.board, view.rack, lexicon).best
        game.apply(best if best is not None else pass_move())
    return None


def make_agent(seed: int, reply_eval: str) -> SearchAgent:
    return SearchAgent(
        seed=seed,
        candidates=6,
        trials=4,
        rollout_depth=1,
        candidate_pool="equity",
        reply_eval=reply_eval,
        rollout_utility="legacy",
        exact_endgame=False,
        total_decision_deadline_ms=DECISION_MS,
        search_cooperative_movegen_deadline=True,
        search_decision_deadline_reserve_ms=20.0,
    )


def run_root(seed: int, lexicon) -> dict | None:
    root = collect(seed, lexicon)
    if root is None:
        return None
    actual_seed, ply, view = root
    rows = []
    for arm, reply in (("control", "max_score"), ("t6_expected", "equity_softmax_simming_expected")):
        agent = make_agent(actual_seed * 101 + ply, reply)
        started = time.perf_counter()
        move = agent.choose(view)
        wall_ms = (time.perf_counter() - started) * 1000.0
        stats = agent.last_stats
        native_ms = float(getattr(stats, "native_search_call_ms", 0.0)) if stats else 0.0
        route = "native" if native_ms > 0 else "python-reference"
        legal_keys = {item.placement_key() for item in native_list_plays(view.board, view.rack, view.lexicon)}
        rows.append({
            "arm": arm,
            "reply_eval": reply,
            "route": route,
            "action": notation(view.board, move) if move is not None else None,
            "legal": bool(move is not None and move.placement_key() in legal_keys),
            "wall_ms": wall_ms,
            "simulations": int(getattr(stats, "simulations", 0)) if stats else 0,
            "native_search_call_ms": native_ms,
        })
    return {"seed": actual_seed, "ply": ply, "bag": view.bag_count,
            "board_tiles": view.board.tile_count(), "arms": rows,
            "action_changed": rows[0]["action"] != rows[1]["action"]}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--limit", type=int, default=len(SEEDS))
    parser.add_argument("--start", type=int, default=0, help="first seed index in the frozen local cohort")
    args = parser.parse_args()
    lexicon = get_cached_lexicon(default_lexicon_path())
    rows = []
    selected_seeds = SEEDS[args.start:args.start + args.limit]
    for seed in selected_seeds:
        result = run_root(seed, lexicon)
        if result is None:
            continue
        rows.append(result)
        if len(rows) == 1:
            failed = any(
                not arm["legal"]
                or arm["route"] != "native"
                or arm["simulations"] != 24
                or arm["wall_ms"] > 2050
                for arm in result["arms"]
            )
            if failed:
                break
    payload = {
        "experiment": "M1365",
        "prereg_sha256": sha(PREREG),
        "runner_sha256": sha(Path(__file__).resolve()),
        "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                                    check=True, capture_output=True, text=True).stdout.strip(),
        "intended_seeds": list(selected_seeds),
        "roots": rows,
        "stage": "ACTIVATION_SMOKE" if args.start == 0 and args.limit == 1 else "OUTCOME_BLIND_ACTION_SCREEN",
        "screen_complete": len(rows) == len(selected_seeds),
        "changed": sum(bool(row["action_changed"]) for row in rows),
    }
    args.output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"stage": payload["stage"], "roots": len(rows),
                      "changed": payload["changed"], "complete": payload["screen_complete"]}))
    return 0 if rows else 1


if __name__ == "__main__":
    raise SystemExit(main())
