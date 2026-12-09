"""Reusable root-visit census for future depth-two screen runners.

M-959's frozen ``run_arm`` broke the search-turn loop at the first per-root
visit-quota failure, then compared that partial sum with the game-wide
``depth2_trials_full`` counter. This helper always scans every supplied turn,
records reasons, and reconciles visit totals only after the full scan.
Cap-hit / fallback-depth1 checks stay independent of that reconciliation.
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any, Mapping, Sequence

NATIVE_DEPTH2_SCHEMA = "native-depth2-root-work-v1"
EXACT_ENDGAME_SCHEMA = "exact-endgame-decision-v1"
DEFAULT_EXPECTED_VISITS_PER_ROOT = 8


def _as_int(value: Any) -> int | None:
    if type(value) is bool:
        return None
    if type(value) is int:
        return value
    if type(value) is float and math.isfinite(value) and value == int(value):
        return int(value)
    return None


def _reason_tuple(reasons: list[str]) -> tuple[str, ...]:
    return tuple(reasons)


@dataclass(frozen=True)
class RootCensusTurnObservation:
    turn_index: int
    schema: str | None
    counted_as_native_depth2: bool
    candidate_count_reported: int | None
    candidate_count_observed: int | None
    observed_trials: tuple[int | None, ...]
    visit_sum: int
    reasons: tuple[str, ...]


@dataclass(frozen=True)
class RootCensusResult:
    observed_root_visits: int
    native_depth2_decisions: int
    scanned_all_turns: bool
    records_well_formed: bool
    per_root_visit_quota_ok: bool
    visit_total_reconciles: bool
    cap_fallback_ok: bool
    depth2_trials_full: int | None
    depth2_cap_hits: int | None
    depth2_trials_fallback_depth1: int | None
    reasons: tuple[str, ...]
    turn_observations: tuple[RootCensusTurnObservation, ...]

    @property
    def census_integrity_ok(self) -> bool:
        return (
            self.scanned_all_turns
            and self.records_well_formed
            and self.per_root_visit_quota_ok
            and self.visit_total_reconciles
            and self.cap_fallback_ok
            and self.native_depth2_decisions > 0
        )

    def as_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["census_integrity_ok"] = self.census_integrity_ok
        return payload


def _audit_one_turn(
    row: Any,
    turn_index: int,
    *,
    expected_visits_per_root: int,
) -> RootCensusTurnObservation:
    reasons: list[str] = []
    if not isinstance(row, Mapping):
        reasons.append("search_turn_not_mapping")
        return RootCensusTurnObservation(
            turn_index=turn_index,
            schema=None,
            counted_as_native_depth2=False,
            candidate_count_reported=None,
            candidate_count_observed=None,
            observed_trials=(),
            visit_sum=0,
            reasons=_reason_tuple(reasons),
        )

    trace = row.get("search_decision_diagnostics")
    if not isinstance(trace, Mapping):
        reasons.append("missing_or_malformed_diagnostics")
        return RootCensusTurnObservation(
            turn_index=turn_index,
            schema=None,
            counted_as_native_depth2=False,
            candidate_count_reported=None,
            candidate_count_observed=None,
            observed_trials=(),
            visit_sum=0,
            reasons=_reason_tuple(reasons),
        )

    schema = trace.get("schema")
    schema_text = schema if isinstance(schema, str) else None
    if schema_text is None:
        reasons.append("missing_or_malformed_schema")
    if schema_text == EXACT_ENDGAME_SCHEMA:
        return RootCensusTurnObservation(
            turn_index=turn_index,
            schema=schema_text,
            counted_as_native_depth2=False,
            candidate_count_reported=_as_int(trace.get("candidate_count")),
            candidate_count_observed=None,
            observed_trials=(),
            visit_sum=0,
            reasons=_reason_tuple(reasons),
        )
    if schema_text != NATIVE_DEPTH2_SCHEMA:
        reasons.append("unexpected_diagnostics_schema")

    raw_candidates = trace.get("candidates", [])
    if not isinstance(raw_candidates, list):
        reasons.append("malformed_candidate_list")
        return RootCensusTurnObservation(
            turn_index=turn_index,
            schema=schema_text,
            counted_as_native_depth2=False,
            candidate_count_reported=_as_int(trace.get("candidate_count")),
            candidate_count_observed=None,
            observed_trials=(),
            visit_sum=0,
            reasons=_reason_tuple(reasons),
        )

    reported = _as_int(trace.get("candidate_count"))
    observed_count = len(raw_candidates)
    if reported is not None and reported != observed_count:
        reasons.append("candidate_count_mismatch")

    if not raw_candidates:
        return RootCensusTurnObservation(
            turn_index=turn_index,
            schema=schema_text,
            counted_as_native_depth2=False,
            candidate_count_reported=reported,
            candidate_count_observed=observed_count,
            observed_trials=(),
            visit_sum=0,
            reasons=_reason_tuple(reasons),
        )

    trial_values: list[int | None] = []
    visit_sum = 0
    quota_ok = True
    for candidate in raw_candidates:
        if not isinstance(candidate, Mapping):
            reasons.append("malformed_candidate")
            trial_values.append(None)
            quota_ok = False
            continue
        parsed = _as_int(candidate.get("observed_trials"))
        trial_values.append(parsed)
        if parsed is None:
            reasons.append("malformed_observed_trials")
            quota_ok = False
            continue
        visit_sum += parsed
        if parsed != expected_visits_per_root:
            reasons.append("per_root_visit_quota")
            quota_ok = False

    if not quota_ok and "per_root_visit_quota" not in reasons and "malformed_observed_trials" not in reasons:
        reasons.append("per_root_visit_quota")

    return RootCensusTurnObservation(
        turn_index=turn_index,
        schema=schema_text,
        counted_as_native_depth2=schema_text == NATIVE_DEPTH2_SCHEMA,
        candidate_count_reported=reported,
        candidate_count_observed=observed_count,
        observed_trials=tuple(trial_values),
        visit_sum=visit_sum,
        reasons=_reason_tuple(reasons),
    )


def audit_root_census(
    search_turns: Sequence[Any] | None,
    game: Mapping[str, Any] | None = None,
    *,
    expected_visits_per_root: int = DEFAULT_EXPECTED_VISITS_PER_ROOT,
    expected_cap_hits: int = 0,
    expected_fallback_depth1: int = 0,
) -> RootCensusResult:
    """Scan every search turn; never stop accumulating after an integrity hit."""
    reasons: list[str] = []
    observations: list[RootCensusTurnObservation] = []
    observed_root_visits = 0
    native_depth2_decisions = 0
    records_well_formed = True
    per_root_visit_quota_ok = True

    rows: Sequence[Any]
    if search_turns is None:
        reasons.append("missing_search_turns")
        records_well_formed = False
        rows = ()
    elif isinstance(search_turns, (str, bytes)):
        reasons.append("malformed_search_turns")
        records_well_formed = False
        rows = ()
    else:
        try:
            rows = list(search_turns)
        except TypeError:
            reasons.append("malformed_search_turns")
            records_well_formed = False
            rows = ()

    for turn_index, row in enumerate(rows):
        observation = _audit_one_turn(
            row,
            turn_index,
            expected_visits_per_root=expected_visits_per_root,
        )
        observations.append(observation)
        observed_root_visits += observation.visit_sum
        if observation.counted_as_native_depth2:
            native_depth2_decisions += 1
        if observation.reasons:
            for reason in observation.reasons:
                if reason not in reasons:
                    reasons.append(reason)
            if any(
                reason in observation.reasons
                for reason in (
                    "search_turn_not_mapping",
                    "missing_or_malformed_diagnostics",
                    "missing_or_malformed_schema",
                    "malformed_candidate_list",
                    "malformed_candidate",
                    "malformed_observed_trials",
                    "candidate_count_mismatch",
                    "unexpected_diagnostics_schema",
                )
            ):
                records_well_formed = False
            if "per_root_visit_quota" in observation.reasons or "malformed_observed_trials" in observation.reasons:
                per_root_visit_quota_ok = False

    if native_depth2_decisions == 0:
        reasons.append("no_native_depth2_decisions")

    depth2_trials_full: int | None = None
    depth2_cap_hits: int | None = None
    depth2_trials_fallback_depth1: int | None = None
    visit_total_reconciles = False
    cap_fallback_ok = False

    if not isinstance(game, Mapping):
        reasons.append("missing_or_malformed_game")
    else:
        depth2_trials_full = _as_int(game.get("depth2_trials_full"))
        depth2_cap_hits = _as_int(game.get("depth2_cap_hits"))
        depth2_trials_fallback_depth1 = _as_int(game.get("depth2_trials_fallback_depth1"))
        if depth2_trials_full is None:
            reasons.append("missing_or_malformed_depth2_trials_full")
        elif depth2_trials_full == observed_root_visits:
            visit_total_reconciles = True
        else:
            reasons.append("visit_total_mismatch")
        if depth2_cap_hits is None or depth2_trials_fallback_depth1 is None:
            reasons.append("missing_or_malformed_cap_fallback")
        elif depth2_cap_hits == expected_cap_hits and depth2_trials_fallback_depth1 == expected_fallback_depth1:
            cap_fallback_ok = True
        else:
            reasons.append("cap_fallback_nonzero")

    return RootCensusResult(
        observed_root_visits=observed_root_visits,
        native_depth2_decisions=native_depth2_decisions,
        scanned_all_turns=True,
        records_well_formed=records_well_formed,
        per_root_visit_quota_ok=per_root_visit_quota_ok,
        visit_total_reconciles=visit_total_reconciles,
        cap_fallback_ok=cap_fallback_ok,
        depth2_trials_full=depth2_trials_full,
        depth2_cap_hits=depth2_cap_hits,
        depth2_trials_fallback_depth1=depth2_trials_fallback_depth1,
        reasons=_reason_tuple(reasons),
        turn_observations=tuple(observations),
    )
