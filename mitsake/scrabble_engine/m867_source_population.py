"""M867 policy-profile assignment and coverage metrics."""
from __future__ import annotations

PROFILES = {
    0: ("greedy", "greedy"),
    1: ("greedy", "heuristic"),
    2: ("heuristic", "greedy"),
    3: ("heuristic", "heuristic"),
}
SEED_START = 8661001
SEED_STOP = 8661128


def profile_for_seed(seed: int) -> int:
    if not SEED_START <= seed <= SEED_STOP:
        raise ValueError("seed is outside the frozen M867 frame")
    return ((seed - SEED_START) // 2) % 4


def source_event(*, seed: int, arm: str, profile: int | None,
                 eligible: bool, descriptor: list[int] | None,
                 turn_index: int, game_complete: bool) -> dict:
    """Build the only permitted durable row; no state/action fields are accepted."""
    return {
        "seed": int(seed), "arm": arm, "profile": profile,
        "game_complete": bool(game_complete), "eligible": bool(eligible),
        "descriptor": list(descriptor) if descriptor is not None else None,
        "turn_index": int(turn_index),
    }


def outputs_are_fresh(events_path, result_path) -> bool:
    return not events_path.exists() and not result_path.exists()


def common_descriptor_cells(rows: list[dict]) -> set[tuple[int, ...]]:
    by_arm_parity = {(arm, parity): set() for arm in ("control", "treatment")
                     for parity in (0, 1)}
    for row in rows:
        if not row.get("game_complete"):
            continue
        arm = row["arm"]
        parity = int(row["seed"]) & 1
        descriptor = row.get("descriptor")
        if row.get("eligible") and descriptor is not None:
            by_arm_parity[(arm, parity)].add(tuple(int(x) for x in descriptor))
    result = {}
    for arm in ("control", "treatment"):
        result[arm] = by_arm_parity[(arm, 0)] & by_arm_parity[(arm, 1)]
    return result


def validate_complete_frame(rows: list[dict]) -> dict:
    expected = set(range(SEED_START, SEED_STOP + 1))
    by_arm_seed = {}
    profile_counts = {i: 0 for i in range(4)}
    for row in rows:
        seed = int(row["seed"])
        arm = row["arm"]
        if seed not in expected or arm not in ("control", "treatment"):
            raise ValueError("row outside the registered seed/arm frame")
        key = (arm, seed)
        if key in by_arm_seed:
            raise ValueError("duplicate seed/arm row")
        if not row.get("game_complete"):
            raise ValueError("incomplete game row")
        if not isinstance(row.get("eligible"), bool):
            raise ValueError("eligibility must be a boolean")
        descriptor = row.get("descriptor")
        if row["eligible"]:
            if not isinstance(descriptor, list) or len(descriptor) != 4:
                raise ValueError("eligible rows require a four-component descriptor")
            d = tuple(int(x) for x in descriptor)
            if not (0 <= d[0] < 2 and 0 <= d[1] < 2 and 0 <= d[2] < 3 and 0 <= d[3] < 2):
                raise ValueError("descriptor outside the frozen 24-cell grid")
        elif descriptor is not None:
            raise ValueError("ineligible rows cannot carry a descriptor")
        if arm == "control":
            if row.get("profile") is not None:
                raise ValueError("control must be the registered GG profile")
        else:
            profile = profile_for_seed(seed)
            if row.get("profile") != profile:
                raise ValueError("treatment seed/profile binding mismatch")
            profile_counts[profile] += 1
        by_arm_seed[key] = row
    if len(by_arm_seed) != 2 * len(expected):
        raise ValueError("registered frame is incomplete")
    for seed in expected:
        control = by_arm_seed[("control", seed)]
        treatment = by_arm_seed[("treatment", seed)]
        if control["seed"] != treatment["seed"]:
            raise ValueError("paired seed mismatch")
    if profile_counts != {i: 32 for i in range(4)}:
        raise ValueError("treatment profile quotas do not match")
    return profile_counts


def coverage_gate(rows: list[dict]) -> dict:
    validate_complete_frame(rows)
    common = common_descriptor_cells(rows)
    control_n = len(common["control"])
    treatment_n = len(common["treatment"])
    return {
        "control_common_cells": control_n,
        "treatment_common_cells": treatment_n,
        "treatment_minus_control": treatment_n - control_n,
        "pass": treatment_n >= 4 and treatment_n >= control_n + 2,
    }


def coverage_report(rows: list[dict]) -> dict:
    profile_counts = validate_complete_frame(rows)
    common = common_descriptor_cells(rows)
    unions = {arm: set() for arm in ("control", "treatment")}
    per_profile = {i: {"eligible": 0, "descriptors": set(), "common_cells": set(),
                       "parity": {0: set(), 1: set()}} for i in range(4)}
    by_arm_seed = {}
    paired = {"both_eligible": 0, "treatment_only": 0,
              "control_only": 0, "neither": 0}
    for row in rows:
        seed, arm = int(row["seed"]), row["arm"]
        by_arm_seed[(arm, seed)] = row
        if row["eligible"]:
            cell = tuple(row["descriptor"])
            unions[arm].add(cell)
            if arm == "treatment":
                bucket = per_profile[row["profile"]]
                bucket["eligible"] += 1
                bucket["descriptors"].add(cell)
                bucket["parity"][seed & 1].add(cell)
    for seed in range(SEED_START, SEED_STOP + 1):
        control = by_arm_seed[("control", seed)]["eligible"]
        treatment = by_arm_seed[("treatment", seed)]["eligible"]
        paired["both_eligible" if control and treatment else
               "treatment_only" if treatment else
               "control_only" if control else "neither"] += 1
    for info in per_profile.values():
        info["common_cells"] = info["parity"][0] & info["parity"][1]
    return {
        "treatment_profile_game_counts": profile_counts,
        "union_descriptor_cells": {arm: sorted([list(x) for x in cells])
                                    for arm, cells in unions.items()},
        "common_descriptor_cells": {arm: sorted([list(x) for x in cells])
                                    for arm, cells in common.items()},
        "per_profile": {
            str(i): {
                "eligible": info["eligible"],
                "union_descriptor_cells": sorted([list(x) for x in info["descriptors"]]),
                "common_descriptor_cells": sorted([list(x) for x in info["common_cells"]]),
            } for i, info in per_profile.items()
        },
        "paired_seed_eligibility": paired,
    }
