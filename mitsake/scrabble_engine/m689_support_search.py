"""Public MCTS with native top-K supports and progressive second-node widening."""
from __future__ import annotations

import hashlib
import time
from dataclasses import dataclass, field
from math import log, sqrt

from .agents import GreedyAgent, SearchAgent
from .endgame import _clone_for_search, _utility
from .m683_information_mcts import public_observation_key
from .m683_rollout import physical_assignment, scenario_seed
from .moves import Move, pass_move
from .rules import Placement
from .tiles import Tile


def _tile(token: str) -> Tile:
    return Tile("?", True) if token == "?" else Tile(token.upper(), token.islower())


def native_equity_support(game, count: int) -> tuple[Move, ...]:
    """Return a frozen native top-K static-equity pool; never fall back silently."""
    from .native_bridge import native_topk_static_equity

    ranked = native_topk_static_equity(
        game.board, game.racks[game.turn], game.lexicon, count
    )
    return tuple(move for _equity_value, move in ranked)


@dataclass(slots=True)
class ProgressiveActionStats:
    visits: int = 0
    value_sum: float = 0.0

    @property
    def mean(self) -> float:
        return self.value_sum / self.visits if self.visits else 0.0


@dataclass(slots=True)
class ProgressiveNode:
    actions: tuple[Move, ...]
    visits: int = 0
    stats: list[ProgressiveActionStats] = field(init=False)

    def __post_init__(self) -> None:
        if not self.actions:
            raise ValueError("M689 information node has no candidate actions")
        self.stats = [ProgressiveActionStats() for _ in self.actions]


class M689ProgressiveMCTS:
    """Share pooled action statistics by public observation, widen second nodes."""

    def __init__(self, root_player: int):
        if root_player not in (0, 1):
            raise ValueError("root player must be 0 or 1")
        self.root_player = root_player
        self.nodes: dict[tuple, ProgressiveNode] = {}

    def active_count(self, node: ProgressiveNode, *, progressive: bool) -> int:
        if not progressive:
            return len(node.actions)
        return min(len(node.actions), 1 + int(sqrt(node.visits)))

    def select(self, game, actions: tuple[Move, ...], *, progressive: bool) -> tuple[tuple, Move]:
        if game.turn != self.root_player:
            raise ValueError("M689 root policy may choose only for the root player")
        key = public_observation_key(game, self.root_player)
        node = self.nodes.get(key)
        if node is None:
            node = ProgressiveNode(tuple(actions))
            self.nodes[key] = node
        elif node.actions != tuple(actions):
            raise ValueError("M689 candidate pool changed for a repeated public observation")
        active = self.active_count(node, progressive=progressive)
        for index in range(active):
            if node.stats[index].visits == 0:
                return key, node.actions[index]
        scores = [node.stats[index].mean + sqrt(2.0 * log(max(1, node.visits))
                                                / node.stats[index].visits)
                  for index in range(active)]
        chosen = max(range(active), key=lambda index: (scores[index], -index))
        return key, node.actions[chosen]

    def backpropagate(self, path: list[tuple[tuple, Move]], reward: float) -> None:
        for key, action in path:
            node = self.nodes[key]
            index = node.actions.index(action)
            node.visits += 1
            stat = node.stats[index]
            stat.visits += 1
            stat.value_sum += float(reward)

    def recommend_root(self, game) -> Move:
        node = self.nodes.get(public_observation_key(game, self.root_player))
        if node is None or node.visits == 0:
            raise ValueError("M689 cannot recommend without a root simulation")
        index = max(range(len(node.actions)), key=lambda i: (node.stats[i].mean, -i))
        return node.actions[index]


class M689PublicSearchAgent(SearchAgent):
    """M688 live policy with bounded native supports and progressive widening."""

    def __init__(self, game, *, seed: int, budget_ms: float = 950.0,
                 max_simulations: int = 96):
        super().__init__(seed=seed, candidates=4, trials=4, rollout_depth=1,
                         reply_eval="max_score", rollout_utility="legacy")
        if budget_ms <= 0 or max_simulations <= 0:
            raise ValueError("M689 budget and simulation cap must be positive")
        self._m689_game = game
        self._m689_seed = int(seed)
        self._m689_budget_ms = float(budget_ms)
        self._m689_max_simulations = int(max_simulations)
        self.m689_simulations_by_decision: list[int] = []
        self.m689_wall_ms_by_decision: list[float] = []
        self.m689_deadline_exceeded = 0
        self.m689_root_generation_ms: list[float] = []

    def choose(self, view):  # noqa: ANN001 - agent protocol
        from .m688_public_search import _public_row, _public_template

        started = time.perf_counter()
        deadline = started + self._m689_budget_ms / 1000.0
        row = _public_row(self._m689_game, view)
        template = _public_template(row, view.lexicon)
        root_gen_start = time.perf_counter()
        root_actions = native_equity_support(template, 4)
        root_gen_ms = (time.perf_counter() - root_gen_start) * 1000.0
        self.m689_root_generation_ms.append(root_gen_ms)
        if not root_actions:
            action = pass_move()
            self.m689_simulations_by_decision.append(0)
            self.m689_wall_ms_by_decision.append((time.perf_counter() - started) * 1000.0)
            self.decision_index += 1
            return action

        tree = M689ProgressiveMCTS(view.player)
        greedy = GreedyAgent()
        reply_cache: dict[tuple, Move] = {}
        support_cache: dict[tuple, tuple[Move, ...]] = {}
        root_key_material = repr((self._m689_seed, len(self._m689_game.history), row["scores"],
                                  row["board"], row["rack"])).encode()
        root_id = hashlib.sha256(root_key_material).hexdigest()
        initial_spread = view.scores[view.player] - view.scores[1 - view.player]
        simulations = 0

        while simulations < self._m689_max_simulations and time.perf_counter() < deadline:
            root_key, root_action = tree.select(template, root_actions, progressive=False)
            opponent_tokens, bag_order = physical_assignment(
                view.unseen, view.opponent_rack_size,
                scenario_seed(root_id, 0, simulations),
            )
            game = _clone_for_search(template)
            game.racks[1 - view.player] = [_tile(token) for token in opponent_tokens]
            game.bag = [_tile(token) for token in reversed(bag_order)]
            game.assert_tile_invariant()
            path = [(root_key, root_action)]
            game.apply(root_action)
            if not game.over:
                board_key = tuple(tuple(None if cell is None else cell.token() for cell in line)
                                  for line in game.board.grid)
                reply_key = (board_key, tuple(sorted(tile.token() for tile in game.racks[game.turn])),
                             len(game.bag))
                reply = reply_cache.get(reply_key)
                if reply is None:
                    reply = greedy.choose(game.public_view(game.turn))
                    reply_cache[reply_key] = reply
                game.apply(reply)
            if not game.over and game.turn == view.player:
                second_key = public_observation_key(game, view.player)
                second_actions = support_cache.get(second_key)
                if second_actions is None:
                    second_actions = native_equity_support(game, 8) + (pass_move(),)
                    support_cache[second_key] = second_actions
                key, action = tree.select(game, second_actions, progressive=True)
                path.append((key, action))
                game.apply(action)
            reward = _utility(game, view.player) - initial_spread
            tree.backpropagate(path, reward)
            simulations += 1

        action = tree.recommend_root(template) if simulations else root_actions[0]
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        self.m689_simulations_by_decision.append(simulations)
        self.m689_wall_ms_by_decision.append(elapsed_ms)
        if elapsed_ms > self._m689_budget_ms:
            self.m689_deadline_exceeded += 1
        self.decision_index += 1
        return action
