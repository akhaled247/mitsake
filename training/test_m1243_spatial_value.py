from __future__ import annotations

import numpy as np
import torch

from m1243_spatial_value import SpatialValueNet, _stack, examples_from_game, fit_model


def _game() -> dict:
    board0 = list("." * 225)
    board0[112] = "A"
    board1 = board0.copy()
    board1[113] = "B"
    board2 = board1.copy()
    board2[114] = "C"
    return {
        "seed": 77,
        "rows": [
            {"actor": 0, "board": "".join(board0), "rack": list("AEINRST"), "scores": [10, 0],
             "bag": 92, "ply": 0, "kind": "play", "wdl": 1},
            {"actor": 1, "board": "".join(board1), "rack": list("BCDEFGH"), "scores": [10, 15],
             "bag": 91, "ply": 1, "kind": "play", "wdl": -1},
            {"actor": 0, "board": "".join(board2), "rack": list("AEINRST"), "scores": [25, 15],
             "bag": 90, "ply": 2, "kind": "play", "wdl": 1},
        ],
    }


def test_reconstructs_relative_ownership_and_next_action_squares() -> None:
    rows = examples_from_game(_game())
    assert len(rows) == 3
    assert rows[0]["owner"][112] == 1
    assert rows[0]["owner"][113] == 0
    assert rows[0]["next_opp"][113] == 1
    assert rows[0]["next_self"][114] == 1
    assert rows[1]["owner"][112] == 2
    assert rows[1]["owner"][113] == 1
    assert rows[1]["next_opp"][114] == 1
    assert rows[2]["self_mask"] == 0


def test_small_transformer_outputs_wdl_and_two_square_heads() -> None:
    rows = examples_from_game(_game())
    data = _stack(rows)
    batch = {key: torch.as_tensor(value) for key, value in data.items()}
    model = SpatialValueNet().eval()
    with torch.inference_mode():
        wdl, opp, self_ = model(batch)
    assert tuple(wdl.shape) == (3, 3)
    assert tuple(opp.shape) == (3, 225)
    assert tuple(self_.shape) == (3, 225)
    assert np.isfinite(wdl.numpy()).all()


def test_auxiliary_targets_change_training_updates_without_nonfinite_values() -> None:
    rows = examples_from_game(_game())
    control = fit_model(rows, auxiliary=False, seed=124300001, epochs=1)
    candidate = fit_model(rows, auxiliary=True, seed=124300001, epochs=1)
    difference = sum((a - b).abs().sum().item()
                     for a, b in zip(control.parameters(), candidate.parameters()))
    assert difference > 0
    assert all(torch.isfinite(parameter).all() for parameter in candidate.parameters())

