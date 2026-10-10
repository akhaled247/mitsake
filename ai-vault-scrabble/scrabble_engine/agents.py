"""Diagnostic agents. None of them reads the opponent's exact rack."""

from __future__ import annotations

import random

from .evaluate import equity, leave_value, remaining_letters, tie_key, tile_leave
from .game import PublicView
from .moves import Move, generate_exchanges, generate_plays, pass_move
from .tiles import EXCHANGE_MIN_BAG, Tile


class RandomAgent:
    """`plays`: uniform over legal plays, else exchanges, else pass.

    `uniform`: uniform over plays, every exchange multiset, and pass together.
    """

    def __init__(self, seed: int = 0, mode: str = "plays") -> None:
        if mode not in ("plays", "uniform"):
            raise ValueError(mode)
        self.rng = random.Random(seed)
        self.mode = mode

    def choose(self, view: PublicView) -> Move:
        plays = generate_plays(view.board, view.rack, view.lexicon)
        exchanges = generate_exchanges(view.rack, view.bag_count)
        if self.mode == "uniform":
            options: list[Move] = list(plays)
            options.extend(exchanges)
            options.append(pass_move())
            return options[self.rng.randrange(len(options))]
        if plays:
            return plays[self.rng.randrange(len(plays))]
        if exchanges:
            return exchanges[self.rng.randrange(len(exchanges))]
        return pass_move()


class GreedyAgent:
    """Maximum immediate score. Ties break toward the higher leave value."""

    def choose(self, view: PublicView) -> Move:
        plays = generate_plays(view.board, view.rack, view.lexicon)
        if not plays:
            return _fallback_exchange(view)
        return max(
            plays,
            key=lambda move: (
                move.score,
                leave_value(remaining_letters(view.rack, move.placements)),
                tie_key(move),
            ),
        )


class HeuristicAgent:
    """Score plus placeholder leave value, minus a penalty for opening a triple-word square."""

    def choose(self, view: PublicView) -> Move:
        plays = generate_plays(view.board, view.rack, view.lexicon)
        if not plays:
            return _fallback_exchange(view)
        return max(
            plays,
            key=lambda move: (equity(view.board, view.rack, move), move.score, tie_key(move)),
        )


class SearchAgent:
    """Two-ply sample: opponent rack drawn from the unseen multiset, then their greedy reply.

    The true opponent rack is not an input. Trials that share an unseen multiset and a
    seed see the same samples, whether those tiles sit in the bag or on the hidden rack.
    """

    def __init__(self, seed: int = 0, candidates: int = 6, trials: int = 4) -> None:
        self.rng = random.Random(seed)
        self.candidates = candidates
        self.trials = trials

    def choose(self, view: PublicView) -> Move:
        plays = generate_plays(view.board, view.rack, view.lexicon)
        if not plays:
            return _fallback_exchange(view)
        ranked = sorted(
            plays,
            key=lambda move: (equity(view.board, view.rack, move), move.score, tie_key(move)),
            reverse=True,
        )[: self.candidates]
        best = ranked[0]
        best_value = -10**18
        for move in ranked:
            total = 0.0
            for _ in range(self.trials):
                sampled = _sample_tiles(view.unseen, view.opponent_rack_size, self.rng)
                after = view.board.copy()
                for placement in move.placements:
                    after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
                replies = generate_plays(after, sampled, view.lexicon)
                reply_score = max((item.score for item in replies), default=0)
                leave = leave_value(remaining_letters(view.rack, move.placements))
                total += move.score - reply_score + leave
            mean = total / self.trials
            if mean > best_value:
                best_value = mean
                best = move
        return best


def make_agent(name: str, seed: int = 0, candidates: int = 6, trials: int = 4):
    if name == "random":
        return RandomAgent(seed, mode="plays")
    if name == "uniform":
        return RandomAgent(seed, mode="uniform")
    if name == "greedy":
        return GreedyAgent()
    if name == "heuristic":
        return HeuristicAgent()
    if name == "search":
        return SearchAgent(seed=seed, candidates=candidates, trials=trials)
    raise ValueError(f"unknown agent {name}")


def _fallback_exchange(view: PublicView) -> Move:
    if view.bag_count < EXCHANGE_MIN_BAG or not view.rack:
        return pass_move()
    ranked = sorted(view.rack, key=lambda tile: (tile_leave(tile), tile.token()))
    chosen = [tile for tile in ranked if tile_leave(tile) < 0.5]
    if not chosen:
        chosen = [ranked[0]]
    letters = tuple(sorted("?" if tile.is_blank else tile.letter for tile in chosen))
    legal = {move.exchange for move in generate_exchanges(view.rack, view.bag_count)}
    if letters not in legal:
        return pass_move()
    return Move(kind="exchange", exchange=letters)


def _sample_tiles(unseen: dict, size: int, rng: random.Random) -> list[Tile]:
    pool: list[str] = []
    for letter, count in unseen.items():
        pool.extend([letter] * count)
    rng.shuffle(pool)
    chosen = pool[:size]
    tiles: list[Tile] = []
    for letter in chosen:
        if letter == "?":
            tiles.append(Tile("?", True))
        else:
            tiles.append(Tile(letter, False))
    return tiles

