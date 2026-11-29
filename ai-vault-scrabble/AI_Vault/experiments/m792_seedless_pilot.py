"""Reproduce the preregistered, seedless M792 depth feasibility pilot."""

from __future__ import annotations

import hashlib
import json
import os
import platform
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ENGINE = ROOT / "mitsake"
sys.path.insert(0, str(ENGINE))
os.environ["SCRABBLE_ENGINE"] = "rust"

from scrabble_engine.agents import GreedyAgent, SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import load_wordlist
from scrabble_engine.moves import generate_plays, notation


OUT = Path(__file__).with_name("M-792_seedless_pilot.json")
POSITION_SEED = 792001
LATE_BAGS = (2, 3, 4, 5, 6, 7)
CONTROL_BAG_TARGETS = (86, 70, 55, 40, 25, 15)


def state_fingerprint(view) -> str:
    payload = {
        "board": [
            [None if cell is None else cell.token() for cell in row]
            for row in view.board.grid
        ],
        "rack": [tile.token() for tile in view.rack],
        "unseen": sorted(view.unseen.items()),
        "bag_count": view.bag_count,
        "opponent_rack_size": view.opponent_rack_size,
        "scores": view.scores,
        "player": view.player,
    }
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def collect_positions(lexicon):
    policy = GreedyAgent()
    control_pool = []
    late = {}
    used_seeds = []
    for seed in range(POSITION_SEED, POSITION_SEED + 100):
        game = Game.new(lexicon, seed=seed)
        used_seeds.append(seed)
        for _ in range(300):
            if game.over:
                break
            view = game.public_view()
            bag = view.bag_count
            if bag >= 15:
                control_pool.append(view)
            unseen = view.bag_count + view.opponent_rack_size
            if bag in LATE_BAGS and 9 <= unseen <= 14 and bag not in late:
                late[bag] = view
            move = policy.choose(view)
            game.apply(move)
            game.assert_tile_invariant()
        if (
            len(late) == len(LATE_BAGS)
            and 2 in late
            and 7 in late
        ):
            break
    if len(late) != len(LATE_BAGS) or 2 not in late or 7 not in late:
        raise RuntimeError(f"position coverage failed: late={sorted(late)}")
    early = []
    used_bags = set()
    for target in CONTROL_BAG_TARGETS:
        choices = [view for view in control_pool if view.bag_count not in used_bags]
        if not choices:
            break
        chosen = min(choices, key=lambda view: (abs(view.bag_count - target), -view.bag_count))
        early.append(chosen)
        used_bags.add(chosen.bag_count)
    if len(early) != len(CONTROL_BAG_TARGETS):
        raise RuntimeError("could not select six distinct ordinary control positions")
    return (
        [(f"control_bag_{view.bag_count}", view) for view in early]
        + [(f"late_bag_{b}", late[b]) for b in sorted(late)]
    ), used_seeds


def evaluate(label, view, adaptive):
    agent = SearchAgent(
        seed=792100 + int(state_fingerprint(view)[:8], 16),
        candidates=12,
        trials=8,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        candidate_pool="equity_score_union",
        exact_endgame=False,
        adaptive_late_game_depth=adaptive,
    )
    started_wall = time.perf_counter()
    started_cpu = time.process_time()
    move = agent.choose(view)
    wall_ms = (time.perf_counter() - started_wall) * 1000.0
    cpu_ms = (time.process_time() - started_cpu) * 1000.0
    legal = move in generate_plays(view.board, view.rack, view.lexicon)
    if not legal:
        raise RuntimeError(f"illegal move for {label}: {notation(view.board, move)}")
    stats = agent.last_stats.to_dict()
    return {
        "move": notation(view.board, move),
        "legal": legal,
        "depth_used": stats["rollout_depth_used"],
        "full_trials": stats["depth2_trials_full"],
        "fallback_trials": stats["depth2_trials_fallback_depth1"],
        "cap_hit": stats["depth2_cap_hit"],
        "reported_cap_ms": stats["depth2_effective_cap_ms"],
        "wall_ms": wall_ms,
        "process_cpu_ms": cpu_ms,
        "wall_over_cap_ms": max(0.0, wall_ms - 6000.0),
    }


def main():
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUT}")
    lexicon = load_wordlist(ENGINE / "lexicons" / "nwl23.txt")
    positions, game_seeds = collect_positions(lexicon)
    rows = []
    for label, view in positions:
        base = evaluate(label, view, False)
        treatment = evaluate(label, view, True)
        expected_depth = 4 if label.startswith("late_") else 2
        if treatment["depth_used"] != expected_depth:
            raise RuntimeError(
                f"depth mismatch on {label}: {treatment['depth_used']} != {expected_depth}"
            )
        if not base["legal"] or not treatment["legal"]:
            raise RuntimeError(f"legality failed on {label}")
        rows.append(
            {
                "label": label,
                "fingerprint": state_fingerprint(view),
                "bag_count": view.bag_count,
                "opponent_rack_size": view.opponent_rack_size,
                "tiles_unseen": view.bag_count + view.opponent_rack_size,
                "base": base,
                "treatment": treatment,
                "move_changed": base["move"] != treatment["move"],
            }
        )
        print(json.dumps(rows[-1], sort_keys=True), flush=True)
    overruns = [
        max(row["base"]["wall_over_cap_ms"], row["treatment"]["wall_over_cap_ms"])
        for row in rows
    ]
    summary = {
        "pilot_pass": sum(value <= 250.0 for value in overruns) >= 11,
        "positions": len(rows),
        "eligible_positions": sum(row["label"].startswith("late_") for row in rows),
        "late_bag_coverage": sorted(
            row["bag_count"] for row in rows if row["label"].startswith("late_")
        ),
        "move_changes": sum(row["move_changed"] for row in rows),
        "positions_with_completed_depth4_trials": sum(
            row["treatment"]["full_trials"] > 0
            for row in rows
            if row["label"].startswith("late_")
        ),
        "positions_within_250ms_cap_overrun": sum(value <= 250.0 for value in overruns),
        "maximum_cap_overrun_ms": max(overruns, default=0.0),
        "pilot_rows": rows,
    }
    artifact = {
        "experiment": "M792 seedless depth feasibility",
        "registration": "M-792_late_game_depth_preregistration.md",
        "position_seeds": game_seeds,
        "lexicon_sha256": hashlib.sha256((ENGINE / "lexicons" / "nwl23.txt").read_bytes()).hexdigest(),
        "runtime": {"python": sys.version, "platform": platform.platform()},
        "arms": {
            "base": "serial Rust depth 2, candidates=12, trials=8, cap=6000ms",
            "treatment": "same, adaptive depth 4 when unseen tiles are 9..14",
        },
        **summary,
    }
    OUT.write_text(json.dumps(artifact, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k != "pilot_rows"}, sort_keys=True))


if __name__ == "__main__":
    main()
