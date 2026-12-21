"""M1102 split-safe small multi-task terminal-outcome model."""
from __future__ import annotations

import hashlib
import json
import math
import random
import sys
import time
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
DECISIONS = EXP / "M1102_selfplay_decisions.jsonl"
LABELS = {"training": EXP / "M1102_labels_train.jsonl",
          "validation": EXP / "M1102_labels_validation.jsonl",
          "test": EXP / "M1102_labels_test_sealed.jsonl"}
FREEZE = EXP / "M1102_source_freeze.json"
GENERATION = EXP / "M1102_generation_complete.json"
DATA_FREEZE = EXP / "M1102_training_data_freeze.json"
TEST_POSITIONS = EXP / "M1102_counterfactual_positions.json"
AUDIT = EXP / "M1102_training_data_audit.json"
TRAIN_NPZ = EXP / "M1102_training.npz"
VAL_NPZ = EXP / "M1102_validation.npz"
MODEL_PATH = EXP / "M1102_outcome_model.pt"
LINEAR_PATH = EXP / "M1102_linear_baseline.pt"
TRAIN_RESULT = EXP / "M1102_training_result.json"
TEST_FREEZE = EXP / "M1102_test_freeze.json"
TEST_RESULT = EXP / "M1102_test_result.json"
CF_PROGRESS = EXP / "M1102_counterfactual_progress.jsonl"
CF_SUMMARY = EXP / "M1102_counterfactual_summary.json"
TEST_STOP = EXP / "M1102_test_integrity_stop.json"
SEED_START = 110200001
INPUT_SIZE = 139

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.board import PREMIUMS
from scrabble_engine.game import Game, play_match
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.moves import generate_exchanges, generate_plays, notation, pass_move
from scrabble_engine.native_bridge import _ensure_trie
from scrabble_engine.tiles import Tile
from scripts.m657_dataset import _features
from scripts.m659_cpu_feasibility import action_tensors


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def append_sync(path: Path, row: dict) -> None:
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n")
        stream.flush()
        import os
        os.fsync(stream.fileno())


def game_weighted_weights(game_ids: np.ndarray) -> np.ndarray:
    _, inverse, counts = np.unique(game_ids, return_inverse=True, return_counts=True)
    return (1.0 / counts[inverse]).astype(np.float32)


def geometry(move) -> np.ndarray:
    placements = list(move.placements) if move.kind == "play" else []
    values = np.zeros(8, dtype=np.float32)
    if not placements:
        return values
    rows = [p.row for p in placements]
    cols = [p.col for p in placements]
    values[:4] = [np.mean(rows) / 14.0, np.mean(cols) / 14.0,
                  (max(rows) - min(rows) + 1) / 15.0,
                  (max(cols) - min(cols) + 1) / 15.0]
    premium_index = {"DL": 4, "TL": 5, "DW": 6, "TW": 7}
    for p in placements:
        premium = PREMIUMS[p.row][p.col]
        if premium:
            values[premium_index[premium]] += 1.0 / 7.0
    return values


def row_feature(view, move, lexicon, ply: int) -> np.ndarray:
    _, _, scalars = _features(view.board, list(view.rack), view.unseen, list(view.scores),
                              view.player, view.bag_count, ply,
                              view.consecutive_zeros, lexicon)
    square_tensor, letter_tensor, blank_tensor, action_features = action_tensors(view, [move])
    square_ids = square_tensor.numpy()[0, 0]
    letter_ids = letter_tensor.numpy()[0, 0]
    blank_ids = blank_tensor.numpy()[0, 0]
    tile_hist = np.zeros(27, dtype=np.float32)
    for idx, square in enumerate(square_ids):
        if square != -1:
            tile_hist[26 if blank_ids[idx] else int(letter_ids[idx])] += 1.0 / 7.0
    return np.concatenate((scalars.astype(np.float32), action_features.numpy()[0, 0],
                           tile_hist, geometry(move))).astype(np.float32)


def outcome_class(actor_spread: int) -> int:
    return 0 if actor_spread > 0 else 1 if actor_spread == 0 else 2


def legal_actions(view):
    return generate_plays(view.board, view.rack, view.lexicon) + generate_exchanges(
        view.rack, view.bag_count
    ) + [pass_move()]


def move_signature(move) -> tuple:
    return move.kind, move.placement_key(), tuple(getattr(move, "exchange", ()))


def prepare() -> dict:
    if any(p.exists() for p in (TRAIN_NPZ, VAL_NPZ, TEST_POSITIONS, AUDIT, DATA_FREEZE)):
        raise FileExistsError("M1102 prepared data already exists")
    generation = json.loads(GENERATION.read_text(encoding="utf-8"))
    if generation.get("status") != "COMPLETE" or generation.get("complete_games") != 120:
        raise RuntimeError("M1102 self-play generation is incomplete")
    if sha(FREEZE) != generation.get("source_freeze_sha256"):
        raise RuntimeError("M1102 source freeze does not match generation")
    if sha(DECISIONS) != generation["decision_log_sha256"]:
        raise RuntimeError("M1102 decision log changed")
    for split in ("training", "validation"):
        if sha(LABELS[split]) != generation["label_log_sha256"][split]:
            raise RuntimeError(f"M1102 {split} labels changed")
    labels = {}
    for split in ("training", "validation"):
        for line in LABELS[split].read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            labels[row["game_id"]] = row
    lexicon = get_cached_lexicon(default_lexicon_path())
    _ensure_trie(lexicon)
    rows_by_split = {"training": [], "validation": []}
    group_counts = {"training": {}, "validation": {}}
    positions_by_seed = {}
    test_seed_phases = {
        110200016: "early", 110200056: "early",
        110200017: "mid", 110200036: "mid",
        110200037: "late", 110200057: "late",
    }
    for line in DECISIONS.read_text(encoding="utf-8").splitlines():
        event = json.loads(line)
        if event["split"] == "test":
            phase = test_seed_phases.get(event["cluster_seed"])
            if phase and event["game_index"] == 0 and event["cluster_seed"] not in positions_by_seed:
                bag = int(event["public_view"]["bag_count"])
                eligible = bag > 45 if phase == "early" else 20 <= bag <= 45 if phase == "mid" else bag <= 20
                if eligible:
                    positions_by_seed[event["cluster_seed"]] = {
                        "position_id": f"M1102-CF-{event['cluster_seed']}",
                        "phase": phase, "cluster_seed": event["cluster_seed"],
                        "game_id": event["game_id"], "turn_index": event["turn_index"],
                        "actor": event["actor"], "public_view": event["public_view"],
                        "source_action": event["action"],
                    }
            continue
        view = deserialize_view(event["public_view"], lexicon)
        move = parse_macondo_play_line(view.board, event["action"], lexicon)
        if move_signature(move) not in {move_signature(m) for m in legal_actions(view)}:
            raise RuntimeError(f"M1102 logged action is illegal: {event['game_id']}:{event['turn_index']}")
        label = labels.get(event["game_id"])
        if label is None:
            raise RuntimeError(f"M1102 missing terminal label for {event['game_id']}")
        actor_spread = int(label["spread_by_actor"][int(event["actor"])])
        x = row_feature(view, move, lexicon, int(event["turn_index"]))
        if x.shape != (INPUT_SIZE,) or not np.isfinite(x).all():
            raise RuntimeError("M1102 feature vector schema/nonfinite failure")
        split = event["split"]
        rows_by_split[split].append((x, outcome_class(actor_spread), actor_spread,
                                     event["game_id"], int(event["cluster_seed"])))
        group_counts[split][event["game_id"]] = group_counts[split].get(event["game_id"], 0) + 1
    if set(positions_by_seed) != set(test_seed_phases):
        raise RuntimeError(f"M1102 counterfactual phase coverage missing: {sorted(set(test_seed_phases)-set(positions_by_seed))}")
    if len({p["cluster_seed"] for p in positions_by_seed.values()}) != 6:
        raise RuntimeError("M1102 counterfactual clusters are not distinct")
    manifest = {"experiment_id": "M1102", "status": "PUBLIC_TEST_POSITIONS_FROZEN_LABELS_UNOPENED",
                "source_decision_log_sha256": sha(DECISIONS),
                "positions": list(positions_by_seed.values()),
                "checks": {"test_labels_not_read": True, "six_fixed_test_clusters": True,
                           "phase_coverage": True}}
    TEST_POSITIONS.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    for split, path in (("training", TRAIN_NPZ), ("validation", VAL_NPZ)):
        data = rows_by_split[split]
        np.savez_compressed(path,
                            x=np.stack([r[0] for r in data]),
                            y=np.asarray([r[1] for r in data], dtype=np.int64),
                            spread=np.asarray([r[2] for r in data], dtype=np.float32),
                            game_id=np.asarray([r[3] for r in data], dtype="U32"),
                            cluster_seed=np.asarray([r[4] for r in data], dtype=np.int64))
    audit = {"experiment_id": "M1102", "status": "TRAIN_VALIDATION_DATA_PASS",
             "feature_size": INPUT_SIZE, "rows": {k: len(v) for k, v in rows_by_split.items()},
             "games": {k: len(group_counts[k]) for k in rows_by_split},
             "clusters": {k: len({r[4] for r in v}) for k, v in rows_by_split.items()},
             "all_actions_replayed_legal": True, "all_public_views_only": True,
             "test_labels_opened": False, "test_position_sha256": sha(TEST_POSITIONS)}
    AUDIT.write_text(json.dumps(audit, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    data_freeze = {"experiment_id": "M1102", "status": "TRAIN_VALIDATION_FROZEN",
                   "files": {str(p.relative_to(REPO)).replace("\\", "/"): sha(p)
                             for p in (TRAIN_NPZ, VAL_NPZ, TEST_POSITIONS, AUDIT,
                                       LABELS["training"], LABELS["validation"], DECISIONS)}}
    DATA_FREEZE.write_text(json.dumps(data_freeze, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return audit


class MultiTaskValue(nn.Module):
    def __init__(self):
        super().__init__()
        self.body = nn.Sequential(nn.Linear(INPUT_SIZE, 48), nn.Tanh())
        self.wdl = nn.Linear(48, 3)
        self.spread = nn.Linear(48, 1)

    def forward(self, x):
        z = self.body(x)
        return self.wdl(z), self.spread(z).squeeze(-1)


def load_npz(path: Path) -> dict:
    with np.load(path, allow_pickle=False) as archive:
        return {k: archive[k] for k in archive.files}


def weighted_mean(values: torch.Tensor, weights: torch.Tensor) -> torch.Tensor:
    return (values * weights).sum() / weights.sum().clamp_min(1e-8)


def fit_temperature(logits: np.ndarray, labels: np.ndarray, weights: np.ndarray) -> float:
    best = (math.inf, 1.0)
    for temp in np.linspace(0.5, 2.5, 201):
        row = F.cross_entropy(torch.tensor(logits / temp), torch.tensor(labels), reduction="none").numpy()
        loss = float(np.average(row, weights=weights))
        if loss < best[0]:
            best = (loss, float(temp))
    return best[1]


def train() -> dict:
    if any(p.exists() for p in (MODEL_PATH, LINEAR_PATH, TRAIN_RESULT, TEST_FREEZE)):
        raise FileExistsError("M1102 model artifacts already exist")
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    data_freeze = json.loads(DATA_FREEZE.read_text(encoding="utf-8"))
    if freeze.get("status") != "FROZEN_BEFORE_SELFPLAY" or data_freeze.get("status") != "TRAIN_VALIDATION_FROZEN":
        raise RuntimeError("M1102 source/data freeze missing")
    for rel, expected in data_freeze["files"].items():
        if sha(REPO / rel) != expected:
            raise RuntimeError(f"M1102 frozen training input changed: {rel}")
    train, val = load_npz(TRAIN_NPZ), load_npz(VAL_NPZ)
    mu, sd = train["x"].mean(0), train["x"].std(0)
    sd[sd < 1e-5] = 1.0
    x_train = (train["x"] - mu) / sd
    x_val = (val["x"] - mu) / sd
    w_train = game_weighted_weights(train["game_id"])
    w_val = game_weighted_weights(val["game_id"])
    torch.manual_seed(110201001)
    torch.set_num_threads(1)
    model = MultiTaskValue()
    optimizer = torch.optim.AdamW(model.parameters(), lr=2e-3, weight_decay=1e-3)
    best_loss, best_state, best_epoch, wait = math.inf, None, 0, 0
    xtr = torch.tensor(x_train, dtype=torch.float32)
    ytr = torch.tensor(train["y"], dtype=torch.long)
    str = torch.tensor(train["spread"] / 150.0, dtype=torch.float32)
    wtr = torch.tensor(w_train, dtype=torch.float32)
    xv = torch.tensor(x_val, dtype=torch.float32)
    yv = torch.tensor(val["y"], dtype=torch.long)
    sv = torch.tensor(val["spread"] / 150.0, dtype=torch.float32)
    wv = torch.tensor(w_val, dtype=torch.float32)
    history = []
    for epoch in range(60):
        model.train()
        order = np.random.default_rng(110201100 + epoch).permutation(len(xtr))
        for start in range(0, len(order), 128):
            idx = torch.as_tensor(order[start:start + 128], dtype=torch.long)
            logits, pred_spread = model(xtr[idx])
            ce = F.cross_entropy(logits, ytr[idx], reduction="none")
            huber = F.smooth_l1_loss(pred_spread, str[idx], reduction="none")
            loss = weighted_mean(ce + 0.20 * huber, wtr[idx])
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            optimizer.step()
        model.eval()
        with torch.inference_mode():
            val_logits, val_spread = model(xv)
            ce = F.cross_entropy(val_logits, yv, reduction="none")
            huber = F.smooth_l1_loss(val_spread, sv, reduction="none")
            val_loss = float(weighted_mean(ce + 0.20 * huber, wv))
        history.append({"epoch": epoch + 1, "validation_composite_loss": val_loss})
        if val_loss < best_loss - 1e-6:
            best_loss, best_epoch, wait = val_loss, epoch + 1, 0
            best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
        else:
            wait += 1
            if wait >= 8:
                break
    if best_state is None:
        raise RuntimeError("M1102 training did not produce a checkpoint")
    model.load_state_dict(best_state)
    model.eval()
    with torch.inference_mode():
        val_logits_t, val_spread_t = model(xv)
        val_logits = val_logits_t.numpy()
        val_pred_spread = val_spread_t.numpy() * 150.0
    temperature = fit_temperature(val_logits, val["y"], w_val)
    # Validation-only affine calibration for the spread auxiliary.
    spread_matrix = np.column_stack((val_pred_spread, np.ones(len(val_pred_spread))))
    spread_affine = np.linalg.lstsq(spread_matrix * np.sqrt(w_val[:, None]),
                                    val["spread"] * np.sqrt(w_val), rcond=None)[0]
    spread_baseline_columns = np.asarray([56, 58, 62, 63, 75], dtype=np.int64)
    baseline_design = np.column_stack((train["x"][:, spread_baseline_columns],
                                       np.ones(len(train["x"]))))
    spread_baseline_coef = np.linalg.lstsq(
        baseline_design * np.sqrt(w_train[:, None]), train["spread"] * np.sqrt(w_train), rcond=None
    )[0]
    val_baseline_design = np.column_stack((val["x"][:, spread_baseline_columns],
                                           np.ones(len(val["x"]))))
    val_baseline_pred = val_baseline_design @ spread_baseline_coef
    baseline_calibration = np.linalg.lstsq(
        np.column_stack((val_baseline_pred, np.ones(len(val_baseline_pred)))) * np.sqrt(w_val[:, None]),
        val["spread"] * np.sqrt(w_val), rcond=None,
    )[0]
    # Linear W/D/L baseline on the same frozen feature representation.
    torch.manual_seed(110201002)
    linear = nn.Linear(INPUT_SIZE, 3)
    lin_opt = torch.optim.AdamW(linear.parameters(), lr=2e-3, weight_decay=1e-3)
    for epoch in range(60):
        linear.train()
        order = np.random.default_rng(110201200 + epoch).permutation(len(xtr))
        for start in range(0, len(order), 128):
            idx = torch.as_tensor(order[start:start + 128], dtype=torch.long)
            loss = weighted_mean(F.cross_entropy(linear(xtr[idx]), ytr[idx], reduction="none"), wtr[idx])
            lin_opt.zero_grad(set_to_none=True)
            loss.backward()
            lin_opt.step()
    linear.eval()
    with torch.inference_mode():
        lin_val = linear(xv).numpy()
    linear_temp = fit_temperature(lin_val, val["y"], w_val)
    torch.save({"state_dict": model.state_dict(), "mean": mu, "std": sd,
                "temperature": temperature, "spread_affine": spread_affine,
                "spread_baseline_columns": spread_baseline_columns,
                "spread_baseline_coef": spread_baseline_coef,
                "spread_baseline_affine": baseline_calibration,
                "feature_size": INPUT_SIZE, "best_epoch": best_epoch}, MODEL_PATH)
    torch.save({"state_dict": linear.state_dict(), "mean": mu, "std": sd,
                "temperature": linear_temp, "feature_size": INPUT_SIZE}, LINEAR_PATH)
    result = {"experiment_id": "M1102", "status": "TRAINED_VALIDATION_ONLY",
              "train_rows": len(train["y"]), "train_games": int(len(np.unique(train["game_id"]))),
              "train_clusters": int(len(np.unique(train["cluster_seed"]))),
              "validation_rows": len(val["y"]), "validation_games": int(len(np.unique(val["game_id"]))),
              "validation_clusters": int(len(np.unique(val["cluster_seed"]))),
              "best_epoch": best_epoch, "best_validation_composite_loss": best_loss,
              "temperature": temperature, "linear_temperature": linear_temp,
              "spread_affine": spread_affine.tolist(), "history": history,
              "model_sha256": sha(MODEL_PATH), "linear_sha256": sha(LINEAR_PATH),
              "test_labels_opened": False, "training_data_freeze_sha256": sha(DATA_FREEZE),
              "test_position_sha256": sha(TEST_POSITIONS)}
    TRAIN_RESULT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result


def main() -> None:
    if "--prepare" in sys.argv:
        print(json.dumps(prepare(), sort_keys=True))
    elif "--train" in sys.argv:
        print(json.dumps(train(), sort_keys=True))
    else:
        raise SystemExit("use --prepare or --train")


if __name__ == "__main__":
    main()
