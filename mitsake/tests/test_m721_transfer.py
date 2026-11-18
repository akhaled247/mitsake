import pytest

from scrabble_engine.m721_transfer import make_result_shell, validate_result_shell


def _inputs():
    root = {"source_seed": 7210201, "turn_index": 14, "player": 0,
            "search_seat": 0, "opponent_profile": "greedy"}
    keys = [[[[i, 7, chr(65 + i), False]]] for i in range(12)]
    return root, keys


def test_result_shell_is_complete_json_serializable_before_native_calls():
    root, keys = _inputs()
    row = make_result_shell(root, keys, list(range(12)), list(range(12)), list(range(12)))
    validate_result_shell(row)
    assert row["pairwise_choice"] == row["ridge_choice"] == row["equity_choice"] == 11
    assert row["reference_candidate_means"] == []
    assert row["calls"] == 0


def test_result_shell_rejects_missing_metadata_nonfinite_and_duplicate_actions():
    root, keys = _inputs()
    with pytest.raises(ValueError, match="missing root metadata"):
        make_result_shell({k: v for k, v in root.items() if k != "search_seat"},
                          keys, [0] * 12, [0] * 12, [0] * 12)
    with pytest.raises(ValueError, match="finite"):
        make_result_shell(root, keys, [float("nan")] + [0] * 11, [0] * 12, [0] * 12)
    with pytest.raises(ValueError, match="unique"):
        make_result_shell(root, [keys[0]] * 12, [0] * 12, [0] * 12, [0] * 12)
