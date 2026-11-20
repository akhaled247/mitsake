from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import serialize_view
from scrabble_engine.native_bridge import (
    native_diagnostic_depth2_trial_value,
    native_diagnostic_depth2_trial_values,
)
from scripts.m735_discovery import prepare_root, sample_common_worlds


def synthetic_root():
    board = [["." for _ in range(15)] for _ in range(15)]
    board[7][7] = "A"
    return {
        "seed": 0, "game_index": 0, "turn_index": 1, "player": 0,
        "scores_before": [0, 0], "consecutive_zeros_before": 0,
        "board_before": ["".join(line) for line in board],
        "acting_rack_before": list("AENORST"), "rack_sizes_before": [7, 7],
        "bag_count_before": 85,
    }


def test_batch_matrix_is_bit_exact_to_scalar_common_worlds():
    lexicon = get_cached_lexicon(default_lexicon_path())
    context = prepare_root(synthetic_root(), lexicon, champion_seed=41)
    worlds = sample_common_worlds(
        context["unseen_tokens"], context["opponent_size"],
        root_seed=context["root_seed"], game_index=0, stream="pilot",
    )
    view = context["view"]
    before = serialize_view(view)
    batch = native_diagnostic_depth2_trial_values(view, context["native_top12"], worlds)
    scalar = [
        [native_diagnostic_depth2_trial_value(
            view, move, world["rack"], seed=world["evaluator_seed"],
            transition="legal_state", reply_model="max_score",
        ) for world in worlds]
        for move in context["native_top12"]
    ]
    assert batch == scalar
    assert len(batch) == 12 and all(len(row) == 8 for row in batch)
    assert serialize_view(view) == before


def test_batch_rejects_empty_matrix_inputs():
    lexicon = get_cached_lexicon(default_lexicon_path())
    context = prepare_root(synthetic_root(), lexicon, champion_seed=41)
    try:
        native_diagnostic_depth2_trial_values(context["view"], [], [{}])
    except ValueError as error:
        assert "moves and worlds" in str(error)
    else:
        raise AssertionError("empty M736 candidate set was accepted")
