"""Fail-closed binding of experiment game dispatch to a frozen seed manifest."""

from __future__ import annotations

import json
from pathlib import Path
import threading
from typing import Any, Callable, Mapping, Sequence


class ReservationError(ValueError):
    """The configured schedule or requested game is outside its reservation."""


def _normalize_schedule(
    schedule: Mapping[str, Sequence[int]], *, label: str
) -> dict[str, tuple[int, ...]]:
    if not isinstance(schedule, Mapping) or not schedule:
        raise ReservationError(f"{label} must be a nonempty stage-to-seeds mapping")

    normalized: dict[str, tuple[int, ...]] = {}
    for stage, seeds in schedule.items():
        if not isinstance(stage, str) or not stage:
            raise ReservationError(f"{label} contains an invalid stage name")
        if isinstance(seeds, (str, bytes)):
            raise ReservationError(f"{label} stage {stage!r} must contain integer seeds")
        try:
            values = tuple(seeds)
        except TypeError as exc:
            raise ReservationError(
                f"{label} stage {stage!r} must contain an iterable of seeds"
            ) from exc
        if not values or any(type(seed) is not int or seed < 0 for seed in values):
            raise ReservationError(f"{label} stage {stage!r} has invalid seeds")
        if len(values) != len(set(values)):
            raise ReservationError(f"{label} stage {stage!r} contains duplicate seeds")
        normalized[stage] = values
    return normalized


class ExperimentSeedReservation:
    """Validate a runner schedule and guard each game-factory invocation.

    The reservation manifest is the authority. A runner must provide its complete
    intended schedule at construction; a mismatch fails before any game can be
    created. Each authorized ``(stage, seed)`` slot can be consumed once.
    """

    def __init__(
        self,
        manifest: Mapping[str, Sequence[int]],
        runner_schedule: Mapping[str, Sequence[int]],
        game_factory: Callable[..., Any],
    ) -> None:
        self._manifest = _normalize_schedule(manifest, label="manifest")
        configured = _normalize_schedule(runner_schedule, label="runner schedule")
        if configured != self._manifest:
            raise ReservationError("runner schedule does not exactly match reservation")
        if not callable(game_factory):
            raise TypeError("game_factory must be callable")
        self._game_factory = game_factory
        self._allowed = {stage: frozenset(seeds) for stage, seeds in self._manifest.items()}
        self._consumed: set[tuple[str, int]] = set()
        self._lock = threading.Lock()

    @classmethod
    def from_file(
        cls,
        path: str | Path,
        runner_schedule: Mapping[str, Sequence[int]],
        game_factory: Callable[..., Any],
    ) -> "ExperimentSeedReservation":
        """Load a version-1 JSON manifest with exactly ``version`` and ``stages``."""
        try:
            payload = json.loads(Path(path).read_text(encoding="utf-8-sig"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ReservationError(f"cannot load reservation manifest: {path}") from exc
        if (
            not isinstance(payload, dict)
            or set(payload) != {"version", "stages"}
            or payload["version"] != 1
            or not isinstance(payload["stages"], dict)
        ):
            raise ReservationError("manifest must be version 1 with a stages mapping")
        return cls(payload["stages"], runner_schedule, game_factory)

    def create(self, stage: str, seed: int, *args: Any, **kwargs: Any) -> Any:
        """Consume one authorized slot, then invoke the game factory exactly once."""
        if type(seed) is not int or stage not in self._allowed:
            raise ReservationError(f"unauthorized stage/seed slot: {stage!r}, {seed!r}")
        slot = (stage, seed)
        if seed not in self._allowed[stage]:
            raise ReservationError(f"seed {seed} is not reserved for stage {stage!r}")
        with self._lock:
            if slot in self._consumed:
                raise ReservationError(f"reserved slot already consumed: {stage!r}, {seed}")
            # Consume before user code: a factory exception must not enable replay.
            self._consumed.add(slot)
        return self._game_factory(seed, *args, **kwargs)

    def assert_fully_consumed(self) -> None:
        expected = {
            (stage, seed)
            for stage, seeds in self._manifest.items()
            for seed in seeds
        }
        with self._lock:
            missing = expected - self._consumed
        if missing:
            raise ReservationError(f"reservation has unconsumed slots: {sorted(missing)!r}")
