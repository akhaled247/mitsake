from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_exchanges, pass_move
from scrabble_engine.native_bridge import native_list_plays, native_topk_static_equity
from scrabble_engine.board import PREMIUMS

import m1243_spatial_value as base
from m1373_spatial_outcome import OutcomeSpatialValueNet


EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
FIT = EXP / "M1373_models/fit.json"
MODEL = EXP / "M1373_models/candidate.pt"
PREREG = EXP / "M1400_frozen_spatial_proposal_activation_preregistration.md"
OUTPUT = EXP / "M1400_frozen_spatial_proposal_activation_results.json"
START_SEED = 14000001
GAMES = 120
BOOTSTRAP_SEED = 14000123
M1122_RNG_XOR = 0x4D31313231
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ?"
PREMIUM_SCORE = {"": 0.0, "DL": 1.0, "TL": 2.0, "DW": 3.0, "TW": 4.0}
PREMIUM_FLAT = np.asarray([PREMIUM_SCORE[cell] for row in PREMIUMS for cell in row], dtype=np.float32)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def source_freeze() -> dict:
    import scrabble_native

    paths = (
        Path(__file__).resolve(), PREREG, FIT, MODEL,
        ROOT / "training/m1373_spatial_outcome.py",
        ROOT / "training/m1243_spatial_value.py",
        ROOT / "mitsake/scripts/m1122_leaf_selfplay.py",
        ROOT / "mitsake/scrabble_native/src/lib.rs",
        default_lexicon_path(),
        Path(scrabble_native.__file__).resolve(),
    )
    return {
        "experiment": "M1400",
        "stage": "PREINVOCATION_SOURCE_MODEL_AND_DATA_FREEZE",
        "git_head": __import__("subprocess").check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "files": {
            (path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else str(path)):
            {"bytes": path.stat().st_size, "sha256": sha256(path)}
            for path in paths
        },
    }


def board_text(game: Game) -> str:
    return "".join("." if tile is None else tile.token() for row in game.board.grid for tile in row)


def policy_move(game: Game, lexicon, rng: random.Random, style: int):
    view = game.public_view()
    ranked = native_topk_static_equity(view.board, view.rack, lexicon, k=8)
    if ranked:
        pool = ranked[: min((2, 4, 8)[style], len(ranked))]
        if style == 0:
            return pool[0][1]
        exponent = 0.65 + 0.25 * style
        return rng.choices(
            [move for _, move in pool],
            weights=[1.0 / (i + 1) ** exponent for i in range(len(pool))],
            k=1,
        )[0]
    exchanges = generate_exchanges(view.rack, view.bag_count)
    return exchanges[rng.randrange(len(exchanges))] if exchanges else pass_move()


def feature_row(game: Game, owners_abs: np.ndarray, actor: int, ply: int, kind: str) -> dict:
    board = board_text(game)
    rack = [tile.token() for tile in game.racks[actor]]
    owner = np.where(owners_abs == actor + 1, 1, np.where(owners_abs == (1 - actor) + 1, 2, 0)).astype(np.int64)
    rack_counts, unseen_counts = base._rack_and_unseen(board, rack)
    score_me, score_opp = int(game.scores[actor]), int(game.scores[1 - actor])
    rack_chars = [tile.upper() for tile in rack]
    one_hot = (float(kind == "play"), float(kind == "exchange"), float(kind == "pass"))
    return {
        "tile": base._board_ids(board),
        "owner": owner,
        "premium": base.PREMIUMS_FLAT.copy(),
        "tile_counts": np.stack((rack_counts, unseen_counts), axis=1),
        "globals": np.asarray([
            (score_me - score_opp) / 500.0, score_me / 500.0, score_opp / 500.0,
            len(game.bag) / 100.0, board.count(".") / 225.0, int(ply) / 180.0,
            len(rack_chars) / 7.0, sum(t in "AEIOU" for t in rack_chars) / 7.0,
            rack_chars.count("S") / 2.0, rack_chars.count("?") / 2.0,
            *one_hot,
        ], dtype=np.float32),
        "next_opp": np.zeros(225, dtype=np.float32),
        "next_self": np.zeros(225, dtype=np.float32),
    }


def collect_game(seed: int, lexicon) -> list[dict]:
    style = (seed - START_SEED) % 3
    rng = random.Random(seed ^ M1122_RNG_XOR)
    game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
    owners_abs = np.zeros(225, dtype=np.int8)
    pending: list[dict | None] = [None, None]
    rows: list[dict] = []
    ply = 0
    while not game.over and ply < 180:
        actor = game.turn
        view = game.public_view(actor)
        ranked = native_topk_static_equity(view.board, view.rack, lexicon, k=8)
        if ranked:
            pool = ranked[: min((2, 4, 8)[style], len(ranked))]
            if style == 0:
                move = pool[0][1]
            else:
                exponent = 0.65 + 0.25 * style
                move = rng.choices(
                    [candidate for _, candidate in pool],
                    weights=[1.0 / (i + 1) ** exponent for i in range(len(pool))],
                    k=1,
                )[0]
        else:
            exchanges = generate_exchanges(view.rack, view.bag_count)
            move = exchanges[rng.randrange(len(exchanges))] if exchanges else pass_move()

        before = board_text(game)
        legal_union = None
        if pending[actor] is not None and move.kind == "play":
            legal_moves = native_list_plays(view.board, view.rack, lexicon)
            legal_union = np.zeros(225, dtype=np.float32)
            for legal in legal_moves:
                for placement in legal.placements:
                    legal_union[placement.row * 15 + placement.col] = 1.0
        game.apply(move)
        after = board_text(game)
        new_squares = base.added_squares(before, after)
        owners_abs[new_squares.astype(bool)] = actor + 1

        if pending[actor] is not None and move.kind == "play":
            rows.append({
                "seed": seed,
                "features": pending[actor],
                "target": new_squares,
                "legal_union": legal_union,
            })
        pending[actor] = None
        if not game.over:
            pending[actor] = feature_row(game, owners_abs, actor, ply, move.kind)
        ply += 1
    if not game.over:
        raise RuntimeError(f"fresh proposal game {seed} exceeded 180 plies")
    return rows


def sigmoid(values: np.ndarray) -> np.ndarray:
    values = np.clip(values, -40.0, 40.0)
    return 1.0 / (1.0 + np.exp(-values))


def average_precision(scores: np.ndarray, target: np.ndarray) -> float:
    relevant = target.astype(bool)
    count = int(relevant.sum())
    if count == 0:
        return float("nan")
    order = np.argsort(-scores, kind="stable")
    hits = relevant[order]
    precision = np.cumsum(hits) / np.arange(1, len(hits) + 1)
    return float(precision[hits].mean())


def expected_random_ap(k: int, n: int = 225) -> float:
    harmonic = sum(1.0 / i for i in range(1, n + 1))
    return (harmonic + ((k - 1) / (n - 1)) * (n - harmonic)) / n


def bootstrap_ci(values: list[float], seed: int) -> list[float]:
    rng = random.Random(seed)
    samples = sorted(
        statistics.fmean(values[rng.randrange(len(values))] for _ in values)
        for _ in range(20_000)
    )
    return [samples[499], samples[19_499]]


def main() -> int:
    if OUTPUT.exists():
        raise SystemExit("refusing to overwrite M1400 results")
    if not PREREG.is_file() or not FIT.is_file() or not MODEL.is_file():
        raise RuntimeError("M1400 preregistration or frozen model is missing")
    fit = json.loads(FIT.read_text(encoding="utf-8"))
    model_meta = fit["models"]["candidate"]
    if sha256(MODEL) != model_meta["sha256"]:
        raise RuntimeError("frozen M1373 candidate model hash mismatch")
    frozen = source_freeze()
    (EXP / "M1400_source_freeze.json").write_text(json.dumps(frozen, indent=2) + "\n", encoding="utf-8")
    torch.set_num_threads(1)
    model = OutcomeSpatialValueNet().cpu().eval()
    model.load_state_dict(torch.load(MODEL, map_location="cpu", weights_only=True)["state_dict"])
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    started = time.perf_counter()
    records: list[dict] = []
    by_seed_count: dict[int, int] = defaultdict(int)
    for seed in range(START_SEED, START_SEED + GAMES):
        game_rows = collect_game(seed, lexicon)
        records.extend(game_rows)
        by_seed_count[seed] = len(game_rows)

    feature_rows = [row["features"] for row in records]
    data = base._stack(feature_rows)
    batch = base._torch_batch(data, np.arange(len(feature_rows)))
    with torch.inference_mode():
        outputs = model(batch)
        self_scores = sigmoid(outputs[2].numpy())
        win_scores = sigmoid(outputs[4].numpy())

    per_game: dict[int, dict[str, list[float]]] = {
        seed: {key: [] for key in (
            "self_ap", "win_ap", "premium_ap", "random_ap",
            "self_recall", "win_recall", "premium_recall",
            "self_legal20", "win_legal20", "premium_legal20",
        )}
        for seed in range(START_SEED, START_SEED + GAMES)
    }
    for index, record in enumerate(records):
        target = record["target"]
        legal = record["legal_union"]
        length = int(target.sum())
        self_score = self_scores[index]
        win_score = win_scores[index]
        premium = PREMIUM_FLAT.copy()
        self_ap = average_precision(self_score, target)
        win_ap = average_precision(win_score, target)
        premium_ap = average_precision(premium, target)
        random_ap = expected_random_ap(length)
        k_order = np.argsort(-self_score, kind="stable")[:length]
        win_order = np.argsort(-win_score, kind="stable")[:length]
        premium_order = np.argsort(-premium, kind="stable")[:length]
        top20_self = np.argsort(-self_score, kind="stable")[:20]
        top20_win = np.argsort(-win_score, kind="stable")[:20]
        top20_premium = np.argsort(-premium, kind="stable")[:20]
        metrics = per_game[record["seed"]]
        metrics["self_ap"].append(self_ap)
        metrics["win_ap"].append(win_ap)
        metrics["premium_ap"].append(premium_ap)
        metrics["random_ap"].append(random_ap)
        metrics["self_recall"].append(float(target[k_order].sum() / length))
        metrics["win_recall"].append(float(target[win_order].sum() / length))
        metrics["premium_recall"].append(float(target[premium_order].sum() / length))
        metrics["self_legal20"].append(float(legal[top20_self].mean()))
        metrics["win_legal20"].append(float(legal[top20_win].mean()))
        metrics["premium_legal20"].append(float(legal[top20_premium].mean()))

    game_results = []
    for seed, values in per_game.items():
        if not values["win_ap"]:
            continue
        game_results.append({"seed": seed, **{key: statistics.fmean(rows) for key, rows in values.items()},
                             "transitions": by_seed_count[seed]})
    def metric_ci(key: str, against: str | None = None):
        vals = [row[key] - row[against] if against else row[key] for row in game_results]
        return {"mean": statistics.fmean(vals), "ci95": bootstrap_ci(vals, BOOTSTRAP_SEED)}

    summary = {
        "experiment": "M1400",
        "status": "SCREEN_COMPLETE",
        "seed_start": START_SEED,
        "games": GAMES,
        "games_with_observed_placement": len(game_results),
        "observed_transitions": len(records),
        "model_path": str(MODEL.relative_to(ROOT)),
        "model_sha256": sha256(MODEL),
        "source_freeze": frozen,
        "model_architecture": "M1373 frozen OutcomeSpatialValueNet candidate; no retraining",
        "mean_seconds_per_game": round((time.perf_counter() - started) / GAMES, 5),
        "metrics": {
            "self_square_ap": metric_ci("self_ap"),
            "self_win_square_ap": metric_ci("win_ap"),
            "premium_ap": metric_ci("premium_ap"),
            "random_expected_ap": metric_ci("random_ap"),
            "self_win_ap_minus_premium": metric_ci("win_ap", "premium_ap"),
            "self_win_ap_minus_random": metric_ci("win_ap", "random_ap"),
            "self_win_length_matched_recall": metric_ci("win_recall"),
            "premium_length_matched_recall": metric_ci("premium_recall"),
            "self_win_top20_legal_coverage": metric_ci("win_legal20"),
            "premium_top20_legal_coverage": metric_ci("premium_legal20"),
            "self_win_top20_legal_delta": metric_ci("win_legal20", "premium_legal20"),
        },
        "game_cluster_bootstrap_resamples": 20_000,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "outcomes_or_hidden_tiles_used": False,
        "state_rows_or_placements_written": False,
        "per_game_metrics": game_results,
    }
    summary["advance"] = (
        summary["metrics"]["self_win_ap_minus_premium"]["ci95"][0] > 0.0
        and summary["metrics"]["self_win_ap_minus_random"]["ci95"][0] > 0.0
        and summary["metrics"]["self_win_top20_legal_delta"]["mean"] >= 0.0
    )
    OUTPUT.write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({key: summary[key] for key in (
        "status", "games", "games_with_observed_placement", "observed_transitions", "metrics", "advance"
    )}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
