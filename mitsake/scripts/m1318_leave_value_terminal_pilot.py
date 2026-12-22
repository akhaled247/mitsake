"""Paired terminal-value pilot isolating current KLV2 from portable leave fallback."""
from __future__ import annotations

import hashlib
import itertools
import json
import random
import statistics
import sys
import time
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXP / "M1318_leave_value_terminal_pilot_preregistration.md"
PREFIX = "M1318_leave_value_terminal_pilot"
SEEDS = tuple(range(13182001, 13182129))
ROOT_LIMIT = 16
MIN_ACTIVATION = 4
WORLDS = 4
POLICIES = ("max_score", "depth1_search")
sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.evaluate import leave_value, remaining_letters  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.m692_public_data import deserialize_view, serialize_view  # noqa: E402
from scrabble_engine.moves import generate_plays, notation, tie_key  # noqa: E402
from scrabble_engine.tiles import Tile  # noqa: E402
from scrabble_engine.klv2_reader import configured_klv2_path  # noqa: E402
from scripts import m1106_full_game_fixed_action_rollouts as rollout  # noqa: E402
from scripts import m1296_on_policy_counterfactual_pilot as replay_tools  # noqa: E402


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def action_key(move) -> list[list]:
    return [[int(p.row), int(p.col), str(p.letter), bool(p.is_blank)] for p in move.placements]


def portable_leave(letters: list[str], lexicon_name: str) -> float:
    # Exercise the exact checked-in fallback while denying only the optional table lookup.
    with patch("scrabble_engine.klv2_reader.klv2_leave", return_value=None):
        return leave_value(letters, lexicon_name=lexicon_name)


def select_root(view, plays: list, use_klv2: bool):
    ranked = []
    for move in plays:
        leave = remaining_letters(view.rack, move.placements)
        value = move.score + (
            leave_value(leave, lexicon_name=view.lexicon.name)
            if use_klv2 else portable_leave(leave, view.lexicon.name)
        )
        ranked.append((value, move))
    return max(ranked, key=lambda pair: (pair[0], pair[1].score, tie_key(pair[1])))[1]


def search_agent(seed: int) -> SearchAgent:
    return SearchAgent(
        seed=seed,
        candidates=6,
        trials=4,
        rollout_depth=1,
        candidate_pool="equity",
        reply_eval="max_score",
        rollout_utility="legacy",
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        reject_score_sacrifice_override=True,
        total_decision_deadline_ms=2000.0,
        search_cooperative_movegen_deadline=True,
        search_decision_deadline_reserve_ms=20.0,
    )


def collect_root(lexicon, seed: int) -> dict | None:
    game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
    agents = {0: search_agent(seed * 17), 1: search_agent(seed * 17 + 1)}
    for ply in range(120):
        if game.over:
            return None
        view = game.public_view()
        if (view.player == 0 and 20 <= view.bag_count <= 45
                and view.board.tile_count() >= 10):
            plays = generate_plays(view.board, view.rack, lexicon)
            if not plays:
                game.apply(agents[view.player].choose(view))
                continue
            klv_move = select_root(view, plays, True)
            portable_move = select_root(view, plays, False)
            return {
                "seed": seed,
                "turn_index": ply,
                "bag_count": int(view.bag_count),
                "board_tiles": view.board.tile_count(),
                "view": serialize_view(view),
                "klv2_action": action_key(klv_move),
                "portable_action": action_key(portable_move),
                "klv2_notation": notation(view.board, klv_move),
                "portable_notation": notation(view.board, portable_move),
                "klv2_score": int(klv_move.score),
                "portable_score": int(portable_move.score),
                "changed": klv_move.placement_key() != portable_move.placement_key(),
            }
        game.apply(agents[view.player].choose(view))
    return None


def wdl(outcome: str) -> float:
    return 1.0 if outcome == "W" else 0.5 if outcome == "D" else 0.0


def bootstrap_ci(values: list[float], seed: int) -> list[float] | None:
    if not values:
        return None
    rng = random.Random(seed)
    means = sorted(
        statistics.fmean(values[rng.randrange(len(values))] for _ in values)
        for _ in range(20_000)
    )
    return [means[499], means[19499]]


def main() -> int:
    roots_path = EXP / f"{PREFIX}_roots.json"
    progress_path = EXP / f"{PREFIX}_progress.jsonl"
    result_path = EXP / f"{PREFIX}_results.json"
    freeze_path = EXP / f"{PREFIX}_source_freeze.json"
    if any(path.exists() for path in (roots_path, progress_path, result_path, freeze_path)):
        raise SystemExit("M1318 is one-shot; refusing output collision")
    if not PREREG.is_file():
        raise SystemExit("M1318 preregistration is missing")

    lex_path = default_lexicon_path()
    klv_path = configured_klv2_path()
    if not klv_path.is_file():
        raise SystemExit("local NWL23 KLV2 is required for this diagnostic")
    lexicon = get_cached_lexicon(lex_path)
    freeze_paths = [Path(__file__).resolve(), Path(rollout.__file__).resolve(),
                    Path(replay_tools.__file__).resolve(), ROOT / "scrabble_engine/evaluate.py",
                    ROOT / "scrabble_engine/agents.py", PREREG, lex_path, klv_path]
    freeze = {
        "experiment": "M1318",
        "stage": "FROZEN_BEFORE_ROOT_COLLECTION",
        "seeds": list(SEEDS),
        "root_limit": ROOT_LIMIT,
        "minimum_action_changes_for_terminal_stage": MIN_ACTIVATION,
        "worlds_per_changed_root": WORLDS,
        "continuation_policies": list(POLICIES),
        "input_sha256": {str(path.relative_to(REPO)).replace("\\", "/"): sha256(path)
                         for path in freeze_paths if path.is_relative_to(REPO)},
        "klv2_size_bytes": klv_path.stat().st_size,
        "klv2_content_or_path_exported": False,
    }
    freeze_path.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")

    roots = []
    started = time.perf_counter()
    for seed in SEEDS:
        root = collect_root(lexicon, seed)
        if root is not None:
            roots.append(root)
        if len(roots) == ROOT_LIMIT:
            break
    if len(roots) != ROOT_LIMIT or len({row["seed"] for row in roots}) != ROOT_LIMIT:
        raise RuntimeError(f"collected only {len(roots)}/{ROOT_LIMIT} distinct roots")
    roots_path.write_text(json.dumps(roots, indent=2) + "\n", encoding="utf-8")
    changed = [row for row in roots if row["changed"]]
    if len(changed) < MIN_ACTIVATION:
        result = {
            "experiment": "M1318",
            "status": "STOP_LOW_ACTIVATION_NO_TERMINAL_WORLDS",
            "roots": len(roots),
            "changed_roots": len(changed),
            "activation_fraction": len(changed) / len(roots),
            "elapsed_seconds": time.perf_counter() - started,
            "strength_inference": False,
        }
        result_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2))
        return 0

    cells = []
    with progress_path.open("x", encoding="utf-8", newline="\n") as stream:
        for root_index, row in enumerate(changed):
            view = deserialize_view(row["view"], lexicon)
            actions = {
                "klv2": rollout.move_from_key(view, row["klv2_action"]),
                "portable": rollout.move_from_key(view, row["portable_action"]),
            }
            template = rollout.root_game(view)
            for world_index in range(WORLDS):
                assignment_seed = int.from_bytes(hashlib.sha256(
                    f"M1318:world:{row['seed']}:{row['turn_index']}:{world_index}".encode()
                ).digest()[:8], "big")
                hidden, bag = rollout.physical_assignment(
                    view.unseen, view.opponent_rack_size, assignment_seed
                )
                world_id = hashlib.sha256(f"M1318:id:{assignment_seed}".encode()).hexdigest()[:20]
                schedule = list(itertools.product(POLICIES, ("klv2", "portable")))
                random.Random(assignment_seed ^ 0x13182001).shuffle(schedule)
                for policy, root_name in schedule:
                    replay_view = deserialize_view(row["view"], lexicon)
                    result = rollout.play_full_game(
                        rollout.root_game(replay_view), hidden, bag,
                        actions[root_name], policy, world_id,
                    )
                    replay_tools.replay_check(replay_view, hidden, bag, policy, world_id, result)
                    cell = {
                        "root_index": root_index,
                        "seed": row["seed"],
                        "turn_index": row["turn_index"],
                        "world_index": world_index,
                        "world_id": world_id,
                        "policy": policy,
                        "root": root_name,
                        "outcome": result["outcome"],
                        "wdl_points": wdl(result["outcome"]),
                        "spread": int(result["spread_actor_minus_opponent"]),
                        "terminal": bool(result["terminal"]),
                        "trace": result["public_action_trace"],
                    }
                    cells.append(cell)
                    stream.write(json.dumps(cell, separators=(",", ":"), allow_nan=False) + "\n")
                    stream.flush()
    expected = len(changed) * WORLDS * len(POLICIES) * 2
    if len(cells) != expected or not all(cell["terminal"] for cell in cells):
        raise RuntimeError("incomplete or nonterminal M1318 world matrix")

    by_root = []
    per_policy_by_root: dict[str, list[dict]] = {policy: [] for policy in POLICIES}
    for root_index, row in enumerate(changed):
        per_root = {"seed": row["seed"], "bag_count": row["bag_count"],
                    "klv2_action": row["klv2_notation"],
                    "portable_action": row["portable_notation"], "by_policy": {}}
        for policy in POLICIES:
            worlds = [
                {cell["root"]: cell for cell in cells
                 if cell["root_index"] == root_index and cell["world_index"] == world
                 and cell["policy"] == policy}
                for world in range(WORLDS)
            ]
            per_root["by_policy"][policy] = {
                "mean_match_point_delta_klv2_minus_portable": statistics.fmean(
                    world["klv2"]["wdl_points"] - world["portable"]["wdl_points"]
                    for world in worlds
                ),
                "mean_spread_delta_klv2_minus_portable": statistics.fmean(
                    world["klv2"]["spread"] - world["portable"]["spread"]
                    for world in worlds
                ),
            }
            per_policy_by_root[policy].append(per_root["by_policy"][policy])
        by_root.append(per_root)
    policy_summary = {}
    for policy in POLICIES:
        root_deltas = [row["mean_match_point_delta_klv2_minus_portable"]
                       for row in per_policy_by_root[policy]]
        spread_deltas = [row["mean_spread_delta_klv2_minus_portable"]
                         for row in per_policy_by_root[policy]]
        policy_summary[policy] = {
            "changed_root_clusters": len(root_deltas),
            "mean_match_point_delta_klv2_minus_portable": statistics.fmean(root_deltas),
            "root_cluster_bootstrap_ci95": bootstrap_ci(root_deltas, 13182010),
            "mean_spread_delta_klv2_minus_portable": statistics.fmean(spread_deltas),
        }
    result = {
        "experiment": "M1318",
        "status": "development_terminal_pilot_no_strength_inference",
        "roots": len(roots),
        "changed_roots": len(changed),
        "activation_fraction": len(changed) / len(roots),
        "worlds_per_changed_root": WORLDS,
        "terminal_games": len(cells),
        "all_terminal_replays_passed": True,
        "policy_summary": policy_summary,
        "root_count": len(by_root),
        "elapsed_seconds": time.perf_counter() - started,
        "strength_inference": False,
    }
    result_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
