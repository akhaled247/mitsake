from scrabble_engine.benchmark import summarize


def test_single_game_interval_is_null():
    report = summarize([1.0], [12])
    assert report["score_rate_se"] is None
    assert report["score_rate_ci95"] is None


def test_clean_sweep_has_zero_sample_variance():
    report = summarize([1.0] * 5, [10, 10, 10, 10, 10])
    assert report["score_rate"] == 1.0
    assert report["score_rate_se"] == 0.0
    assert report["score_rate_ci95"] == [1.0, 1.0]
