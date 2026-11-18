"""Public-state two-decision rollouts for the M690 allocation diagnostic."""
from __future__ import annotations

import hashlib
import random
import time
from dataclasses import dataclass

from .agents import _fallback_exchange
from .endgame import _clone_for_search, _utility
from .m683_rollout import physical_assignment
from .m689_support_search import _tile, native_equity_support
from .moves import Move
from .native_bridge import native_best_play
from .m690_allocator import (
    AllocationResult, paired_successive_halving, reference_action_stable,
    reference_means, simple_regret, ucb1_allocation,
)


@dataclass(frozen=True, slots=True)
class PositionDiagnostic:
    pssh: AllocationResult
    ucb1: AllocationResult
    pssh_regret_reference1: float
    ucb1_regret_reference1: float
    pssh_regret_reference2: float
    ucb1_regret_reference2: float
    reference_stable: bool
    reference1_means: tuple[float, ...]
    reference2_means: tuple[float, ...]
    unique_exploration_rollouts: int
    pssh_logical_calls: int
    ucb1_logical_calls: int
    reference_rollouts: int
    elapsed_ms: float


def _public_root_id(game, player: int) -> str:
    view = game.public_view(player)
    material = repr((
        len(game.history), view.scores,
        tuple(tuple(None if tile is None else tile.token() for tile in row)
              for row in view.board.grid),
        tuple(sorted(tile.token() for tile in view.rack)),
        tuple(sorted(view.unseen.items())), view.opponent_rack_size,
    )).encode()
    return hashlib.sha256(material).hexdigest()


def _scenario_seed(root_id: str, seed: int, scenario_index: int, stream: str,
                   batch: int = 0) -> int:
    if stream not in {"exploration", "reference"}:
        raise ValueError("M690 scenario stream must be exploration or reference")
    if (stream == "exploration" and batch != 0) or (stream == "reference" and batch not in (1, 2)):
        raise ValueError("M690 uses exploration batch 0 and reference batches 1 or 2")
    material = f"mitsake:M690:{stream}:{batch}:{root_id}:{seed}:{scenario_index}".encode()
    return int.from_bytes(hashlib.sha256(material).digest()[:8], "big")


def _fixed_max_score_reply(game) -> Move:
    result = native_best_play(game.board, game.racks[game.turn], game.lexicon)
    if result.best is not None:
        return result.best
    return _fallback_exchange(game.public_view(game.turn))


def public_two_decision_reward(game, action: Move, *, player: int, scenario_index: int,
                               seed: int, stream: str = "exploration", batch: int = 0
                               ) -> float:
    """Evaluate an action using one public-seeded hidden world and fixed greedy replies.

    Replies use native maximum immediate score and stable native tie order. Only
    the acting player's public view determines sampled hidden tiles; the concrete
    hidden rack/order stored in ``game`` is discarded.
    """
    if player not in (0, 1) or game.turn != player:
        raise ValueError("M690 root player must be the side to move")
    if scenario_index < 0:
        raise ValueError("scenario index must be nonnegative")
    view = game.public_view(player)
    root_id = _public_root_id(game, player)
    world_seed = _scenario_seed(root_id, seed, scenario_index, stream, batch)
    hidden_rack, bag_order = physical_assignment(
        view.unseen, view.opponent_rack_size, world_seed,
    )
    rollout = _clone_for_search(game)
    rollout.rng = random.Random(world_seed)
    rollout.racks[1 - player] = [_tile(token) for token in hidden_rack]
    rollout.bag = [_tile(token) for token in reversed(bag_order)]
    rollout.assert_tile_invariant()
    initial_spread = view.scores[player] - view.scores[1 - player]
    rollout.apply(action)
    if not rollout.over:
        reply = _fixed_max_score_reply(rollout)
        rollout.apply(reply)
    if not rollout.over and rollout.turn == player:
        reply = _fixed_max_score_reply(rollout)
        rollout.apply(reply)
    rollout.assert_tile_invariant()
    return float(_utility(rollout, player) - initial_spread)


def scenario_outcome_matrix(game, actions: tuple[Move, ...], *, player: int, seed: int,
                            scenario_count: int, stream: str = "exploration", batch: int = 0
                            ) -> tuple[tuple[float, ...], ...]:
    """Materialize per-action outcomes on a common deterministic scenario sequence."""
    if len(actions) != 4:
        raise ValueError("M690 requires exactly four fixed root actions")
    if scenario_count <= 0:
        raise ValueError("scenario count must be positive")
    return tuple(
        tuple(public_two_decision_reward(game, action, player=player,
                                         scenario_index=index, seed=seed, stream=stream,
                                         batch=batch)
              for index in range(scenario_count))
        for action in actions
    )


def top_four_public_actions(game) -> tuple[Move, ...]:
    """Frozen M690 support: native static-equity top-four from the public root."""
    return native_equity_support(game, 4)


def compare_allocators_on_position(game, actions: tuple[Move, ...], *, player: int,
                                   seed: int, reference_seed: int,
                                   reference_scenarios: int = 128) -> PositionDiagnostic:
    """Run both selectors on CRN exploration, then score disjoint references.

    Each selector gets an isolated callback that only serves requested exploration
    samples. Shared cache entries couple common random numbers across selectors;
    reference worlds are generated only after both recommendations are fixed.
    """
    if len(actions) != 4:
        raise ValueError("M690 requires exactly four frozen root actions")
    if game.turn != player:
        raise ValueError("M690 diagnostic player must be the side to move")
    if reference_scenarios != 128:
        raise ValueError("M690 reference batch size is frozen at 128 scenarios")
    started = time.perf_counter()
    exploration_cache: dict[tuple[int, int], float] = {}
    logical = {"pssh": 0, "ucb1": 0}

    def sampler_for(policy: str):
        def sample(arm: int, scenario_index: int) -> float:
            if not 0 <= arm < len(actions) or not 0 <= scenario_index < 24:
                raise AssertionError("allocator requested an out-of-budget exploration sample")
            logical[policy] += 1
            key = (arm, scenario_index)
            if key not in exploration_cache:
                exploration_cache[key] = public_two_decision_reward(
                    game, actions[arm], player=player, scenario_index=scenario_index,
                    seed=seed, stream="exploration", batch=0,
                )
            return exploration_cache[key]
        return sample

    pssh = paired_successive_halving(sampler_for("pssh"))
    ucb1 = ucb1_allocation(sampler_for("ucb1"))

    def reference(batch: int) -> tuple[tuple[float, ...], ...]:
        return tuple(
            tuple(public_two_decision_reward(
                game, action, player=player, scenario_index=index,
                seed=reference_seed, stream="reference", batch=batch,
            ) for index in range(reference_scenarios))
            for action in actions
        )

    reference1 = reference(1)
    reference2 = reference(2)
    reference1_means = reference_means(reference1)
    reference2_means = reference_means(reference2)
    return PositionDiagnostic(
        pssh=pssh,
        ucb1=ucb1,
        pssh_regret_reference1=simple_regret(pssh, reference1),
        ucb1_regret_reference1=simple_regret(ucb1, reference1),
        pssh_regret_reference2=simple_regret(pssh, reference2),
        ucb1_regret_reference2=simple_regret(ucb1, reference2),
        reference_stable=reference_action_stable(reference1, reference2),
        reference1_means=reference1_means,
        reference2_means=reference2_means,
        unique_exploration_rollouts=len(exploration_cache),
        pssh_logical_calls=logical["pssh"],
        ucb1_logical_calls=logical["ucb1"],
        reference_rollouts=2 * len(actions) * reference_scenarios,
        elapsed_ms=(time.perf_counter() - started) * 1000.0,
    )
