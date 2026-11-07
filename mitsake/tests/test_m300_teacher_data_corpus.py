from __future__ import annotations

import pytest

from scripts.m300_teacher_data_corpus import validate_batch, verify_ranker_parity


@pytest.mark.parametrize(
    "batch_id,split,base_seed,games",
    [
        ("training-01", "training", 20265921, 5),
        ("training-04", "training", 20265936, 4),
        ("validation-02", "validation", 20265945, 3),
        ("test-02", "test", 20265953, 3),
    ],
)
def test_registered_collection_batches_are_frozen(batch_id, split, base_seed, games):
    assert validate_batch(batch_id) == (split, base_seed, games)


def test_unregistered_batch_cannot_be_launched():
    with pytest.raises(ValueError, match="unregistered"):
        validate_batch("training-05")


def test_rust_python_candidate_order_must_match():
    verify_ranker_parity(["a", "b"], ["a", "b"])
    with pytest.raises(ValueError, match="parity"):
        verify_ranker_parity(["a", "b"], ["b", "a"])
