from __future__ import annotations

import time

import numpy as np
import torch

from scripts import m664_train_outcome_model
from scripts.m664_train_outcome_model import score_observed_actions
from scrabble_engine.factorized_value import FactorizedValueModel


def test_batched_observed_action_score_matches_factorized_complete_action_path():
    torch.manual_seed(6649001)
    model = FactorizedValueModel().eval()
    board = torch.zeros((1, 225, 85), dtype=torch.float32)
    board[:, 112, 29] = 1.0
    tiles = torch.zeros((1, 27, 2), dtype=torch.float32)
    scalars = torch.zeros((1, 72), dtype=torch.float32)
    squares = torch.tensor([[112, 113, -1, -1, -1, -1, -1]], dtype=torch.long)
    letters = torch.tensor([[0, 4, 0, 0, 0, 0, 0]], dtype=torch.long)
    blanks = torch.zeros((1, 7), dtype=torch.long)
    features = torch.zeros((1, 32), dtype=torch.float32)
    features[:, 3] = 0.34
    batch = (board, tiles, scalars, squares, letters, blanks, features, torch.tensor([0]))

    with torch.inference_mode():
        observed = score_observed_actions(model, batch)
        root, board_context = model.encode_root(board, tiles, scalars)
        reference = model.score_actions(
            root, board_context, squares.unsqueeze(1), letters.unsqueeze(1),
            blanks.unsqueeze(1), features.unsqueeze(1),
        )
    torch.testing.assert_close(observed, reference, rtol=0, atol=0)


def test_training_examples_use_one_logged_action_and_three_outcome_classes():
    # Class mapping remains actor-relative; no labels are synthesized for other actions.
    from scripts.m664_outcome_data import outcome_class

    assert [outcome_class(0, (21, 20)), outcome_class(1, (21, 20)), outcome_class(0, (20, 21))] == [0, 1, 1]


def test_ten_epoch_synthetic_training_path_saves_selected_checkpoint(tmp_path, monkeypatch):
    torch.set_num_threads(1)
    monkeypatch.setattr(m664_train_outcome_model, "CHECKPOINT_DIR", tmp_path)
    n = 3
    data = {
        "board_planes": np.zeros((n, 225, 85), dtype=np.uint8),
        "tile_tokens": np.zeros((n, 27, 2), dtype=np.uint8),
        "scalars": np.zeros((n, 72), dtype=np.float32),
        "square_indices": np.full((n, 7), -1, dtype=np.int64),
        "letter_ids": np.zeros((n, 7), dtype=np.int64),
        "blank_flags": np.zeros((n, 7), dtype=np.int64),
        "action_features": np.zeros((n, 32), dtype=np.float32),
        "baseline": np.zeros((n, 4), dtype=np.float32),
        "outcome": np.array([0, 1, 2], dtype=np.uint8),
        "game_id": np.array([b"g1", b"g2", b"g3"], dtype="S2"),
        "seed_id": np.array([1, 2, 3], dtype=np.int64),
    }
    result = m664_train_outcome_model._train_one(
        66401, data, data, torch.device("cpu"), time.monotonic() + 120,
    )
    assert result["status"] == "COMPLETE"
    assert result["best_epoch"] in range(1, 11)
    assert (tmp_path / "M664_init66401_best.pt").is_file()
