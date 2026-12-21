"""M1102 sealed-test calibration and fresh-world root-action counterfactuals."""
from __future__ import annotations

import json
import math
import random
import sys
import time
from pathlib import Path

import numpy as np
import torch
from torch.nn import functional as F

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
DECISIONS = EXP / "M1102_selfplay_decisions.jsonl"
TEST_LABELS = EXP / "M1102_labels_test_sealed.jsonl"
TEST_POSITIONS = EXP / "M1102_counterfactual_positions.json"
MODEL_PATH = EXP / "M1102_outcome_model.pt"
LINEAR_PATH = EXP / "M1102_linear_baseline.pt"
TRAIN = EXP / "M1102_training.npz"
VAL = EXP / "M1102_validation.npz"
TRAIN_RESULT = EXP / "M1102_training_result.json"
DATA_FREEZE = EXP / "M1102_training_data_freeze.json"
FREEZE = EXP / "M1102_source_freeze.json"
TEST_FREEZE = EXP / "M1102_test_freeze.json"
RECOVERY = "--recover-integrity-stop" in sys.argv
PREFIX = "M1102_recovery_" if RECOVERY else "M1102_"
TEST_RESULT = EXP / f"{PREFIX}test_result.json"
CF_PROGRESS = EXP / f"{PREFIX}counterfactual_progress.jsonl"
CF_SUMMARY = EXP / f"{PREFIX}counterfactual_summary.json"
TEST_STOP = EXP / f"{PREFIX}test_integrity_stop.json"
WORLD_SEED = 110210001

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game, play_match
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.moves import generate_exchanges, generate_plays, notation, pass_move
from scrabble_engine.native_bridge import _ensure_trie
from scrabble_engine.search_sampling import sample_opponent_rack
from scrabble_engine.tiles import Tile
from scripts.m1102_local_outcome_train import MultiTaskValue, row_feature, sha


def action_list(view):
    return generate_plays(view.board, view.rack, view.lexicon) + generate_exchanges(
        view.rack, view.bag_count
    ) + [pass_move()]


def signature(move):
    return move.kind, move.placement_key(), tuple(getattr(move, "exchange", ()))


def append_sync(path: Path, row: dict) -> None:
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n")
        stream.flush()
        import os
        os.fsync(stream.fileno())


def game_world(view, opprack, bag_order, seed: int) -> Game:
    game = Game.new(view.lexicon, seed=seed)
    game.board = view.board.copy()
    game.racks = [[], []]
    game.racks[view.player] = list(view.rack)
    game.racks[1 - view.player] = list(opprack)
    game.bag = list(bag_order)
    game.scores = list(view.scores)
    game.turn = view.player
    game.consecutive_zeros = int(view.consecutive_zeros)
    game.over = False
    game.end_reason = None
    game.adjustment = None
    game.history = []
    game.assert_tile_invariant()
    return game


def outcomes_for_view(position: dict, baseline, candidate, lexicon, worlds: int = 64,
                      world_seed_base: int = WORLD_SEED) -> list[dict]:
    view = deserialize_view(position["public_view"], lexicon)
    rng = random.Random(world_seed_base + int(position["cluster_seed"]))
    results = []
    for index in range(worlds):
        hidden_rack = sample_opponent_rack(view.unseen, view.opponent_rack_size, rng)
        residual = {str(k): int(v) for k, v in view.unseen.items() if int(v)}
        for tile in hidden_rack:
            token = "?" if tile.is_blank else tile.letter
            residual[token] -= 1
        if any(v < 0 for v in residual.values()):
            raise RuntimeError("M1102 sampled rack exceeds public unseen counts")
        bag = []
        for token, count in sorted(residual.items()):
            bag.extend([Tile("?", True) if token == "?" else Tile(token.upper(), token.islower())] * count)
        rng.shuffle(bag)
        world_seed = world_seed_base + int(position["cluster_seed"]) * 100 + index
        for label, root in (("champion", baseline), ("model", candidate)):
            game = game_world(view, hidden_rack, bag, world_seed)
            game.apply(root)
            agents = [SearchAgent(seed=world_seed * 3 + seat, candidates=6, trials=4,
                                  rollout_depth=1, exact_endgame_tile_threshold=6)
                      for seat in (0, 1)]
            play_match(game, lambda seat, a=agents: a[seat], max_turns=300)
            if not game.over or game.end_reason == "turn_limit":
                raise RuntimeError(f"M1102 counterfactual rollout incomplete: {position['position_id']}:{index}")
            margin = int(game.scores[view.player] - game.scores[1 - view.player])
            results.append({"position_id": position["position_id"], "world_index": index,
                            "arm": label, "actor_margin": margin,
                            "wd_points": 1.0 if margin > 0 else 0.5 if margin == 0 else 0.0})
    return results


def cluster_interval(values: list[float], seed: int) -> list[float]:
    rng = random.Random(seed)
    estimates = []
    for _ in range(20_000):
        estimates.append(sum(rng.choice(values) for _ in values) / len(values))
    estimates.sort()
    return [estimates[int(.025 * len(estimates))], estimates[int(.975 * len(estimates))]]


def freeze_test() -> dict:
    if TEST_FREEZE.exists() or TEST_RESULT.exists() or CF_PROGRESS.exists() or CF_SUMMARY.exists():
        raise FileExistsError("M1102 test phase already started")
    train_result = json.loads(TRAIN_RESULT.read_text(encoding="utf-8"))
    data = json.loads(DATA_FREEZE.read_text(encoding="utf-8"))
    frozen_sources = json.loads(FREEZE.read_text(encoding="utf-8"))
    if train_result.get("status") != "TRAINED_VALIDATION_ONLY":
        raise RuntimeError("M1102 training/validation-only model not complete")
    for rel, expected in data["files"].items():
        if sha(REPO / rel) != expected:
            raise RuntimeError(f"M1102 frozen train/validation input changed: {rel}")
    if sha(TEST_POSITIONS) != train_result.get("test_position_sha256", sha(TEST_POSITIONS)):
        # Position hash is also bound in DATA_FREEZE; this branch is compatibility-only.
        raise RuntimeError("M1102 counterfactual public views changed")
    test_freeze = {
        "experiment_id": "M1102", "status": "SEALED_TEST_AND_COUNTERFACTUALS_FROZEN",
        "source_freeze_sha256": sha(FREEZE), "training_data_freeze_sha256": sha(DATA_FREEZE),
        "training_result_sha256": sha(TRAIN_RESULT), "model_sha256": sha(MODEL_PATH),
        "linear_sha256": sha(LINEAR_PATH), "test_decision_log_sha256": sha(DECISIONS),
        "test_label_file_sha256": sha(TEST_LABELS),
        "counterfactual_positions_sha256": sha(TEST_POSITIONS),
        "training_rows": len(np.load(TRAIN, allow_pickle=False)["y"]),
        "validation_rows": len(np.load(VAL, allow_pickle=False)["y"]),
        "test_labels_parsed": False, "test_label_file_read_for_hash_only": True,
        "world_seed": WORLD_SEED,
    }
    TEST_FREEZE.write_text(json.dumps(test_freeze, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return test_freeze


def verify_test_freeze() -> dict:
    freeze = json.loads(TEST_FREEZE.read_text(encoding="utf-8"))
    checks = {
        MODEL_PATH: freeze["model_sha256"], LINEAR_PATH: freeze["linear_sha256"],
        DECISIONS: freeze["test_decision_log_sha256"], TEST_LABELS: freeze["test_label_file_sha256"],
        TEST_POSITIONS: freeze["counterfactual_positions_sha256"], TRAIN_RESULT: freeze["training_result_sha256"],
    }
    for path, expected in checks.items():
        if sha(path) != expected:
            raise RuntimeError(f"M1102 sealed test input changed: {path.name}")
    return freeze


def ece(probabilities: np.ndarray, labels: np.ndarray) -> float:
    confidence = probabilities.max(axis=1)
    correct = (probabilities.argmax(axis=1) == labels).astype(float)
    total = 0.0
    for lower in np.linspace(0, .9, 10):
        mask = (confidence >= lower) & (confidence < lower + .1)
        if mask.any():
            total += mask.mean() * abs(float(confidence[mask].mean()) - float(correct[mask].mean()))
    return total


def calibration(decisions_path: Path, labels_path: Path, split: str, lexicon,
                 bootstrap_seed: int) -> dict:
    labels = {row["game_id"]: row for row in
              map(json.loads, labels_path.read_text(encoding="utf-8").splitlines())}
    rows = []
    for line in decisions_path.read_text(encoding="utf-8").splitlines():
        event = json.loads(line)
        if split != "holdout" and event.get("split") != split:
            continue
        label = labels[event["game_id"]]
        spread = int(label["spread_by_actor"][int(event["actor"])])
        view = deserialize_view(event["public_view"], lexicon)
        from scrabble_engine.macondo_move import parse_macondo_play_line
        move = parse_macondo_play_line(view.board, event["action"], lexicon)
        rows.append((row_feature(view, move, lexicon, int(event["turn_index"])),
                     0 if spread > 0 else 1 if spread == 0 else 2, spread,
                     event["game_id"], int(event["cluster_seed"])))
    if not rows:
        raise RuntimeError("M1102 sealed test set has no rows")
    data = {"x": np.stack([r[0] for r in rows]), "y": np.asarray([r[1] for r in rows]),
            "spread": np.asarray([r[2] for r in rows], dtype=np.float64),
            "game_id": np.asarray([r[3] for r in rows]), "cluster": np.asarray([r[4] for r in rows])}
    m = torch.load(MODEL_PATH, map_location="cpu", weights_only=False)
    linear = torch.load(LINEAR_PATH, map_location="cpu", weights_only=False)
    model = MultiTaskValue()
    model.load_state_dict(m["state_dict"])
    model.eval()
    lin = torch.nn.Linear(139, 3)
    lin.load_state_dict(linear["state_dict"])
    lin.eval()
    x = torch.tensor((data["x"] - m["mean"]) / m["std"], dtype=torch.float32)
    with torch.inference_mode():
        logits, spread_pred = model(x)
        linear_logits = lin(x)
    probabilities = torch.softmax(logits / float(m["temperature"]), dim=-1).numpy()
    linear_prob = torch.softmax(linear_logits / float(linear["temperature"]), dim=-1).numpy()
    spread_pred = spread_pred.numpy() * 150.0
    affine = np.asarray(m["spread_affine"], dtype=float)
    spread_pred = affine[0] * spread_pred + affine[1]
    outcomes = data["y"].astype(int)
    baseline_columns = np.asarray(m["spread_baseline_columns"], dtype=int)
    baseline_design = np.column_stack((data["x"][:, baseline_columns], np.ones(len(outcomes))))
    baseline_spread = baseline_design @ np.asarray(m["spread_baseline_coef"])
    baseline_affine = np.asarray(m["spread_baseline_affine"], dtype=float)
    baseline_spread = baseline_affine[0] * baseline_spread + baseline_affine[1]
    weights = np.asarray([1.0 / np.sum(data["game_id"] == game) for game in data["game_id"]])
    weights = weights / weights.sum()
    nll = -np.log(np.clip(probabilities[np.arange(len(outcomes)), outcomes], 1e-8, 1)).dot(weights)
    linear_nll = -np.log(np.clip(linear_prob[np.arange(len(outcomes)), outcomes], 1e-8, 1)).dot(weights)
    onehot = np.eye(3)[outcomes]
    brier = np.square(probabilities - onehot).sum(1).dot(weights)
    linear_brier = np.square(linear_prob - onehot).sum(1).dot(weights)
    spread_mae = np.abs(spread_pred - data["spread"]).dot(weights)
    # Bootstrap paired NLL by full seed cluster.
    groups = np.unique(data["cluster"])
    game_nll = {}
    game_lin_nll = {}
    for game in np.unique(data["game_id"]):
        mask = data["game_id"] == game
        game_nll[game] = float(-np.log(np.clip(probabilities[mask][np.arange(mask.sum()), outcomes[mask]], 1e-8, 1)).mean())
        game_lin_nll[game] = float(-np.log(np.clip(linear_prob[mask][np.arange(mask.sum()), outcomes[mask]], 1e-8, 1)).mean())
    per_cluster = []
    for cluster in groups:
        games = [g for g in game_nll if int(str(g).split(":")[0]) == int(cluster)]
        per_cluster.append(float(np.mean([game_lin_nll[g] - game_nll[g] for g in games])))
    rng = random.Random(bootstrap_seed)
    boot = sorted(sum(rng.choice(per_cluster) for _ in per_cluster) / len(per_cluster) for _ in range(20_000))
    return {
        "games": len(np.unique(data["game_id"])), "clusters": len(groups),
        "decisions": len(outcomes), "wdl_class_prevalence": np.bincount(outcomes, minlength=3).tolist(),
        "mlp_game_weighted_nll": float(nll), "linear_game_weighted_nll": float(linear_nll),
        "linear_minus_mlp_nll": float(linear_nll - nll),
        "nll_delta_cluster_bootstrap_ci95": [boot[int(.025 * len(boot))],
                                               boot[min(len(boot)-1, int(.975 * len(boot))) ]],
        "mlp_brier": float(brier), "linear_brier": float(linear_brier),
        "mlp_ece_10bin": ece(probabilities, outcomes),
        "calibrated_spread_mae": float(spread_mae),
        "linear_spread_baseline_mae": float(np.abs(baseline_spread - data["spread"]).dot(weights)),
        "mean_spread_prediction": float(spread_pred.dot(weights)),
        "mean_observed_spread": float(data["spread"].dot(weights)),
        "predicted_spread_slope": float(np.polyfit(spread_pred, data["spread"], 1)[0]),
        "labels_split": split,
    }


def score_position(position: dict, model, lexicon) -> tuple[object, object, float, list[float]]:
    from scrabble_engine.moves import generate_exchanges
    from scrabble_engine.native_bridge import _ensure_trie
    from scrabble_engine.search_sampling import sample_opponent_rack
    from scripts.m1102_local_outcome_train import row_feature

    view = deserialize_view(position["public_view"], lexicon)
    started = time.perf_counter()
    actions = action_list(view)
    x = np.stack([row_feature(view, action, lexicon, int(position["turn_index"])) for action in actions])
    norm = (x - model["mean"]) / model["std"]
    net = MultiTaskValue()
    net.load_state_dict(model["state_dict"])
    net.eval()
    with torch.inference_mode():
        logits, spread = net(torch.tensor(norm, dtype=torch.float32))
    probs = torch.softmax(logits / float(model["temperature"]), dim=-1).numpy()
    spread = spread.numpy() * 150
    affine = np.asarray(model["spread_affine"])
    spread = affine[0] * spread + affine[1]
    scores = probs[:, 0] + .5 * probs[:, 1] + .05 * np.clip(spread / 100.0, -1, 1)
    selected_index = int(np.argmax(scores))
    selected = actions[selected_index]
    champion_agent = SearchAgent(seed=110210009, candidates=6, trials=4, rollout_depth=1,
                                 exact_endgame_tile_threshold=6)
    champion = champion_agent.choose(view)
    latency = (time.perf_counter() - started) * 1000.0
    legal = {signature(a) for a in actions}
    if signature(selected) not in legal or signature(champion) not in legal:
        raise RuntimeError("M1102 model/champion selected an illegal root action")
    return champion, selected, latency, scores.tolist()


def counterfactual(positions: list[dict], model, lexicon, worlds: int = 64,
                   progress_path: Path | None = None,
                   world_seed_base: int = WORLD_SEED) -> dict:
    if not positions:
        raise RuntimeError("counterfactual evaluation requires frozen public positions")
    all_rows, timings = [], []
    for pi, position in enumerate(positions, 1):
        view = deserialize_view(position["public_view"], lexicon)
        baseline, candidate, latency, _ = score_position(position, model, lexicon)
        timings.append(latency)
        if signature(candidate) != signature(baseline):
            rows = outcomes_for_view(position, baseline, candidate, lexicon, worlds, world_seed_base)
            for i in range(worlds):
                b = rows[2 * i]
                c = rows[2 * i + 1]
                delta = c["wd_points"] - b["wd_points"]
                all_rows.append({"position_id": position["position_id"], "cluster_seed": position["cluster_seed"],
                                 "champion_action": notation(view.board, baseline),
                                 "model_action": notation(view.board, candidate),
                                 "phase": position["phase"], "world_index": i,
                                 "baseline_margin": b["actor_margin"], "candidate_margin": c["actor_margin"],
                                 "wd_delta": delta, "spread_delta": c["actor_margin"] - b["actor_margin"]})
                if progress_path is not None:
                    append_sync(progress_path, all_rows[-1])
        else:
            for i in range(worlds):
                row = {"position_id": position["position_id"], "cluster_seed": position["cluster_seed"],
                       "champion_action": notation(view.board, baseline),
                       "model_action": notation(view.board, candidate),
                       "phase": position["phase"], "world_index": i, "baseline_margin": None,
                       "candidate_margin": None, "wd_delta": 0.0, "spread_delta": 0.0,
                       "same_action": True}
                all_rows.append(row)
                if progress_path is not None:
                    append_sync(progress_path, row)
        print(json.dumps({"completed_positions": pi, "position_id": position["position_id"],
                          "phase": position["phase"], "champion": notation(view.board, baseline),
                          "model": notation(view.board, candidate),
                          "feature_score_ms": latency}, sort_keys=True), flush=True)
    if len(all_rows) != len(positions) * worlds:
        raise RuntimeError("M1102 counterfactual world coverage mismatch")
    position_means = []
    for p in positions:
        items = [r for r in all_rows if r["position_id"] == p["position_id"]]
        position_means.append({"position_id": p["position_id"], "cluster_seed": p["cluster_seed"],
                               "phase": p["phase"],
                               "champion_action": items[0]["champion_action"],
                               "model_action": items[0]["model_action"],
                               "mean_wd_delta": float(np.mean([r["wd_delta"] for r in items])),
                               "mean_spread_delta": float(np.mean([r["spread_delta"] for r in items]))})
    return {"positions": position_means,
            "mean_wd_delta": float(np.mean([r["mean_wd_delta"] for r in position_means])),
            "mean_spread_delta": float(np.mean([r["mean_spread_delta"] for r in position_means])),
            "position_cluster_bootstrap_ci95": cluster_interval([r["mean_wd_delta"] for r in position_means], 110212001),
            "phase_mean_wd_delta": {phase: float(np.mean([r["mean_wd_delta"] for r in position_means if r["phase"] == phase]))
                                    for phase in sorted({r["phase"] for r in position_means})},
            "action_change_positions": sum(r["champion_action"] != r["model_action"]
                                            for r in position_means),
            "feature_score_latency_ms": {"median": float(np.median(timings)),
                                          "p95": float(np.percentile(timings, 95)),
                                          "max": float(max(timings))},
            "paired_rollout_worlds_per_position": worlds,
            "total_paired_worlds": len(positions) * worlds,
            "continuation": "current champion SearchAgent from the compared root action to terminal"}


def dev_smoke() -> dict:
    from scrabble_engine.moves import notation as _notation
    _ = _notation
    from scripts.m1102_local_outcome_train import MultiTaskValue
    lexicon = get_cached_lexicon(default_lexicon_path())
    _ensure_trie(lexicon)
    validation = calibration(DECISIONS, EXP / "M1102_labels_validation.jsonl",
                             "validation", lexicon, 110202099)
    model = torch.load(MODEL_PATH, map_location="cpu", weights_only=False)
    dev_positions = json.loads((EXP / "M1101_positions_frozen.json").read_text(encoding="utf-8"))["positions"]
    selected = []
    for p in (dev_positions[0], dev_positions[6]):
        selected.append({"position_id": f"DEV-{p['position_id']}", "cluster_seed": int(p["cluster_seed"]),
                         "phase": "early", "turn_index": 0, "public_view": p["public_view"]})
    smoke_path = EXP / "M1102_dev_smoke_v2_counterfactual.jsonl"
    if smoke_path.exists():
        raise FileExistsError("M1102 development smoke already exists")
    cf = counterfactual(selected, model, lexicon, worlds=1, progress_path=smoke_path)
    result = {"experiment_id": "M1102", "status": "NON_TEST_PIPELINE_SMOKE_PASS",
              "validation_calibration_pipeline": validation,
              "counterfactual_pipeline": cf,
              "counterfactual_actions_legal": True,
              "counterfactual_positions_source": "archived M1101 development views, not M1102 test",
              "independent_worlds_per_position": 1,
              "worlds_are_smoke_only": True}
    out = EXP / "M1102_dev_evaluator_smoke_v2.json"
    if out.exists():
        raise FileExistsError("M1102 dev evaluator smoke already exists")
    out.write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    return result


def freeze_holdout_analysis() -> dict:
    from scripts.m1102_fresh_holdout import EXP as HOLDOUT_EXP
    paths = {
        "preregistration": HOLDOUT_EXP / "M1102_fresh_holdout_preregistration.md",
        "source_freeze": HOLDOUT_EXP / "M1102_holdout_source_freeze.json",
        "generation": HOLDOUT_EXP / "M1102_holdout_generation_complete.json",
        "decisions": HOLDOUT_EXP / "M1102_holdout_decisions.jsonl",
        "labels": HOLDOUT_EXP / "M1102_holdout_labels_sealed.jsonl",
        "positions": HOLDOUT_EXP / "M1102_holdout_positions_frozen.json",
        "evaluation_freeze": HOLDOUT_EXP / "M1102_holdout_evaluation_freeze.json",
        "integrity_audit": HOLDOUT_EXP / "M1102_holdout_integrity_audit.json",
        "model": MODEL_PATH, "linear": LINEAR_PATH,
        "training_result": TRAIN_RESULT, "data_freeze": DATA_FREEZE,
    }
    out = HOLDOUT_EXP / "M1102_holdout_analysis_freeze.json"
    result_path = HOLDOUT_EXP / "M1102_holdout_analysis_result.json"
    progress_path = HOLDOUT_EXP / "M1102_holdout_counterfactual_progress.jsonl"
    stop_path = HOLDOUT_EXP / "M1102_holdout_analysis_stop.json"
    if out.exists() or result_path.exists() or progress_path.exists() or stop_path.exists():
        raise FileExistsError("holdout analysis already started; no retry")
    audit = json.loads(paths["integrity_audit"].read_text(encoding="utf-8"))
    if audit.get("status") != "HOLDOUT_INTEGRITY_PASS":
        raise RuntimeError("fresh holdout integrity audit did not pass")
    freeze = {"experiment_id": "M1102-HO1", "status": "ANALYSIS_FROZEN_BEFORE_LABEL_READ",
              "inputs": {name: sha(path) for name, path in paths.items()},
              "analysis_script_sha256": sha(Path(__file__),),
              "holdout_labels_read": False, "counterfactual_world_seed": 110310001,
              "counterfactual_worlds_per_position": 16,
              "bootstrap_seed": 110302001}
    out.write_text(json.dumps(freeze, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return freeze


def evaluate_fresh_holdout() -> dict:
    from scripts.m1102_fresh_holdout import EXP as HOLDOUT_EXP
    freeze_path = HOLDOUT_EXP / "M1102_holdout_analysis_freeze.json"
    result_path = HOLDOUT_EXP / "M1102_holdout_analysis_result.json"
    progress_path = HOLDOUT_EXP / "M1102_holdout_counterfactual_progress.jsonl"
    stop_path = HOLDOUT_EXP / "M1102_holdout_analysis_stop.json"
    if result_path.exists() or progress_path.exists() or stop_path.exists():
        raise FileExistsError("fresh holdout analysis already attempted")
    freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    paths = {
        "preregistration": HOLDOUT_EXP / "M1102_fresh_holdout_preregistration.md",
        "source_freeze": HOLDOUT_EXP / "M1102_holdout_source_freeze.json",
        "generation": HOLDOUT_EXP / "M1102_holdout_generation_complete.json",
        "decisions": HOLDOUT_EXP / "M1102_holdout_decisions.jsonl",
        "labels": HOLDOUT_EXP / "M1102_holdout_labels_sealed.jsonl",
        "positions": HOLDOUT_EXP / "M1102_holdout_positions_frozen.json",
        "evaluation_freeze": HOLDOUT_EXP / "M1102_holdout_evaluation_freeze.json",
        "integrity_audit": HOLDOUT_EXP / "M1102_holdout_integrity_audit.json",
        "model": MODEL_PATH, "linear": LINEAR_PATH,
        "training_result": TRAIN_RESULT, "data_freeze": DATA_FREEZE,
    }
    for name, path in paths.items():
        if sha(path) != freeze["inputs"][name]:
            raise RuntimeError(f"fresh holdout frozen input changed: {name}")
    if sha(Path(__file__)) != freeze["analysis_script_sha256"]:
        raise RuntimeError("frozen evaluator source changed")
    try:
        lexicon = get_cached_lexicon(default_lexicon_path())
        _ensure_trie(lexicon)
        calibration_result = calibration(paths["decisions"], paths["labels"], "holdout", lexicon, 110302001)
        model = torch.load(MODEL_PATH, map_location="cpu", weights_only=False)
        positions = json.loads(paths["positions"].read_text(encoding="utf-8"))["positions"]
        cf = counterfactual(positions, model, lexicon, worlds=16,
                            progress_path=progress_path, world_seed_base=110310001)
        ci = calibration_result["nll_delta_cluster_bootstrap_ci95"]
        gates = {
            "mlp_nll_improves_cluster_ci_lower_positive": calibration_result["linear_minus_mlp_nll"] > 0 and ci[0] > 0,
            "mlp_ece_at_most_0_10": calibration_result["mlp_ece_10bin"] <= .10,
            "spread_mae_beats_frozen_linear_baseline": calibration_result["calibrated_spread_mae"] < calibration_result["linear_spread_baseline_mae"],
            "counterfactual_wd_mean_positive": cf["mean_wd_delta"] > 0,
            "no_negative_phase_mean": all(value >= 0 for value in cf["phase_mean_wd_delta"].values()),
        }
        result = {"experiment_id": "M1102-HO1",
                  "status": "OUTCOME_SCREEN_PASS" if all(gates.values()) else "OUTCOME_SCREEN_FAILED",
                  "analysis_freeze_sha256": sha(freeze_path), "calibration": calibration_result,
                  "counterfactual": cf, "gates": gates,
                  "interpretation_limit": "Fresh development holdout only; not competitive strength or promotion evidence."}
        result_path.write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
        (HOLDOUT_EXP / "M1102_holdout_counterfactual_summary.json").write_text(
            json.dumps(cf, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
        return result
    except Exception as exc:
        stop_path.write_text(json.dumps({"experiment_id": "M1102-HO1", "status": "ANALYSIS_INTEGRITY_STOP",
                                         "error_type": type(exc).__name__, "error": str(exc),
                                         "analysis_freeze_sha256": sha(freeze_path)},
                                        indent=2, sort_keys=True) + "\n", encoding="utf-8")
        raise


def main() -> None:
    if "--freeze-holdout-analysis" in sys.argv:
        print(json.dumps(freeze_holdout_analysis(), sort_keys=True))
        return
    if "--evaluate-fresh-holdout" in sys.argv:
        result = evaluate_fresh_holdout()
        print(json.dumps({"status": result["status"], "gates": result["gates"],
                          "wd_delta": result["counterfactual"]["mean_wd_delta"],
                          "nll_delta": result["calibration"]["linear_minus_mlp_nll"]}, sort_keys=True))
        return
    if "--dev-smoke" in sys.argv:
        result = dev_smoke()
        print(json.dumps({"status": result["status"],
                          "validation_decisions": result["validation_calibration_pipeline"]["decisions"],
                          "counterfactual_worlds": result["counterfactual_pipeline"]["total_paired_worlds"]}, sort_keys=True))
        return
    if RECOVERY and not (EXP / "M1102_test_integrity_stop.json").exists():
        raise RuntimeError("recovery is permitted only after the preserved integrity stop")
    if "--freeze-test" in sys.argv:
        print(json.dumps(freeze_test(), sort_keys=True))
        return
    if TEST_RESULT.exists() or CF_PROGRESS.exists() or CF_SUMMARY.exists() or TEST_STOP.exists():
        raise FileExistsError("M1102 sealed test outputs already exist; refusing retry")
    freeze = verify_test_freeze()
    try:
        from scripts.m1102_local_outcome_train import load_npz
        lexicon = get_cached_lexicon(default_lexicon_path())
        _ensure_trie(lexicon)
        calibration_result = calibration(DECISIONS, TEST_LABELS, "test", lexicon, 110202001)
        model = torch.load(MODEL_PATH, map_location="cpu", weights_only=False)
        cf = counterfactual(json.loads(TEST_POSITIONS.read_text(encoding="utf-8"))["positions"],
                            model, lexicon, progress_path=CF_PROGRESS)
        nll_ci = calibration_result["nll_delta_cluster_bootstrap_ci95"]
        gates = {
            "test_nll_improves_with_ci_lower_positive": calibration_result["linear_minus_mlp_nll"] > 0 and nll_ci[0] > 0,
            "test_ece_at_most_0_10": calibration_result["mlp_ece_10bin"] <= .10,
            "calibrated_spread_mae_improves": calibration_result["calibrated_spread_mae"] < calibration_result["linear_spread_baseline_mae"],
            "counterfactual_wd_mean_positive": cf["mean_wd_delta"] > 0,
            "no_negative_counterfactual_phase_mean": all(x >= 0 for x in cf["phase_mean_wd_delta"].values()),
        }
        result = {"experiment_id": "M1102", "status": "OUTCOME_LEARNING_SCREEN_PASS" if all(gates.values()) else "OUTCOME_LEARNING_SCREEN_FAILED",
                  "test_freeze_sha256": sha(TEST_FREEZE), "calibration": calibration_result,
                  "counterfactual": cf, "gates": gates,
                  "interpretation_limit": "Generated local self-play distribution only; not competitive strength or promotion evidence."}
        TEST_RESULT.write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
        CF_SUMMARY.write_text(json.dumps(cf, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
        print(json.dumps({"status": result["status"], "gates": gates,
                          "cf_wd_delta": cf["mean_wd_delta"], "test_nll_delta": calibration_result["linear_minus_mlp_nll"]}, sort_keys=True))
    except Exception as exc:
        TEST_STOP.write_text(json.dumps({"experiment_id": "M1102", "status": "SEALED_TEST_INTEGRITY_STOP",
                                         "error_type": type(exc).__name__, "error": str(exc),
                                         "test_freeze_sha256": sha(TEST_FREEZE)},
                                        indent=2, sort_keys=True) + "\n", encoding="utf-8")
        raise


if __name__ == "__main__":
    main()
