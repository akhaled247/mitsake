"""Research-only M727 fixed-work rack-belief action-value diagnostic."""
from __future__ import annotations

import random
from dataclasses import dataclass

from .agents import _rank_search_candidates
from .game import PublicView
from .moves import Move, generate_plays, notation
from .native_bridge import native_diagnostic_depth2_trial_value
from .rules import Placement

DISCOVERY_TRIALS = 64
VALIDATION_TRIALS = 256


@dataclass(frozen=True)
class RootSelections:
    actions: tuple[Move, ...]
    uniform: Move
    posterior: Move
    uniform_discovery_value: float
    posterior_discovery_value: float
    discovery_calls: int


def move_from_payload(payload: dict) -> Move:
    placements = tuple(
        Placement(
            int(row["row"]),
            int(row["col"]),
            str(row["letter"]),
            bool(row["is_blank"]),
        )
        for row in payload["placements"]
    )


def move_to_payload(move: Move) -> dict:
    return {
        "kind": move.kind,
        "placements": [
            {
                "row": int(p.row),
                "col": int(p.col),
                "letter": str(p.letter),
                "is_blank": bool(p.is_blank),
            }
            for p in move.placements
        ],
        "exchange": list(move.exchange),
        "score": int(move.score),
        "words": list(move.words),
    }
    return Move(
        kind=str(payload["kind"]),
        placements=placements,
        score=int(payload.get("score", 0)),
        words=tuple(str(word) for word in payload.get("words", ())),
        exchange=tuple(str(tile) for tile in payload.get("exchange", ())),
    )


def _draw_particles(particles, *, count: int, seed: int) -> list[tuple[str, ...]]:
    if count <= 0 or not particles:
        raise ValueError("particle distribution and sample count must be nonempty")
    racks = [tuple(rack) for rack, _weight in particles]
    weights = [float(weight) for _rack, weight in particles]
    if any(weight < 0.0 for weight in weights) or sum(weights) <= 0.0:
        raise ValueError("particle weights must be nonnegative with positive total")
    return random.Random(seed).choices(racks, weights=weights, k=count)


def _value(view: PublicView, move: Move, rack: tuple[str, ...], seed: int) -> float:
    return native_diagnostic_depth2_trial_value(
        view, move, rack, seed=seed, transition="legal_state", reply_model="max_score"
    )


def select_root_actions(
    view: PublicView,
    previous_view: PublicView,
    previous_move: Move,
    posterior_particles,
    physical_prior_particles,
    *,
    seed: int,
    candidate_count: int = 12,
) -> RootSelections:
    """Select uniform and posterior actions without accepting hidden labels."""
    plays = generate_plays(view.board, view.rack, view.lexicon)
    actions = _rank_search_candidates(
        plays, view, candidates=candidate_count, candidate_pool="equity_score_union"
    )
    actions = actions[:candidate_count]
    if len(actions) != candidate_count:
        raise ValueError("root has insufficient play-action support")
    if previous_view.player != view.player or previous_move.kind != "play":
        raise ValueError("root lacks a same-seat previous play transition")

    prior_racks = _draw_particles(
        physical_prior_particles, count=DISCOVERY_TRIALS, seed=seed + 1
    )
    posterior_racks = _draw_particles(
        posterior_particles, count=DISCOVERY_TRIALS, seed=seed + 2
    )
    arm_racks = {
        "uniform": prior_racks,
        "posterior": posterior_racks,
    }

    selected: dict[str, tuple[Move, float]] = {}
    discovery_calls = 0
    for arm in ("uniform", "posterior"):
        racks = arm_racks[arm]
        action_values = []
        for move in actions:
            values = [
                _value(view, move, rack, seed + 1000 + trial)
                for trial, rack in enumerate(racks)
            ]
            discovery_calls += len(values)
            action_values.append(sum(values) / len(values))
        best_index = max(range(len(actions)), key=lambda i: (action_values[i], -i))
        selected[arm] = (actions[best_index], action_values[best_index])

    return RootSelections(
        actions=tuple(actions),
        uniform=selected["uniform"][0],
        posterior=selected["posterior"][0],
        uniform_discovery_value=selected["uniform"][1],
        posterior_discovery_value=selected["posterior"][1],
        discovery_calls=discovery_calls,
    )


def score_root_labels(
    view: PublicView,
    selections: RootSelections,
    actual_opponent_rack: tuple[str, ...],
    *,
    seed: int,
) -> dict:
    """Open a true-rack label only after `RootSelections` is frozen."""
    if len(actual_opponent_rack) != view.opponent_rack_size:
        raise ValueError("actual opponent rack size differs from the public root")

    oracle_racks = [tuple(actual_opponent_rack)] * DISCOVERY_TRIALS
    oracle_values = []
    for move in selections.actions:
        values = [
            _value(view, move, rack, seed + 1000 + trial)
            for trial, rack in enumerate(oracle_racks)
        ]
        oracle_values.append(sum(values) / len(values))
    oracle_index = max(
        range(len(selections.actions)), key=lambda i: (oracle_values[i], -i)
    )
    chosen = {
        "uniform": (selections.uniform, selections.uniform_discovery_value),
        "posterior": (selections.posterior, selections.posterior_discovery_value),
        "oracle": (selections.actions[oracle_index], oracle_values[oracle_index]),
    }

    validation_calls = 0
    validations: dict[str, list[float]] = {}
    for arm, (action, _discovery_value) in chosen.items():
        values = [
            _value(view, action, tuple(actual_opponent_rack), seed + 100_000 + i)
            for i in range(VALIDATION_TRIALS)
        ]
        validation_calls += len(values)
        validations[arm] = values

    return {
        "candidate_count": len(selections.actions),
        "candidate_notations": [notation(view.board, move) for move in selections.actions],
        "discovery_trials_per_action_arm": DISCOVERY_TRIALS,
        "validation_trials_per_selected_action": VALIDATION_TRIALS,
        "discovery_calls": selections.discovery_calls + len(selections.actions) * DISCOVERY_TRIALS,
        "validation_calls": validation_calls,
        "selected": {
            arm: {
                "move": action.placement_key(),
                "notation": notation(view.board, action),
                "discovery_value": discovery_value,
                "validation_value": sum(validations[arm]) / len(validations[arm]),
            }
            for arm, (action, discovery_value) in chosen.items()
        },
        "validation_trial_values": validations,
        "posterior_minus_uniform": (
            sum(validations["posterior"]) - sum(validations["uniform"])
        ) / VALIDATION_TRIALS,
        "oracle_minus_uniform": (
            sum(validations["oracle"]) - sum(validations["uniform"])
        ) / VALIDATION_TRIALS,
    }
