import json

import pytest

from scrabble_engine.experiment_seed_guard import (
    ExperimentSeedReservation,
    ReservationError,
)


def _counter_factory(calls):
    def factory(seed, *args, **kwargs):
        calls.append((seed, args, kwargs))
        return {"seed": seed}

    return factory


def test_matching_manifest_dispatches_each_authorized_slot_once():
    manifest = {"bootstrap": (11, 12), "heldout": (21,)}
    calls = []
    guard = ExperimentSeedReservation(manifest, manifest, _counter_factory(calls))

    assert guard.create("bootstrap", 11, "arg", label="ok") == {"seed": 11}
    assert guard.create("bootstrap", 12) == {"seed": 12}
    assert guard.create("heldout", 21) == {"seed": 21}
    guard.assert_fully_consumed()
    assert len(calls) == 3


def test_stale_hardcoded_runner_schedule_fails_before_factory_can_run():
    calls = []
    manifest = {"bootstrap": (8712001, 8712002)}
    stale_runner = {"bootstrap": (8711001, 8711002)}

    with pytest.raises(ReservationError, match="does not exactly match"):
        ExperimentSeedReservation(manifest, stale_runner, _counter_factory(calls))

    assert calls == []


def test_out_of_range_and_wrong_stage_slots_fail_before_factory():
    calls = []
    manifest = {"bootstrap": (31,), "heldout": (41,)}
    guard = ExperimentSeedReservation(manifest, manifest, _counter_factory(calls))

    with pytest.raises(ReservationError, match="not reserved"):
        guard.create("bootstrap", 41)
    with pytest.raises(ReservationError, match="unauthorized stage"):
        guard.create("unknown", 31)
    with pytest.raises(ReservationError, match="unauthorized stage"):
        guard.create("bootstrap", True)
    assert calls == []


def test_duplicate_dispatch_fails_before_second_factory_call():
    calls = []
    schedule = {"paired": (51,)}
    guard = ExperimentSeedReservation(schedule, schedule, _counter_factory(calls))

    guard.create("paired", 51)
    with pytest.raises(ReservationError, match="already consumed"):
        guard.create("paired", 51)
    assert len(calls) == 1


def test_duplicate_manifest_slot_is_rejected():
    calls = []
    with pytest.raises(ReservationError, match="contains duplicate seeds"):
        ExperimentSeedReservation(
            {"stage": (52, 52)}, {"stage": (52, 52)}, _counter_factory(calls)
        )
    assert calls == []


def test_factory_exception_still_consumes_reserved_slot():
    calls = []

    def failing_factory(seed):
        calls.append(seed)
        raise RuntimeError("factory failed")

    schedule = {"stage": (61,)}
    guard = ExperimentSeedReservation(schedule, schedule, failing_factory)
    with pytest.raises(RuntimeError, match="factory failed"):
        guard.create("stage", 61)
    with pytest.raises(ReservationError, match="already consumed"):
        guard.create("stage", 61)
    assert calls == [61]


def test_manifest_file_requires_schema_and_exact_runner_schedule(tmp_path):
    manifest_path = tmp_path / "reservation.json"
    manifest_path.write_text(
        json.dumps({"version": 1, "stages": {"test": [71, 72]}}),
        encoding="utf-8",
    )
    calls = []
    guard = ExperimentSeedReservation.from_file(
        manifest_path,
        {"test": (71, 72)},
        _counter_factory(calls),
    )
    assert guard.create("test", 72) == {"seed": 72}
    assert len(calls) == 1

    with pytest.raises(ReservationError, match="does not exactly match"):
        ExperimentSeedReservation.from_file(
            manifest_path,
            {"test": (71, 73)},
            _counter_factory(calls),
        )
    invalid_path = tmp_path / "invalid.json"
    invalid_path.write_text(json.dumps({"version": 2, "stages": {"test": [71]}}))
    with pytest.raises(ReservationError, match="version 1"):
        ExperimentSeedReservation.from_file(
            invalid_path, {"test": (71,)}, _counter_factory(calls)
        )


def test_unconsumed_reservation_is_detectable():
    schedule = {"stage": (81, 82)}
    guard = ExperimentSeedReservation(schedule, schedule, lambda seed: seed)
    guard.create("stage", 81)
    with pytest.raises(ReservationError, match="unconsumed slots"):
        guard.assert_fully_consumed()
