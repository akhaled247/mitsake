"""M1325 original conditional leave census and paired terminal-value pilot.

No trained leave keys, values, hidden assignments, or word-bearing traces are
serialized. Only aggregate root/world outcomes and integrity status are saved.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import random
import statistics
import subprocess
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXP / "M1325_conditional_leave_terminal_pilot_preregistration.md"
TRAIN_SEEDS = tuple(range(13250001, 13250013))
ROOT_SEEDS = tuple(range(13251001, 13251017))
RACK_SAMPLE_SEED = 13250210
RACKS_PER_BOARD = 5000
ROOTS = len(ROOT_SEEDS)
MIN_ACTIVATION = 4
MIN_SUPPORT = 20
WORLDS = 4
POLICIES = ("max_score", "depth1_search")
BOOTSTRAP_SEED = 13250123

sys.path.insert(0, str(ROOT))

from scrabble_engine.evaluate import leave_value, remaining_letters  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.moves import pass_move, tie_key  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    native_best_play,
    native_list_plays,
    native_max_play_score,
)
from scrabble_engine.tiles import Tile, make_bag  # noqa: E402
from scripts import m1106_full_game_fixed_action_rollouts as rollout  # noqa: E402
from scripts import m1296_on_policy_counterfactual_pilot as replay_tools  # noqa: E402


def digest(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            hasher.update(block)
    return hasher.hexdigest()


def source_freeze() -> dict:
    paths = (
        Path(__file__).resolve(), PREREG,
        ROOT / "scrabble_engine/evaluate.py",
        ROOT / "scrabble_engine/moves.py",
        ROOT / "scrabble_engine/native_bridge.py",
        ROOT / "scrabble_engine/game.py",
        REPO / "mitsake/scripts/m1106_full_game_fixed_action_rollouts.py",
        REPO / "mitsake/scripts/m1296_on_policy_counterfactual_pilot.py",
    )
    return {
        "git_head": subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=REPO, check=True,
            capture_output=True, text=True,
        ).stdout.strip(),
        "source_sha256": {
            path.relative_to(REPO).as_posix(): digest(path) for path in paths
        },
    }


def token(tile: Tile) -> str:
    return "?" if tile.is_blank else tile.letter


def game_agent_step(game: Game, lexicon) -> None:
    view = game.public_view()
    result = native_best_play(view.board, view.rack, lexicon)
    game.apply(result.best if result.best is not None else pass_move())


def collect_public_board(seed: int, lexicon):
    game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
    for _ in range(120):
        if game.over:
            return None
        view = game.public_view()
        if view.player == 0 and 20 <= view.bag_count <= 45 and view.board.tile_count() >= 10:
            return view.board.copy()
        game_agent_step(game, lexicon)
    return None


def collect_public_root(seed: int, lexicon):
    game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
    for _ in range(120):
        if game.over:
            return None
        view = game.public_view()
        if view.player == 0 and 20 <= view.bag_count <= 45 and view.board.tile_count() >= 10:
            plays = native_list_plays(view.board, view.rack, lexicon)
            if not plays:
                return None
            return view, plays
        game_agent_step(game, lexicon)
    return None


def pool_without_board(board) -> list[Tile]:
    used = Counter(token(tile) for row in board.grid for tile in row if tile is not None)
    pool: list[Tile] = []
    for tile in make_bag():
        item = token(tile)
        if used[item]:
            used[item] -= 1
        else:
            pool.append(tile)
    if any(used.values()):
        raise RuntimeError("training board violates configured physical tile pool")
    return pool


def submultisets(rack: tuple[Tile, ...]) -> Counter[tuple[str, ...]]:
    letters = tuple(token(tile) for tile in rack)
    leaves: Counter[tuple[str, ...]] = Counter()
    for size in range(1, 6):
        for indices in itertools.combinations(range(7), size):
            leaves[tuple(sorted(letters[i] for i in indices))] += 1
    return leaves


def train_census(boards, lexicon) -> dict[tuple[str, ...], tuple[float, int, int]]:
    rng = random.Random(RACK_SAMPLE_SEED)
    accum: dict[tuple[str, ...], list[float | int]] = defaultdict(lambda: [0.0, 0, 0])
    for board in boards:
        pool = pool_without_board(board)
        values: list[tuple[tuple[Tile, ...], int]] = []
        for _ in range(RACKS_PER_BOARD):
            rack = tuple(rng.sample(pool, 7))
            values.append((rack, int(native_max_play_score(board, rack, lexicon).max_score)))
        baseline = statistics.fmean(score for _, score in values)
        for rack, score in values:
            for leave, multiplicity in submultisets(rack).items():
                row = accum[leave]
                row[0] += (score - baseline) * multiplicity
                row[1] += multiplicity
                row[2] += 1
    return {
        leave: (float(total) / int(mass), int(support), int(mass))
        for leave, (total, mass, support) in accum.items()
    }


def portable_leave(letters: list[str], lexicon_name: str) -> float:
    with patch("scrabble_engine.klv2_reader.klv2_leave", return_value=None):
        return leave_value(letters, lexicon_name=lexicon_name)


def rank_root(view, plays, census):
    portable = []
    candidate = []
    for move in plays:
        leave = remaining_letters(view.rack, move.placements)
        leave_key = tuple(sorted(leave))
        fallback = portable_leave(leave, view.lexicon.name)
        row = census.get(leave_key)
        fitted = row[0] if row is not None and row[1] >= MIN_SUPPORT else fallback
        portable.append((move.score + fallback, move.score, tie_key(move), move))
        candidate.append((move.score + fitted, move.score, tie_key(move), move))
    baseline_move = max(portable, key=lambda row: row[:3])[-1]
    candidate_move = max(candidate, key=lambda row: row[:3])[-1]
    return baseline_move, candidate_move


def wdl_value(outcome: str) -> float:
    return 1.0 if outcome == "W" else 0.5 if outcome == "D" else 0.0


def bootstrap_ci(values: list[float]) -> list[float]:
    rng = random.Random(BOOTSTRAP_SEED)
    means = sorted(
        statistics.fmean(values[rng.randrange(len(values))] for _ in values)
        for _ in range(20_000)
    )
    return [means[499], means[19499]]


def main() -> int:
    output = EXP / "M1325_conditional_leave_terminal_pilot_summary.json"
    if output.exists():
        raise SystemExit(f"refusing output overwrite: {output}")
    if not PREREG.is_file():
        raise SystemExit("M1325 preregistration missing")
    started = time.perf_counter()
    lexicon = get_cached_lexicon(default_lexicon_path())
    boards = []
    for seed in TRAIN_SEEDS:
        board = collect_public_board(seed, lexicon)
        if board is None:
            raise RuntimeError("training board collection failed")
        boards.append(board)
    census = train_census(boards, lexicon)
    roots = []
    for seed in ROOT_SEEDS:
        row = collect_public_root(seed, lexicon)
        if row is None:
            raise RuntimeError("evaluation root collection failed")
        view, plays = row
        baseline, candidate = rank_root(view, plays, census)
        roots.append({"seed": seed, "view": view, "baseline": baseline,
                      "candidate": candidate, "changed": baseline.placement_key() != candidate.placement_key()})
    changed = [row for row in roots if row["changed"]]
    if len(changed) < MIN_ACTIVATION:
        result = {
            "experiment": "M1325",
            "source_freeze": source_freeze(),
            "status": "STOP_LOW_ACTIVATION_NO_TERMINAL_WORLDS",
            "training_boards": len(boards),
            "training_racks": len(boards) * RACKS_PER_BOARD,
            "evaluation_roots": len(roots),
            "changed_roots": len(changed),
            "activation_fraction": len(changed) / len(roots),
            "supported_leave_count": sum(support >= MIN_SUPPORT for _, support, _ in census.values()),
            "minimum_support": MIN_SUPPORT,
            "elapsed_seconds": time.perf_counter() - started,
            "klv2_read": False,
            "terminal_outcomes_evaluated": False,
            "strength_inference": False,
        }
        output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2))
        return 0

    cells = []
    for root_index, row in enumerate(changed):
        view = row["view"]
        for world_index in range(WORLDS):
            assignment_seed = int.from_bytes(hashlib.sha256(
                f"M1325:world:{row['seed']}:{world_index}".encode()
            ).digest()[:8], "big")
            hidden, bag = rollout.physical_assignment(
                view.unseen, view.opponent_rack_size, assignment_seed
            )
            world_id = f"M1325:{row['seed']}:{world_index}"
            schedule = [(policy, action_name) for policy in POLICIES
                        for action_name in ("candidate", "baseline")]
            if (root_index + world_index) % 2:
                schedule.reverse()
            for policy, action_name in schedule:
                action = row[action_name]
                replay_view = view
                result = rollout.play_full_game(
                    rollout.root_game(replay_view), hidden, bag, action, policy, world_id
                )
                replay_tools.replay_check(replay_view, hidden, bag, policy, world_id, result)
                cells.append({
                    "root_index": root_index,
                    "seed": row["seed"],
                    "world_index": world_index,
                    "policy": policy,
                    "root": action_name,
                    "outcome": result["outcome"],
                    "wdl": wdl_value(result["outcome"]),
                    "spread": int(result["spread_actor_minus_opponent"]),
                    "terminal": bool(result["terminal"]),
                })
    if len(cells) != len(changed) * WORLDS * len(POLICIES) * 2 or not all(c["terminal"] for c in cells):
        raise RuntimeError("incomplete terminal matrix")
    by_policy = {}
    root_combined = []
    for policy in POLICIES:
        root_deltas = []
        spread_deltas = []
        for root_index in range(len(changed)):
            subset = [c for c in cells if c["root_index"] == root_index and c["policy"] == policy]
            cand = [c for c in subset if c["root"] == "candidate"]
            base = [c for c in subset if c["root"] == "baseline"]
            root_deltas.append(statistics.fmean(c["wdl"] for c in cand) - statistics.fmean(c["wdl"] for c in base))
            spread_deltas.append(statistics.fmean(c["spread"] for c in cand) - statistics.fmean(c["spread"] for c in base))
        by_policy[policy] = {
            "mean_match_point_delta": statistics.fmean(root_deltas),
            "mean_spread_delta": statistics.fmean(spread_deltas),
            "root_cluster_deltas": root_deltas,
        }
    for root_index in range(len(changed)):
        root_combined.append(statistics.fmean(
            by_policy[policy]["root_cluster_deltas"][root_index] for policy in POLICIES
        ))
    combined = statistics.fmean(root_combined)
    ci = bootstrap_ci(root_combined)
    signal = (combined > 0
              and all(by_policy[p]["mean_match_point_delta"] >= 0 for p in POLICIES)
              and ci[0] > 0)
    result = {
        "experiment": "M1325",
        "source_freeze": source_freeze(),
        "status": "LOCAL_VALUE_SIGNAL" if signal else "CLOSED_NO_VALUE_SIGNAL",
        "training_boards": len(boards),
        "training_racks": len(boards) * RACKS_PER_BOARD,
        "evaluation_roots": len(roots),
        "changed_roots": len(changed),
        "activation_fraction": len(changed) / len(roots),
        "minimum_support": MIN_SUPPORT,
        "supported_leave_count": sum(support >= MIN_SUPPORT for _, support, _ in census.values()),
        "terminal_games": len(cells),
        "all_terminal_replays_passed": True,
        "combined_mean_match_point_delta": combined,
        "combined_root_cluster_bootstrap_ci95": ci,
        "root_cluster_combined_deltas": root_combined,
        "by_policy": by_policy,
        "elapsed_seconds": time.perf_counter() - started,
        "klv2_read": False,
        "leave_keys_or_values_written": False,
        "word_bearing_traces_written": False,
        "strength_inference": False,
    }
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
