from __future__ import annotations

import numpy as np
import torch

from m1243_spatial_value import _stack
from m1373_spatial_outcome import OutcomeSpatialValueNet, _game_rows, fit_model


def _game() -> dict:
    boards = [list("." * 225) for _ in range(3)]
    boards[0][112] = "A"
    boards[1] = boards[0].copy(); boards[1][113] = "B"
    boards[2] = boards[1].copy(); boards[2][114] = "C"
    return {"seed": 1373, "rows": [
        {"actor": 0, "board": "".join(boards[0]), "rack": list("AEINRST"), "scores": [10, 0], "bag": 92, "ply": 0, "kind": "play", "wdl": 1},
        {"actor": 1, "board": "".join(boards[1]), "rack": list("BCDEFGH"), "scores": [10, 15], "bag": 91, "ply": 1, "kind": "play", "wdl": -1},
        {"actor": 0, "board": "".join(boards[2]), "rack": list("AEINRST"), "scores": [25, 15], "bag": 90, "ply": 2, "kind": "play", "wdl": 1},
    ]}


def test_outcome_conditioned_masks_only_select_correct_winner_rows() -> None:
    rows = _game_rows(_game())
    assert rows[0]["self_win_mask"] == 1
    assert rows[0]["opp_win_mask"] == 0
    assert rows[1]["opp_win_mask"] == 1
    assert rows[1]["self_win_mask"] == 0


def test_four_square_heads_are_finite_and_auxiliary_loss_updates_model() -> None:
    rows = _game_rows(_game())
    data = _stack(rows)
    batch = {key: torch.as_tensor(value) for key, value in data.items()}
    with torch.inference_mode():
        outputs = OutcomeSpatialValueNet().eval()(batch)
    assert len(outputs) == 5
    assert [tuple(output.shape) for output in outputs] == [(3, 3), (3, 225), (3, 225), (3, 225), (3, 225)]
    control = fit_model(rows, supervision="none", seed=137300001, epochs=1)
    unconditional = fit_model(rows, supervision="unconditional", seed=137300001, epochs=1)
    candidate = fit_model(rows, supervision="outcome", seed=137300001, epochs=1)
    for trained in (control, unconditional, candidate):
        assert all(np.isfinite(parameter.detach().numpy()).all() for parameter in trained.parameters())
    control_delta = sum((a - b).abs().sum().item()
                        for a, b in zip(control.parameters(), unconditional.parameters()))
    auxiliary_delta = sum((a - b).abs().sum().item()
                          for a, b in zip(unconditional.parameters(), candidate.parameters()))
    assert control_delta > 0
    assert auxiliary_delta > 0
