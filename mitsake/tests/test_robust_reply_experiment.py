from __future__ import annotations

from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.robust_reply_experiment import run_parallel, run_serial


def _opening_task(position_id: str) -> dict:
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lexicon, seed=31)
    view = game.public_view()
    rows = [
        "".join("." if tile is None else tile.token() for tile in row)
        for row in view.board.grid
    ]
    return {
        "position_id": position_id,
        "source_game_id": position_id,
        "profile": "local_fixture",
        "split": "development",
        "state": {
            "board_rows": rows,
            "rack": [tile.token() for tile in view.rack],
            "unseen": dict(view.unseen),
            "opponent_rack_size": view.opponent_rack_size,
            "bag_count": view.bag_count,
            "scores": list(view.scores),
            "player": view.player,
            "consecutive_zeros": view.consecutive_zeros,
            "endgame_mode": view.endgame_mode,
        },
        "budget": {"baseline_worlds": 1, "treatment_worlds": 1, "reference_worlds": 1},
    }


def test_root_evaluator_is_identical_in_serial_and_four_process_modes() -> None:
    tasks = [_opening_task(f"local-{index}") for index in range(4)]
    serial = run_serial(tasks)
    parallel = run_parallel(tasks, workers=4)
    for serial_row, parallel_row in zip(serial, parallel, strict=True):
        for key in ("baseline_action", "treatment_action", "paired_loss_delta", "reference_means", "calls"):
            assert parallel_row[key] == serial_row[key]
            assert serial_row["calls"] == {"baseline": 12, "treatment": 36, "reference": 36}
