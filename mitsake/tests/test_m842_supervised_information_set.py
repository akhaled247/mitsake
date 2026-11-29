from scripts.m842_supervised_information_set import (
    CHILD_CAP_SECONDS,
    SOURCE_SEEDS,
    preflight,
)


def test_m842_has_fresh_seed_frame_and_bounded_parent():
    assert SOURCE_SEEDS == tuple(range(8421001, 8421011))
    assert SOURCE_SEEDS[0] > 8391010
    assert CHILD_CAP_SECONDS == 120.0


def test_m842_source_free_preflight_does_not_touch_game_or_seed_frame():
    result = preflight()
    assert result["status"] == "PASS"
    assert result["seed_frame_touched"] is False
    assert result["nwl23_loaded_for_game"] is False
    assert result["game_evaluations"] == 0
    assert all(result["reference_sources"]["checks"].values())
