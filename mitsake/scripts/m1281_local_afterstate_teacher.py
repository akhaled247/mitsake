from __future__ import annotations

import gzip
import hashlib
import json
import math
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"))

import m1277_macondo_model_root_transfer as teacher
import m1279_teacher_root_terminal_transfer as terminal
from scrabble_engine.board import Board
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_exchanges, generate_plays, notation, pass_move
from scrabble_engine.native_bridge import _ensure_trie

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCE = EXP / "M1279_teacher_root_terminal_transfer.json"
PREREG = EXP / "M1281_local_afterstate_teacher_preregistration.md"
DATA = EXP / "M1281_local_afterstate_teacher.jsonl.gz"
RESULT = EXP / "M1281_local_afterstate_teacher_result.json"
BOOTSTRAPS = 20_000
BOOTSTRAP_SEED = 128109001
RIDGE = 10.0


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def hist(tiles) -> list[float]:
    out = [0.0] * 27
    for item in tiles:
        out[26 if item.is_blank else ord(item.letter.upper()) - ord("A")] += 1.0
    return out


def features(board: Board, leave, score_diff: int, move_score: int, placements: int,
             bag_count: int, opponent_rack_size: int, consecutive_zeros: int) -> list[float]:
    occupancy, tile_counts = [], [0.0] * 27
    row_counts, col_counts = [0.0] * 15, [0.0] * 15
    for r in range(15):
        for c in range(15):
            cell = board.grid[r][c]
            occupied = cell is not None
            occupancy.append(float(occupied))
            if occupied:
                tile_counts[26 if cell.is_blank else ord(cell.letter.upper()) - ord("A")] += 1.0
                row_counts[r] += 1.0
                col_counts[c] += 1.0
    return [
        *occupancy, *tile_counts, *hist(leave), *row_counts, *col_counts,
        float(score_diff), float(move_score), float(placements), float(placements == 7),
        float(bag_count), float(opponent_rack_size), float(consecutive_zeros),
    ]


def action_for(game: Game, text: str):
    view = game.public_view(game.turn)
    for move in generate_plays(game.board, game.racks[game.turn], game.lexicon):
        if notation(game.board, move) == text:
            return move
    for move in generate_exchanges(view.rack, view.bag_count):
        if notation(game.board, move) == text:
            return move
    move = pass_move()
    if notation(game.board, move) == text:
        return move
    raise RuntimeError(f"trace action is not legal: {text!r}")


def root_feature(view, move) -> list[float]:
    board = view.board.copy()
    leave = list(view.rack)
    for placement in move.placements:
        board.place(placement.row, placement.col,
                    terminal.Tile(placement.letter, placement.is_blank))
        leave.remove(terminal.Tile("?", True) if placement.is_blank
                     else terminal.Tile(placement.letter, False))
    after_score = int(view.scores[0]) + int(move.score)
    return features(board, leave, after_score - int(view.scores[1]), int(move.score),
                    len(move.placements), int(view.bag_count),
                    int(view.opponent_rack_size), int(view.consecutive_zeros))


def extract() -> dict:
    if DATA.exists() or RESULT.exists():
        raise SystemExit("M1281 extraction is one-shot; refusing to overwrite artifacts")
    if not PREREG.is_file() or not SOURCE.is_file():
        raise SystemExit("M1281 preregistration or M1279 source missing")
    source = json.loads(SOURCE.read_text(encoding="utf-8-sig"))
    if source.get("status") != "COMPLETE" or len(source.get("rows", [])) != 8:
        raise RuntimeError("M1279 source contract mismatch")
    frozen = json.loads((EXP / "M1277_macondo_model_root_transfer.json").read_text(encoding="utf-8-sig"))
    positions, trace_hashes = teacher.select_positions()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lexicon)
    root_rows = []
    sample_count = 0
    with gzip.open(DATA, "wt", encoding="utf-8", newline="\n", compresslevel=6) as stream:
        for index, (position, frozen_row, result_row) in enumerate(
            zip(positions, frozen["rows"], source["rows"], strict=True)
        ):
            view = teacher.codec.parse_view(position["view_raw"], lexicon)
            roots_by_key = {teacher.move_key(move): move
                            for move in generate_plays(view.board, view.rack, lexicon)}
            root_moves = [roots_by_key[key] for key in frozen_row["candidate_root_ids"]]
            equity_move = root_moves[int(result_row["root_indices"]["equity"])]
            model_move = root_moves[int(result_row["root_indices"]["model"])]
            root_rows.append({
                "cluster": int(position["cluster"]),
                "equity": root_feature(view, equity_move),
                "model": root_feature(view, model_move),
                "games": [],
            })
            template = terminal.root_game(view)
            for game_record in result_row["games"]["depth1_search"]:
                hidden, bag_order = terminal.physical_assignment(
                    view.unseen, view.opponent_rack_size, int(game_record["assignment_seed"]))
                game = Game.from_dict(template.to_dict(), template.lexicon)
                game.racks[1] = [terminal.tile(token) for token in hidden]
                game.bag = [terminal.tile(token) for token in reversed(bag_order)]
                game.assert_tile_invariant()
                if game_record["public_action_trace"][0]["action"] != game_record["root_action"]:
                    raise RuntimeError("root action mismatch before replay")
                for event_index, event in enumerate(game_record["public_action_trace"]):
                    if int(event["player"]) != game.turn:
                        raise RuntimeError("trace actor/turn mismatch")
                    move = action_for(game, str(event["action"]))
                    actor = game.turn
                    before_rack = list(game.racks[actor])
                    bag_count = len(game.bag)
                    leave = before_rack.copy()
                    if move.kind == "play":
                        for placement in move.placements:
                            leave.remove(terminal.Tile("?", True) if placement.is_blank
                                         else terminal.Tile(placement.letter, False))
                    old_score = int(game.scores[actor])
                    game.apply(move)
                    if move.kind == "play":
                        vector = features(game.board, leave,
                            int(game.scores[actor]) - int(game.scores[1 - actor]),
                            int(move.score), len(move.placements), bag_count,
                            len(game.racks[1 - actor]), game.consecutive_zeros)
                        target = (1.0 if game_record["spread_actor_minus_opponent"] > 0 else
                                  0.0 if game_record["spread_actor_minus_opponent"] < 0 else 0.5)
                        if actor == 1:
                            target = 1.0 - target
                        stream.write(json.dumps([int(position["cluster"]), target, vector],
                                                separators=(",", ":")) + "\n")
                        sample_count += 1
                    if int(game.scores[actor]) - old_score != int(event["score"]):
                        raise RuntimeError("replayed move score mismatch")
                    if event_index == 0 and notation(template.board, move) != game_record["root_action"]:
                        raise RuntimeError("root notation mismatch")
                spread = int(terminal._utility(game, 0))
                if spread != int(game_record["spread_actor_minus_opponent"]):
                    raise RuntimeError("replayed terminal spread mismatch")
                if not game.over:
                    raise RuntimeError("replayed game did not terminate")
                root_rows[index]["games"].append({
                    "world": int(game_record["world_index"]),
                    "root": str(game_record["root_candidate"]),
                    "mp": float(game_record["match_points"]),
                    "spread": spread,
                })
            print(f"replayed cluster={position['cluster']} samples={sample_count}", flush=True)
    for row in root_rows:
        stream_line = json.dumps({"root": row}, separators=(",", ":"))
        with gzip.open(DATA, "at", encoding="utf-8", newline="\n", compresslevel=6) as stream:
            stream.write(stream_line + "\n")
    return {"sample_count": sample_count, "root_rows": root_rows,
            "trace_hashes": trace_hashes, "source_sha256": sha(SOURCE)}


def preflight() -> dict:
    source = json.loads(SOURCE.read_text(encoding="utf-8-sig"))
    frozen = json.loads((EXP / "M1277_macondo_model_root_transfer.json").read_text(encoding="utf-8-sig"))
    positions, _ = teacher.select_positions()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lexicon)
    position, result_row = positions[0], source["rows"][0]
    view = teacher.codec.parse_view(position["view_raw"], lexicon)
    roots = {teacher.move_key(move): move for move in generate_plays(view.board, view.rack, lexicon)}
    selected = frozen["rows"][0]["candidate_root_ids"]
    if len(selected) != 6:
        raise RuntimeError("M1277 root pool width changed")
    root_move = roots[selected[int(result_row["root_indices"]["equity"])]]
    vector = root_feature(view, root_move)
    if len(vector) != 316:
        raise RuntimeError("root feature width mismatch")
    game_record = result_row["games"]["depth1_search"][0]
    hidden, bag_order = terminal.physical_assignment(
        view.unseen, view.opponent_rack_size, int(game_record["assignment_seed"]))
    game = terminal.root_game(view)
    game.racks[1] = [terminal.tile(token) for token in hidden]
    game.bag = [terminal.tile(token) for token in reversed(bag_order)]
    game.assert_tile_invariant()
    rows = 0
    for event in game_record["public_action_trace"]:
        move = action_for(game, str(event["action"]))
        actor = game.turn
        leave = list(game.racks[actor])
        if move.kind == "play":
            for placement in move.placements:
                leave.remove(terminal.Tile("?", True) if placement.is_blank
                             else terminal.Tile(placement.letter, False))
            game.apply(move)
            _ = features(game.board, leave,
                         int(game.scores[actor]) - int(game.scores[1 - actor]),
                         int(move.score), len(move.placements), len(game.bag),
                         len(game.racks[1 - actor]), game.consecutive_zeros)
            rows += 1
        else:
            game.apply(move)
    spread = int(terminal._utility(game, 0))
    if not game.over or spread != int(game_record["spread_actor_minus_opponent"]):
        raise RuntimeError("M1281 replay preflight terminal mismatch")
    result = {"experiment": "M1281", "status": "PREFLIGHT_PASS",
              "cluster": int(position["cluster"]), "replayed_actions": len(game_record["public_action_trace"]),
              "play_feature_rows": rows, "feature_width": len(vector), "terminal_spread": spread}
    print(json.dumps(result, indent=2))
    return result


def fit() -> dict:
    import numpy as np

    samples, roots = [], []
    with gzip.open(DATA, "rt", encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            if "root" in row:
                roots.append(row["root"])
            else:
                samples.append(row)
    clusters = sorted({int(row[0]) for row in samples})
    if len(clusters) != 8:
        raise RuntimeError("M1281 requires all eight source clusters")
    y = np.asarray([row[1] for row in samples], dtype=np.float64)
    x = np.asarray([row[2] for row in samples], dtype=np.float64)
    if x.shape[1] != 316:
        raise RuntimeError(f"feature width mismatch: {x.shape}")
    predictions, baseline_predictions = {}, {}
    root_picks, root_values = {}, {}
    cluster_mse, cluster_base_mse = {}, {}
    for held in clusters:
        train = np.asarray([int(row[0]) != held for row in samples])
        test = ~train
        mean = float(y[train].mean())
        mu = x[train].mean(axis=0)
        scale = x[train].std(axis=0)
        scale[scale < 1e-8] = 1.0
        z = (x[train] - mu) / scale
        z_test = (x[test] - mu) / scale
        z = np.column_stack((np.ones(len(z)), z))
        z_test = np.column_stack((np.ones(len(z_test)), z_test))
        penalty = np.eye(z.shape[1], dtype=np.float64) * RIDGE
        penalty[0, 0] = 0.0
        beta = np.linalg.solve(z.T @ z + penalty, z.T @ y[train])
        pred = np.clip(z_test @ beta, 0.0, 1.0)
        cluster_ids = np.asarray([int(row[0]) for row in samples])[test]
        cluster_mse[held] = float(np.mean((pred - y[test]) ** 2))
        cluster_base_mse[held] = float(np.mean((mean - y[test]) ** 2))
        root = next(row for row in roots if int(row["cluster"]) == held)
        root_x = np.asarray([root["equity"], root["model"]], dtype=np.float64)
        root_z = (root_x - mu) / scale
        root_z = np.column_stack((np.ones(2), root_z))
        values = np.clip(root_z @ beta, 0.0, 1.0)
        pick = "model" if values[1] > values[0] else "equity"
        root_picks[held] = pick
        root_values[held] = {"equity": float(values[0]), "model": float(values[1])}
    deltas = []
    spread_deltas = []
    for held in clusters:
        row = next(item for item in roots if int(item["cluster"]) == held)
        by_world = {int(g["world"]): {} for g in row["games"]}
        for game in row["games"]:
            by_world[int(game["world"])][game["root"]] = game
        chosen = root_picks[held]
        deltas.append([by_world[w][chosen]["mp"] - by_world[w]["equity"]["mp"]
                       for w in sorted(by_world)])
        spread_deltas.append([by_world[w][chosen]["spread"] - by_world[w]["equity"]["spread"]
                              for w in sorted(by_world)])
    rng = random.Random(BOOTSTRAP_SEED)
    boots = []
    for _ in range(BOOTSTRAPS):
        values = []
        for _cluster in range(len(clusters)):
            ci = rng.randrange(len(clusters))
            worlds = deltas[ci]
            values.append(statistics.fmean(worlds[rng.randrange(len(worlds))]
                                           for _ in worlds))
        boots.append(statistics.fmean(values))
    boots.sort()
    mean_delta = statistics.mean(statistics.mean(row) for row in deltas)
    output = {
        "experiment": "M1281", "status": "COMPLETE_SCREEN",
        "source_sha256": sha(SOURCE), "feature_data_sha256": sha(DATA),
        "samples": len(samples), "feature_width": int(x.shape[1]), "clusters": clusters,
        "ridge_lambda": RIDGE, "heldout_action_mse": cluster_mse,
        "heldout_fold_mean_mse": cluster_base_mse,
        "mean_heldout_mse": statistics.mean(cluster_mse.values()),
        "mean_fold_mean_mse": statistics.mean(cluster_base_mse.values()),
        "root_picks": root_picks, "root_predictions": root_values,
        "root_switches": sum(value == "model" for value in root_picks.values()),
        "root_match_point_delta": mean_delta,
        "root_match_point_hierarchical_bootstrap_95_ci": [
            boots[int(.025 * (BOOTSTRAPS - 1))], boots[int(.975 * (BOOTSTRAPS - 1))]],
        "root_mean_spread_delta": statistics.mean(statistics.mean(row) for row in spread_deltas),
        "limitations": ["Cross-fitted reuse of M1279 worlds; not independent confirmation.",
                        "Eight independent source clusters; training continuations are policy-dependent.",
                        "No production integration, external strength claim, or champion inference."],
    }
    with RESULT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(output, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({k: output[k] for k in (
        "samples", "mean_heldout_mse", "mean_fold_mean_mse", "root_switches",
        "root_match_point_delta", "root_match_point_hierarchical_bootstrap_95_ci")}, indent=2))
    return output


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("preflight", "extract", "fit"))
    args = parser.parse_args()
    if args.mode == "preflight":
        preflight()
    elif args.mode == "extract":
        metadata = extract()
        print(json.dumps({"samples": metadata["sample_count"], "clusters": len(metadata["root_rows"])}))
    else:
        fit()
