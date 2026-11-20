"""Seedless deterministic public-root construction for M741."""
from __future__ import annotations

from math import comb
from typing import Any

from .agents import GreedyAgent
from .game import Game
from .m675_information_set import enumerate_hidden_worlds
from .moves import generate_plays
from .tiles import RACK_SIZE, make_bag


def _tile_token(tile) -> str:
    return tile.token()


class _DeterministicDeckOps:
    """Only provide Game's exchange permutation; never draws random numbers."""

    @staticmethod
    def shuffle(values) -> None:
        values.reverse()


def _public_root(game: Game, legal_play_count: int) -> dict[str, Any]:
    player = game.turn
    view = game.public_view(player)
    worlds = enumerate_hidden_worlds(
        view.unseen,
        opponent_rack_size=view.opponent_rack_size,
        bag_count=view.bag_count,
    )
    physical_support = comb(sum(view.unseen.values()), view.opponent_rack_size)
    from fractions import Fraction

    if sum((world.probability for world in worlds), Fraction()) != 1:
        raise AssertionError("exact hidden-world prior does not normalize")
    return {
        "player": player,
        "board": [
            [None if tile is None else _tile_token(tile) for tile in row]
            for row in view.board.grid
        ],
        "rack": sorted(_tile_token(tile) for tile in view.rack),
        "unseen": dict(sorted((str(k), int(v)) for k, v in view.unseen.items() if v)),
        "opponent_rack_size": view.opponent_rack_size,
        "bag_count": view.bag_count,
        "scores": list(view.scores),
        "consecutive_zeros": view.consecutive_zeros,
        "legal_play_count": legal_play_count,
        "physical_hidden_world_count": physical_support,
        "multiset_hidden_world_count": len(worlds),
        "public_history": [dict(event) for event in game.history],
    }


def seedless_public_roots(lexicon, *, max_turns: int = 300) -> dict[str, Any]:
    """Play one fixed canonical-deck greedy game and capture first eligible roots.

    Root inclusion depends only on public eligibility and chronological order;
    no action values, hidden rack identities, or bag order are persisted.
    """
    if max_turns < 1:
        raise ValueError("max_turns must be positive")
    quotas = {1: 2, 2: 2, 3: 2}
    roots: list[dict[str, Any]] = []
    seen: set[tuple] = set()
    agent = GreedyAgent()
    turns_processed = 0
    for trajectory, offset in enumerate((0, 17, 34, 51, 68, 85), start=1):
        game = Game(lexicon)
        game.rng = _DeterministicDeckOps()
        deck = make_bag()
        game.bag = deck[offset:] + deck[:offset]
        game.racks[0] = game._draw(RACK_SIZE)
        game.racks[1] = game._draw(RACK_SIZE)
        game.assert_tile_invariant()

        turns = 0
        while not game.over and turns < max_turns and len(roots) < 6:
            game.assert_tile_invariant()
            view = game.public_view(game.turn)
            if view.bag_count in quotas and quotas[view.bag_count] > 0:
                legal = generate_plays(view.board, view.rack, lexicon)
                physical_support = comb(sum(view.unseen.values()), view.opponent_rack_size)
                if len(legal) >= 3 and physical_support >= 8:
                    row = _public_root(game, len(legal))
                    key = (
                        tuple(tuple(line) for line in row["board"]),
                        tuple(row["scores"]),
                        row["player"],
                        tuple(row["rack"]),
                        row["bag_count"],
                        tuple(
                            (
                                event["player"], event["notation"], event["score"],
                                tuple(event["scores"]), event["end"],
                            )
                            for event in row["public_history"]
                        ),
                    )
                    if key not in seen:
                        seen.add(key)
                        row["fixture_id"] = f"bag{view.bag_count}-trajectory{trajectory}-turn{turns:03d}"
                        row["trajectory"] = trajectory
                        roots.append(row)
                        quotas[view.bag_count] -= 1
                        if len(roots) == 6:
                            break
            move = agent.choose(view)
            game.apply(move)
            turns += 1
        turns_processed += turns

    bag_strata = sorted({int(row["bag_count"]) for row in roots})
    success = len(roots) == 6 and len(bag_strata) >= 2 and all(
        sum(row["bag_count"] == bag for row in roots) == 2 for bag in (1, 2, 3)
    )
    return {
        "experiment": "M741",
        "construction": "six fixed canonical-deck rotations; deterministic GreedyAgent; exchange reverses deck; no random seed/RNG",
        "status": "PASS_FIXTURE_GATE" if success else "FAIL_FIXTURE_INFEASIBLE",
        "turns_processed": turns_processed,
        "max_turns": max_turns,
        "bag_stratum_quota": {str(key): 2 for key in (1, 2, 3)},
        "roots_captured": len(roots),
        "bag_strata_captured": bag_strata,
        "roots": roots if success else [],
        "no_value_evaluations": True,
        "opponent_hidden_racks_persisted": False,
        "replacement_seed": False,
    }
