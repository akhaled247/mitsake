"""M1360 fresh self-play and fixed linear fitted-TD(lambda) afterstate pilot."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble/AI_Vault/experiments"
sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon, default_lexicon_path
from scrabble_engine.moves import generate_exchanges, pass_move
from scrabble_engine.native_bridge import native_topk_static_equity
from m1122_leaf_model import features

LEX = None


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def init_worker(path: str) -> None:
    global LEX
    LEX = Lexicon(Path(path).read_text(encoding="utf-8").splitlines(), name="NWL23", path=path)


def run_game(args):
    seed, split = args
    style = (seed - 13600001) % 3
    rng = random.Random(seed ^ 0x4D313630)
    game = Game.new(LEX, seed=seed, endgame_mode="wespa_double")
    agents = [SearchAgent(seed=seed * 101 + p, candidates=6, trials=4, rollout_depth=1,
                          rollout_depth_ms_cap=2000, candidate_pool="equity",
                          reply_eval="max_score", rollout_utility="legacy",
                          exact_endgame=True, exact_endgame_tile_threshold=6,
                          reject_score_sacrifice_override=True,
                          total_decision_deadline_ms=2000,
                          search_cooperative_movegen_deadline=True,
                          search_decision_deadline_reserve_ms=20)
              for p in range(2)] if style == 1 else None
    rows = []
    ply = 0
    while not game.over and ply < 180:
        view = game.public_view()
        if style == 1:
            move = agents[game.turn].choose(view)
        else:
            ranked = native_topk_static_equity(view.board, view.rack, LEX, k=8)
            exchanges = generate_exchanges(view.rack, view.bag_count)
            if ranked:
                pool = ranked[:1] if style == 0 else ranked[:min(4, len(ranked))]
                move = pool[0][1] if style == 0 else rng.choices(
                    [item[1] for item in pool],
                    weights=[1.0 / (i + 1) ** 0.9 for i in range(len(pool))], k=1)[0]
            elif exchanges:
                move = exchanges[rng.randrange(len(exchanges))]
            else:
                move = pass_move()
        actor = game.turn
        move_score = int(getattr(move, "score", 0))
        game.apply(move)
        board = "".join("." if tile is None else tile.token()
                       for row in game.board.grid for tile in row)
        rows.append({"game_seed": seed, "ply": ply, "actor": actor, "board": board,
                     "rack": [tile.token() for tile in game.racks[actor]],
                     "scores": list(game.scores), "bag": len(game.bag),
                     "kind": move.kind, "move_score": move_score,
                     "terminal_afterstate": bool(game.over), "split": split})
        ply += 1
    if not game.over:
        raise RuntimeError(f"game {seed} exceeded 180 plies")
    for row in rows:
        actor = int(row["actor"])
        current = int(row["scores"][actor] - row["scores"][1 - actor])
        terminal = int(game.scores[actor] - game.scores[1 - actor])
        row["margin"] = current
        row["terminal_margin"] = terminal
        row["terminal_residual"] = terminal - current
        row["wdl"] = 1 if terminal > 0 else 0 if terminal == 0 else -1
    return {"seed": seed, "split": split, "style": style,
            "final_scores": game.scores, "plies": ply, "rows": rows}


def generate(args) -> None:
    lex_path = args.lexicon.resolve()
    lex_sha = digest(lex_path)
    if args.output.exists():
        raise FileExistsError(args.output)
    jobs = [(seed, args.split) for seed in range(args.start_seed, args.start_seed + args.games)]
    with args.output.open("x", encoding="utf-8", newline="\n") as out, ProcessPoolExecutor(
        max_workers=args.workers, initializer=init_worker, initargs=(str(lex_path),)
    ) as pool:
        out.write(json.dumps({"header": {"experiment": "M1360", "seed_start": args.start_seed,
                   "games": args.games, "split": args.split, "lexicon_sha256": lex_sha,
                   "policy_mixture": "static top-1; champion 6x4; stochastic top-4",
                   "afterstate": "actor post-action and post-refill rack; scores after action",
                   "target": "actor-relative score-margin increments plus exact terminal residual",
                   "feature_version": "m1122-board-letter-rack-phase-v1"}}) + "\n")
        out.flush()
        os.fsync(out.fileno())
        for index, row in enumerate(pool.map(run_game, jobs, chunksize=1), start=1):
            out.write(json.dumps(row, separators=(",", ":"), allow_nan=False) + "\n")
            out.flush()
            os.fsync(out.fileno())
            if index % 10 == 0:
                print(f"M1360 {args.split} {index}/{args.games}", flush=True)


def load(path: Path, expected_split: str):
    games = []
    with path.open(encoding="utf-8") as stream:
        header = json.loads(next(stream))["header"]
        if header["experiment"] != "M1360" or header["split"] != expected_split:
            raise ValueError("M1360 data header mismatch")
        for line in stream:
            if line.strip():
                game = json.loads(line)
                if game["split"] != expected_split:
                    raise ValueError("mixed split in M1360 data")
                games.append(game)
    return header, games


def train(args) -> None:
    train_header, train_games = load(args.train, "train")
    val_header, val_games = load(args.validation, "validation")
    train_seeds = {int(game["seed"]) for game in train_games}
    val_seeds = {int(game["seed"]) for game in val_games}
    if len(train_games) != 120 or len(val_games) != 24 or train_seeds & val_seeds:
        raise ValueError("M1360 train/validation counts or seed disjointness failed")
    train_rows = [row for game in train_games for row in game["rows"]]
    val_rows = [row for game in val_games for row in game["rows"]]
    if any(row["game_seed"] not in train_seeds for row in train_rows):
        raise ValueError("training game provenance mismatch")
    x_train = np.stack([features(row) for row in train_rows]).astype(np.float64)
    x_val = np.stack([features(row) for row in val_rows]).astype(np.float64)
    mean, scale = x_train.mean(axis=0), x_train.std(axis=0)
    scale[scale < 1e-6] = 1.0
    z_train, z_val = (x_train - mean) / scale, (x_val - mean) / scale
    y_train = np.asarray([row["terminal_residual"] for row in train_rows], dtype=np.float64)
    y_val = np.asarray([row["terminal_residual"] for row in val_rows], dtype=np.float64)
    # Fixed semi-gradient fitted TD(lambda); state targets are computed per
    # actor trajectory, so a player's value never changes perspective.
    game_offsets = {}
    row_index = {id(row): index for index, row in enumerate(train_rows)}
    by_seed_actor = {}
    for game in train_games:
        for actor in (0, 1):
            ordered = [row for row in game["rows"] if int(row["actor"]) == actor]
            ids = [row_index[id(row)] for row in ordered]
            by_seed_actor[(int(game["seed"]), actor)] = (ordered, ids)
    if len(row_index) != len(train_rows):
        raise RuntimeError("TD actor trajectory indexing failed")
    rng = np.random.default_rng(13600001)
    weights = np.zeros(z_train.shape[1], dtype=np.float64)
    bias = 0.0
    lam = 0.7
    pass_rmse = []
    for iteration in range(30):
        predictions = z_train @ weights + bias
        targets = np.empty(len(train_rows), dtype=np.float64)
        for game in train_games:
            for actor in (0, 1):
                ordered, ids = by_seed_actor[(int(game["seed"]), actor)]
                if not ordered:
                    continue
                next_target = None
                for j in range(len(ordered) - 1, -1, -1):
                    row = ordered[j]
                    margin = float(row["margin"])
                    if j + 1 < len(ordered):
                        next_row = ordered[j + 1]
                        reward = float(next_row["margin"]) - margin
                        nxt = predictions[ids[j + 1]]
                        target = reward + (1.0 - lam) * nxt + lam * float(next_target)
                    else:
                        target = float(row["terminal_margin"]) - margin
                    targets[ids[j]] = target
                    next_target = target
        design = np.column_stack((z_train, np.ones(len(z_train))))
        gram = design.T @ design
        gram.flat[::gram.shape[0] + 1] += 0.1
        rhs = design.T @ targets
        fitted = np.linalg.solve(gram, rhs)
        weights, bias = fitted[:-1], float(fitted[-1])
        pred = z_train @ weights + bias
        pass_rmse.append(float(np.sqrt(np.mean((pred - targets) ** 2))))
    val_pred = z_val @ weights + bias
    baseline = float(np.mean(y_train))
    result = {
        "experiment": "M1360", "model": "linear-ridge-fitted-TD(lambda)",
        "feature_version": "m1122-board-letter-rack-phase-v1", "lambda": 0.7,
        "gamma": 1.0, "ridge": 0.1, "passes": 30,
        "train_games": len(train_games), "validation_games": len(val_games),
        "train_rows": len(train_rows), "validation_rows": len(val_rows),
        "terminal_residual_mae": float(np.mean(np.abs(val_pred - y_val))),
        "constant_mean_baseline_mae": float(np.mean(np.abs(y_val - baseline))),
        "terminal_residual_rmse": float(np.sqrt(np.mean((val_pred - y_val) ** 2))),
        "td_target_rmse_last_pass": pass_rmse[-1],
        "policy_styles_train": sorted({game["style"] for game in train_games}),
        "source_data_sha256": {"train": digest(args.train), "validation": digest(args.validation)},
        "train_seed_range": [min(train_seeds), max(train_seeds)],
        "validation_seed_range": [min(val_seeds), max(val_seeds)],
    }
    model = {"experiment": "M1360", "feature_version": result["feature_version"],
             "lambda": lam, "mean": mean.tolist(), "scale": scale.tolist(),
             "weights": weights.tolist(), "bias": bias}
    model_path = args.model
    result_path = args.result
    for path, obj in ((model_path, model), (result_path, result)):
        if path.exists():
            raise FileExistsError(path)
        path.write_text(json.dumps(obj, separators=(",", ":"), allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2), flush=True)


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    fr = sub.add_parser("freeze")
    fr.add_argument("--output", type=Path, required=True)
    g = sub.add_parser("generate")
    g.add_argument("--start-seed", type=int, required=True)
    g.add_argument("--games", type=int, required=True)
    g.add_argument("--split", choices=("train", "validation", "smoke"), required=True)
    g.add_argument("--workers", type=int, default=4)
    g.add_argument("--output", type=Path, required=True)
    g.add_argument("--lexicon", type=Path, default=default_lexicon_path())
    f = sub.add_parser("fit")
    f.add_argument("--train", type=Path, required=True)
    f.add_argument("--validation", type=Path, required=True)
    f.add_argument("--model", type=Path, required=True)
    f.add_argument("--result", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "freeze":
        import platform
        import scrabble_native
        paths = [Path(__file__).resolve(), Path(__file__).with_name("m1122_leaf_model.py"),
                 EXP / "M1360_td_afterstate_preregistration.md",
                 ROOT / "scrabble_engine/agents.py", ROOT / "scrabble_engine/game.py",
                 ROOT / "scrabble_engine/native_bridge.py", ROOT / "scrabble_native/src/search.rs",
                 ROOT / "scrabble_native/src/lib.rs", default_lexicon_path(),
                 Path(scrabble_native.__file__).resolve(),
                 next(Path(scrabble_native.__file__).resolve().parent.glob("scrabble_native*.pyd"))]
        frozen = {"experiment": "M1360", "stage": "FROZEN_BEFORE_SMOKE",
                  "python": sys.version, "platform": platform.platform(),
                  "source_sha256": {str(path.relative_to(REPO)).replace("\\", "/"): digest(path) for path in paths},
                  "train_seeds": [13600001, 13600120], "validation_seeds": [13600201, 13600224],
                  "smoke_seeds": [13600991, 13600992], "action_screen_seeds": [13600301, 13600380]}
        if args.output.exists():
            raise FileExistsError(args.output)
        args.output.write_text(json.dumps(frozen, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(frozen, indent=2), flush=True)
    elif args.command == "generate":
        generate(args)
    else:
        train(args)


if __name__ == "__main__":
    main()
