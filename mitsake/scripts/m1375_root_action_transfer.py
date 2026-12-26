"""M1375: frozen M1373 WDL afterstate root-action transfer screen."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import random
import statistics
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "training"))
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.moves import generate_exchanges, pass_move  # noqa: E402
from scrabble_engine.native_bridge import native_topk_static_equity  # noqa: E402
import m1243_spatial_value as base  # noqa: E402
from m1373_spatial_outcome import OutcomeSpatialValueNet  # noqa: E402

EXPERIMENTS = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXPERIMENTS / "M1375_root_action_transfer_preregistration.md"
FIT = EXPERIMENTS / "M1373_models" / "fit.json"
MODEL_NAME = "candidate"
DRAW_SAMPLES = 8
STYLE_COUNTS = (2, 4, 8)
M1122_RNG_XOR = 0x4D31313231
M1375_DRAW_XOR = 0x4D31313734
LEXICON: Lexicon | None = None


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def clone_game(game: Game) -> Game:
    """Deep-clone branch state while sharing the immutable lexicon/trie."""
    return copy.deepcopy(game, {id(game.lexicon): game.lexicon})


def board_text(game: Game) -> str:
    return "".join("." if tile is None else tile.token()
                   for row in game.board.grid for tile in row)


def policy_pool(ranked: list[tuple[float, Any]], style: int) -> list[Any]:
    return [move for _, move in ranked[:min(STYLE_COUNTS[style], len(ranked))]]


def baseline_pick(pool: list[Any], style: int, rng: random.Random) -> Any:
    if style == 0 or len(pool) == 1:
        return pool[0]
    weights = [1.0 / (index + 1) ** (0.65 + 0.25 * style)
               for index in range(len(pool))]
    return rng.choices(pool, weights=weights, k=1)[0]


def remove_played_tiles(rack: list[str], move: Any) -> list[str]:
    leave = list(rack)
    for placement in move.placements:
        token = "?" if placement.is_blank else placement.letter.upper()
        try:
            leave.remove(token)
        except ValueError as exc:
            raise ValueError("candidate placement is not represented in acting rack") from exc
    return leave


def draw_worlds(board: str, rack: list[str], bag_count: int,
                seed: int) -> list[list[str]]:
    _, unseen = base._rack_and_unseen(board, rack)
    pool = [letter for letter, count in zip(base.LETTERS, np.rint(unseen * 100).astype(int))
            for _ in range(int(count))]
    max_draws = min(7, bag_count)
    rng = random.Random(seed ^ M1375_DRAW_XOR)
    return [rng.sample(pool, max_draws) if max_draws else [] for _ in range(DRAW_SAMPLES)]


def feature_row(board: str, owner_abs: np.ndarray, actor: int, rack: list[str],
                scores: list[int], bag_count: int, ply: int) -> dict[str, Any]:
    owner_rel = np.where(owner_abs == actor + 1, 1,
                         np.where(owner_abs == (1 - actor) + 1, 2, 0)).astype(np.int64)
    rack_counts, unseen_counts = base._rack_and_unseen(board, rack)
    score_me, score_opp = int(scores[actor]), int(scores[1 - actor])
    rack_chars = [tile.upper() for tile in rack]
    return {
        "tile": base._board_ids(board),
        "owner": owner_rel,
        "premium": base.PREMIUMS_FLAT.copy(),
        "tile_counts": np.stack((rack_counts, unseen_counts), axis=1),
        "globals": np.asarray([
            (score_me - score_opp) / 500.0, score_me / 500.0, score_opp / 500.0,
            int(bag_count) / 100.0, board.count(".") / 225.0, int(ply) / 180.0,
            len(rack_chars) / 7.0, sum(t in "AEIOU" for t in rack_chars) / 7.0,
            rack_chars.count("S") / 2.0, rack_chars.count("?") / 2.0,
            1.0, 0.0, 0.0,
        ], dtype=np.float32),
        "next_opp": np.zeros(225, dtype=np.float32),
        "next_self": np.zeros(225, dtype=np.float32),
    }


def candidate_pick(game: Game, view: Any, owners: np.ndarray, ply: int,
                   style: int, ranked: list[tuple[float, Any]], model: OutcomeSpatialValueNet,
                   rng: random.Random, seed: int) -> tuple[Any, Any, float]:
    pool = policy_pool(ranked, style)
    baseline = baseline_pick(pool, style, rng)
    after_rng_state = rng.getstate()
    before_board = board_text(game)
    worlds = draw_worlds(before_board, [tile.token() for tile in view.rack],
                         view.bag_count, seed ^ (ply * 0x9E3779B1))
    rows: list[dict[str, Any]] = []
    branch_info: list[tuple[int, int]] = []

    for candidate_index, move in enumerate(pool):
        branch = clone_game(game)
        branch.apply(move)
        after_board = board_text(branch)
        after_owners = owners.copy()
        new_squares = base.added_squares(before_board, after_board)
        after_owners[new_squares.astype(bool)] = view.player + 1
        leave = remove_played_tiles([tile.token() for tile in view.rack], move)
        refill_count = min(len(move.placements), int(view.bag_count))
        first = len(rows)
        for sample in worlds:
            post_rack = leave + sample[:refill_count]
            rows.append(feature_row(after_board, after_owners, view.player, post_rack,
                                    branch.scores, len(branch.bag), ply))
        branch_info.append((first, len(rows)))

    data = base._stack(rows)
    batch = base._torch_batch(data, np.arange(len(rows)))
    with torch.inference_mode():
        logits = model(batch)[0]
        probabilities = torch.softmax(logits, dim=-1).cpu().numpy()
    values = probabilities[:, 2] + 0.5 * probabilities[:, 1]
    estimates = [float(np.mean(values[start:end])) for start, end in branch_info]
    best_index = max(range(len(pool)), key=lambda index: (estimates[index], -index))
    candidate = pool[best_index]
    # Preserve the post-root RNG state used by the unchanged per-game policy.
    rng.setstate(after_rng_state)
    if not any(candidate == move for move in pool) or not any(baseline == move for move in pool):
        raise ValueError("selected action is outside the frozen candidate pool")
    return baseline, candidate, estimates[best_index]


def next_baseline_move(game: Game, lexicon: Lexicon, style: int,
                       rng: random.Random) -> Any:
    view = game.public_view()
    ranked = native_topk_static_equity(view.board, view.rack, lexicon, k=8)
    if ranked:
        return baseline_pick(policy_pool(ranked, style), style, rng)
    exchanges = generate_exchanges(view.rack, view.bag_count)
    return exchanges[rng.randrange(len(exchanges))] if exchanges else pass_move()


def finish_branch(game: Game, root_ply: int, style: int, rng_state: object,
                  lexicon: Lexicon) -> list[int]:
    rng = random.Random()
    rng.setstate(rng_state)
    ply = root_ply + 1
    while not game.over and ply < 180:
        game.apply(next_baseline_move(game, lexicon, style, rng))
        ply += 1
    if not game.over:
        raise RuntimeError("paired continuation exceeded the frozen 180-ply limit")
    return [int(score) for score in game.scores]


def find_root(seed: int, block_start: int, model: OutcomeSpatialValueNet,
              lexicon: Lexicon) -> dict[str, Any] | None:
    style = (seed - block_start) % 3
    rng = random.Random(seed ^ M1122_RNG_XOR)
    game = Game.new(lexicon, seed=seed)
    owners = np.zeros(225, dtype=np.int8)
    for ply in range(180):
        view = game.public_view()
        in_window = 12 <= ply <= 32 and int(view.bag_count) >= 12
        started = time.perf_counter_ns() if in_window else 0
        ranked = native_topk_static_equity(view.board, view.rack, lexicon, k=8)
        if in_window and len(ranked) >= 2:
            baseline, candidate, estimate = candidate_pick(
                game, view, owners, ply, style, ranked, model, rng, seed
            )
            elapsed_ms = (time.perf_counter_ns() - started) / 1_000_000.0
            return {
                "seed": seed, "style": style, "ply": ply,
                "bag": int(view.bag_count), "actor": int(view.player),
                "baseline_move": baseline, "candidate_move": candidate,
                "candidate_mp_estimate": estimate, "decision_ms": elapsed_ms,
                "continuation_rng_state": rng.getstate(), "game": game,
            }
        if ranked:
            move = baseline_pick(policy_pool(ranked, style), style, rng)
        else:
            exchanges = generate_exchanges(view.rack, view.bag_count)
            move = exchanges[rng.randrange(len(exchanges))] if exchanges else pass_move()
        before = board_text(game)
        actor = int(view.player)
        game.apply(move)
        after = board_text(game)
        new_squares = base.added_squares(before, after)
        owners[new_squares.astype(bool)] = actor + 1
        if game.over:
            return None
    return None


def move_key(move: Any) -> str:
    return json.dumps(move.placement_key(), separators=(",", ":"))


def score_diff(scores: list[int], actor: int) -> int:
    return int(scores[actor] - scores[1 - actor])


def match_points(diff: int) -> float:
    return 1.0 if diff > 0 else (0.5 if diff == 0 else 0.0)


def run(args: argparse.Namespace) -> None:
    global LEXICON
    fit = json.loads(FIT.read_text(encoding="utf-8"))
    metadata = fit["models"][MODEL_NAME]
    model_path = Path(metadata["path"])
    if sha256(model_path) != metadata["sha256"]:
        raise ValueError("frozen M1373 candidate model hash mismatch")
    if LEXICON is None:
        path = default_lexicon_path()
        LEXICON = Lexicon(path.read_text(encoding="utf-8").splitlines(), name="NWL23", path=path)
    torch.set_num_threads(4)
    model = OutcomeSpatialValueNet().cpu()
    payload = torch.load(model_path, map_location="cpu", weights_only=True)
    model.load_state_dict(payload["state_dict"])
    model.eval()

    root_start = time.perf_counter()
    roots: list[dict[str, Any]] = []
    for seed in range(args.seed_start, args.seed_start + args.games):
        found = find_root(seed, args.seed_start, model, LEXICON)
        if found is not None:
            roots.append(found)

    latencies = [float(root["decision_ms"]) for root in roots]
    changed = [root for root in roots if root["baseline_move"] != root["candidate_move"]]
    pilot_gate = (len(roots) >= 20 and len(changed) >= 2
                  and max(latencies, default=float("inf")) <= 2050.0
                  and float(np.percentile(latencies, 95)) <= 2000.0)
    if args.mode == "pilot":
        result = {
            "experiment": "M1375", "stage": "pilot_complete",
            "seed_start": args.seed_start, "games_requested": args.games,
            "eligible_roots": len(roots), "changed_actions": len(changed),
            "change_rate": len(changed) / len(roots) if roots else None,
            "decision_latency_ms": {
                "p50": float(np.percentile(latencies, 50)) if latencies else None,
                "p95": float(np.percentile(latencies, 95)) if latencies else None,
                "p99": float(np.percentile(latencies, 99)) if latencies else None,
                "max": max(latencies) if latencies else None,
            },
            "pilot_gate_pass": bool(pilot_gate),
            "terminal_outcomes_opened": False,
            "model_sha256": metadata["sha256"],
            "elapsed_seconds": time.perf_counter() - root_start,
        }
        args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n",
                               encoding="utf-8")
        print(json.dumps(result, indent=2, allow_nan=False))
        return

    if args.mode != "confirm":
        raise ValueError(args.mode)
    rows: list[dict[str, Any]] = []
    for root in roots:
        actor = int(root["actor"])
        baseline_game = clone_game(root["game"])
        candidate_game = clone_game(root["game"])
        baseline_game.apply(root["baseline_move"])
        if root["candidate_move"] == root["baseline_move"]:
            candidate_scores = baseline_game.scores
            baseline_scores = baseline_game.scores
        else:
            candidate_game.apply(root["candidate_move"])
            baseline_scores = finish_branch(
                baseline_game, int(root["ply"]), int(root["style"]),
                root["continuation_rng_state"], LEXICON
            )
            candidate_scores = finish_branch(
                candidate_game, int(root["ply"]), int(root["style"]),
                root["continuation_rng_state"], LEXICON
            )
        baseline_diff = score_diff(baseline_scores, actor)
        candidate_diff = score_diff(candidate_scores, actor)
        rows.append({
            "seed": int(root["seed"]), "style": int(root["style"]), "ply": int(root["ply"]),
            "changed": root["candidate_move"] != root["baseline_move"],
            "baseline_move": move_key(root["baseline_move"]),
            "candidate_move": move_key(root["candidate_move"]),
            "candidate_mp_estimate": float(root["candidate_mp_estimate"]),
            "decision_ms": float(root["decision_ms"]),
            "baseline_spread_actor": baseline_diff,
            "candidate_spread_actor": candidate_diff,
            "baseline_mp_actor": match_points(baseline_diff),
            "candidate_mp_actor": match_points(candidate_diff),
        })
    if not rows:
        raise ValueError("confirmation produced no eligible roots")
    mp_delta = np.asarray([row["candidate_mp_actor"] - row["baseline_mp_actor"] for row in rows])
    spread_delta = np.asarray([row["candidate_spread_actor"] - row["baseline_spread_actor"] for row in rows], dtype=float)
    bootstrap_rng = np.random.default_rng(137530001)
    bootstrap = np.empty(20_000, dtype=np.float64)
    for index in range(len(bootstrap)):
        bootstrap[index] = np.mean(bootstrap_rng.choice(mp_delta, size=len(mp_delta), replace=True))
    ci95 = np.percentile(bootstrap, [2.5, 97.5]).tolist()
    latencies = np.asarray([row["decision_ms"] for row in rows], dtype=float)
    changed_count = sum(bool(row["changed"]) for row in rows)
    gate = (len(rows) >= 80 and changed_count / len(rows) >= 0.05
            and float(np.mean(mp_delta)) >= 0.05 and ci95[0] > 0.0
            and float(np.percentile(latencies, 95)) <= 2000.0
            and float(np.max(latencies)) <= 2050.0)
    result = {
        "experiment": "M1375", "stage": "paired_terminal_complete",
        "seed_start": args.seed_start, "games_requested": args.games,
        "eligible_roots": len(rows), "changed_actions": changed_count,
        "change_rate": changed_count / len(rows),
        "mean_paired_match_point_delta_candidate_minus_baseline": float(np.mean(mp_delta)),
        "paired_match_point_delta_ci95": ci95,
        "mean_paired_spread_delta_candidate_minus_baseline": float(np.mean(spread_delta)),
        "paired_spread_delta_ci95": np.percentile(spread_delta, [2.5, 97.5]).tolist(),
        "decision_latency_ms": {
            "p50": float(np.percentile(latencies, 50)),
            "p95": float(np.percentile(latencies, 95)),
            "p99": float(np.percentile(latencies, 99)),
            "max": float(np.max(latencies)),
        },
        "advance_to_external_test": bool(gate),
        "bootstrap_seed": 137530001,
        "bootstrap_replicates": len(bootstrap),
        "model_sha256": metadata["sha256"],
        "roots": rows,
        "elapsed_seconds": time.perf_counter() - root_start,
    }
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n",
                           encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "roots"},
                     indent=2, allow_nan=False))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("pilot", "confirm"), required=True)
    parser.add_argument("--seed-start", type=int, required=True)
    parser.add_argument("--games", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not PREREG.is_file() or not FIT.is_file():
        raise FileNotFoundError("M1375 preregistration or frozen M1373 fit is missing")
    if args.output.exists():
        raise FileExistsError(args.output)
    run(args)


if __name__ == "__main__":
    main()


