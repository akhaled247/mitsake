"""Deadline-bounded public-information MCTS agent for M688 research only."""
from __future__ import annotations

import hashlib
import time

from .agents import GreedyAgent, SearchAgent
from .board import Board
from .game import ENDGAME_DOUBLE, Game
from .m683_information_mcts import PublicInformationMCTS
from .m683_rollout import PublicObservationRollout, scenario_seed, top_equity_support
from .moves import pass_move
from .tiles import Tile


def _public_row(game, view) -> dict:
    """Serialize only actor-visible data from a live game for hidden-world sampling."""
    return {
        "source_seed": int(game.seed),
        "turn_index": len(game.history),
        "player": int(view.player),
        "scores": list(view.scores),
        "consecutive_zeros": int(game.consecutive_zeros),
        "board": [[None if cell is None else cell.token() for cell in line]
                  for line in view.board.grid],
        "rack": sorted(tile.token() for tile in view.rack),
        "unseen": {key: int(value) for key, value in sorted(view.unseen.items()) if value},
        "opponent_rack_size": int(view.opponent_rack_size),
        "bag_count": int(view.bag_count),
        "public_history": [
            {"player": event["player"], "notation": event["notation"],
             "score": event["score"], "scores": list(event["scores"])}
            for event in game.history
        ],
    }


def _tile(token: str) -> Tile:
    return Tile("?", True) if token == "?" else Tile(token.upper(), token.islower())


def _public_template(row: dict, lexicon) -> Game:
    """Build a legal hidden-world placeholder without enumerating all rack worlds."""
    game = Game(lexicon, seed=int(row["source_seed"]), endgame_mode=ENDGAME_DOUBLE)
    game.turn = int(row["player"])
    game.scores = list(row["scores"])
    game.consecutive_zeros = int(row["consecutive_zeros"])
    game.over = False
    game.end_reason = None
    game.adjustment = None
    game.board = Board()
    for r, line in enumerate(row["board"]):
        for c, token in enumerate(line):
            if token is not None:
                game.board.grid[r][c] = _tile(token)
    game.board.sync_placed_count()
    root = game.turn
    game.racks = [[], []]
    game.racks[root] = [_tile(token) for token in row["rack"]]
    unseen = [token for token, count in sorted(row["unseen"].items())
              for _ in range(int(count))]
    opponent_size, bag_count = int(row["opponent_rack_size"]), int(row["bag_count"])
    if len(unseen) != opponent_size + bag_count:
        raise ValueError("public unseen multiset disagrees with hidden rack and bag sizes")
    game.racks[1 - root] = [_tile(token) for token in unseen[:opponent_size]]
    game.bag = [_tile(token) for token in unseen[opponent_size:]]
    game.history = [dict(event) for event in row["public_history"]]
    game.rng.seed(int(row["source_seed"]))
    game.assert_tile_invariant()
    return game


class M688PublicSearchAgent(SearchAgent):
    """Apply M683's information-set MCTS at each live decision under a wall budget.

    The live game is used only to read public state. Every rollout rebuilds a sanitized
    template and draws the opponent rack and ordered bag from the public unseen multiset.
    """

    def __init__(self, game, *, seed: int, budget_ms: float = 950.0,
                 max_simulations: int = 96):
        super().__init__(seed=seed, candidates=4, trials=4, rollout_depth=1,
                         reply_eval="max_score", rollout_utility="legacy")
        if budget_ms <= 0 or max_simulations <= 0:
            raise ValueError("M688 budget and simulation limit must be positive")
        self._m688_game = game
        self._m688_seed = int(seed)
        self._m688_budget_ms = float(budget_ms)
        self._m688_max_simulations = int(max_simulations)
        self.m688_simulations_by_decision: list[int] = []
        self.m688_wall_ms_by_decision: list[float] = []
        self.m688_deadline_exceeded = 0

    def choose(self, view):  # noqa: ANN001 - agent protocol
        started = time.perf_counter()
        deadline = started + self._m688_budget_ms / 1000.0
        row = _public_row(self._m688_game, view)
        template = _public_template(row, view.lexicon)
        actions = top_equity_support(template, 4)
        if not actions:
            return pass_move()

        tree = PublicInformationMCTS(root_player=view.player)
        rollout = PublicObservationRollout(
            template, root_player=view.player, root_actions=actions, tree=tree
        )
        root_key_material = repr((self._m688_seed, len(self._m688_game.history),
                                  row["scores"], row["board"], row["rack"])).encode()
        root_id = hashlib.sha256(root_key_material).hexdigest()
        simulations = 0
        while simulations < self._m688_max_simulations and time.perf_counter() < deadline:
            rollout.simulate(seed=scenario_seed(root_id, 0, simulations))
            simulations += 1
        action = tree.recommend(template) if simulations else actions[0]
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        self.m688_simulations_by_decision.append(simulations)
        self.m688_wall_ms_by_decision.append(elapsed_ms)
        if elapsed_ms > self._m688_budget_ms:
            self.m688_deadline_exceeded += 1
        self.decision_index += 1
        return action
