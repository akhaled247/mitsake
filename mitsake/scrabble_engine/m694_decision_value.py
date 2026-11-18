"""M694 shared-information search and independent heldout action evaluation."""
from __future__ import annotations

import hashlib
import time
from collections.abc import Sequence

from .agents import GreedyAgent
from .endgame import _clone_for_search, _utility
from .game import Game
from .m683_information_mcts import PublicInformationMCTS
from .m683_rollout import PublicObservationRollout, physical_assignment, top_equity_support
from .moves import Move
from .tiles import Tile


def heldout_world_seed(root_id: str, repetition: int, world_index: int) -> int:
    material = f"mitsake:M694:heldout:{root_id}:{repetition}:{world_index}".encode()
    return int.from_bytes(hashlib.sha256(material).digest()[:8], "big")


def _tile(token: str) -> Tile:
    return Tile("?", True) if token == "?" else Tile(token.upper(), token.islower())


def train_root(
    template: Game,
    root_actions: Sequence[Move],
    *,
    root_player: int,
    root_id: str,
    repetitions: int = 5,
    simulations: int = 512,
) -> dict:
    """Train the shared-observation and per-determinization trees symmetrically."""
    from .m683_rollout import run_repetition, scenario_seed

    if len(root_actions) != 4 or repetitions <= 0 or simulations <= 0:
        raise ValueError("invalid M694 root support or training budget")
    arms = {}
    for name, omniscient in (("treatment", False), ("control", True)):
        results = []
        for repetition in range(repetitions):
            tree = PublicInformationMCTS(
                root_player=root_player, omniscient_control=omniscient
            )
            rollout = PublicObservationRollout(
                template, root_player=root_player,
                root_actions=tuple(root_actions), tree=tree,
            )
            started_wall, started_cpu = time.perf_counter(), time.process_time()
            rewards = run_repetition(
                rollout, root_id=root_id, repetition=repetition, simulations=simulations
            )
            wall = time.perf_counter() - started_wall
            cpu = time.process_time() - started_cpu
            counts = tree.root_counts(template)
            chosen = tree.recommend(template)
            if len(rewards) != simulations or sum(counts) != simulations:
                raise AssertionError("M694 training simulation budget mismatch")
            results.append({
                "repetition": repetition,
                "selected_root_index": tuple(root_actions).index(chosen),
                "scenario_seeds": [scenario_seed(root_id, repetition, i)
                                   for i in range(simulations)],
                "root_action_counts": list(counts),
                "mean_training_return": sum(rewards) / len(rewards),
                "simulation_count": len(rewards), "node_count": len(tree.nodes),
                "wall_seconds": wall, "cpu_seconds": cpu,
            })
        arms[name] = results
    return arms


def evaluate_action_on_worlds(
    template: Game,
    root_actions: Sequence[Move],
    selected_index: int,
    *,
    root_player: int,
    root_id: str,
    repetitions: int = 5,
    worlds_per_repetition: int = 256,
) -> list[dict]:
    """Score a frozen first action on disjoint worlds with a common fixed continuation."""
    if not 0 <= selected_index < len(root_actions):
        raise ValueError("selected M694 action index is outside the frozen support")
    if not 0 < worlds_per_repetition:
        raise ValueError("M694 heldout world budget must be positive")
    view = template.public_view(root_player)
    initial_spread = view.scores[root_player] - view.scores[1 - root_player]
    action = root_actions[selected_index]
    output: list[dict] = []
    opponent = GreedyAgent()
    for repetition in range(repetitions):
        values = []
        seeds = []
        for world_index in range(worlds_per_repetition):
            seed = heldout_world_seed(root_id, repetition, world_index)
            seeds.append(seed)
            opponent_rack, bag_order = physical_assignment(
                view.unseen, view.opponent_rack_size, seed
            )
            game = _clone_for_search(template)
            game.racks[1 - root_player] = [_tile(token) for token in opponent_rack]
            game.bag = [_tile(token) for token in reversed(bag_order)]
            game.assert_tile_invariant()
            game.apply(action)
            if not game.over:
                game.apply(opponent.choose(game.public_view(game.turn)))
            if not game.over and game.turn == root_player:
                continuation = top_equity_support(game, count=1)[0]
                game.apply(continuation)
            game.assert_tile_invariant()
            values.append(_utility(game, root_player) - initial_spread)
        output.append({"repetition": repetition, "world_seeds": seeds,
                       "mean_utility": sum(values) / len(values),
                       "world_count": len(values)})
    return output


def evaluate_both_arms(
    template: Game,
    root_actions: Sequence[Move],
    treatment_index: int | Sequence[int],
    control_index: int | Sequence[int],
    *,
    root_player: int,
    root_id: str,
    repetitions: int = 5,
    worlds_per_repetition: int = 256,
) -> tuple[list[dict], list[dict]]:
    treatment_indices = ([treatment_index] * repetitions if isinstance(treatment_index, int)
                         else list(treatment_index))
    control_indices = ([control_index] * repetitions if isinstance(control_index, int)
                       else list(control_index))
    if len(treatment_indices) != repetitions or len(control_indices) != repetitions:
        raise ValueError("M694 requires one frozen action per evaluation repetition")
    treatment = [evaluate_action_on_worlds(
        template, root_actions, index, root_player=root_player,
        root_id=f"{root_id}:policyrep:{rep}", repetitions=1,
        worlds_per_repetition=worlds_per_repetition,
    )[0] for rep, index in enumerate(treatment_indices)]
    control = [evaluate_action_on_worlds(
        template, root_actions, index, root_player=root_player,
        root_id=f"{root_id}:policyrep:{rep}", repetitions=1,
        worlds_per_repetition=worlds_per_repetition,
    )[0] for rep, index in enumerate(control_indices)]
    for repetition, row in enumerate(treatment):
        row["repetition"] = repetition
        row["selected_root_index"] = treatment_indices[repetition]
    for repetition, row in enumerate(control):
        row["repetition"] = repetition
        row["selected_root_index"] = control_indices[repetition]
    if [r["world_seeds"] for r in treatment] != [r["world_seeds"] for r in control]:
        raise AssertionError("M694 arms did not share independent heldout worlds")
    return treatment, control
