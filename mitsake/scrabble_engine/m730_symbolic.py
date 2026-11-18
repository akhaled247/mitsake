"""Bounded symbolic ranker and quality-diversity search for M730."""
from __future__ import annotations

import hashlib
import json
import math
import random
from dataclasses import dataclass

from .board import PREMIUMS
from .evaluate import equity, leave_value, remaining_letters
from .tiles import LETTER_VALUES

TERMINALS = (
    "equity", "move_score", "leave_value", "leave_tile_points", "leave_count",
    "vowel_consonant_imbalance", "bag_count", "board_tile_count",
    "score_difference_after_move", "legal_count", "opened_triple_word_count",
    "exposed_premium_count", "placements_count", 1.0,
)
OPERATORS = ("add", "sub", "mul", "div", "min", "max", "abs", "neg")
MAX_NODES = 31
MAX_DEPTH = 6
PROGRAM_BUDGET = 2048
INIT_PROGRAMS = 64


def canonical(program) -> str:
    return json.dumps(program, separators=(",", ":"), sort_keys=False)


def program_id(program) -> str:
    return hashlib.sha256(canonical(program).encode("utf-8")).hexdigest()


def node_count(program) -> int:
    return 1 if not isinstance(program, list) else 1 + sum(node_count(child) for child in program[1:])


def tree_depth(program) -> int:
    return 1 if not isinstance(program, list) else 1 + max(tree_depth(child) for child in program[1:])


def valid(program) -> bool:
    if isinstance(program, str):
        return program in TERMINALS
    if isinstance(program, (int, float)):
        return math.isfinite(float(program)) and float(program) == 1.0
    if not isinstance(program, list) or not program or program[0] not in OPERATORS:
        return False
    arity = 1 if program[0] in ("abs", "neg") else 2
    well_formed = len(program) == arity + 1 and all(valid(child) for child in program[1:])
    return well_formed and node_count(program) <= MAX_NODES and tree_depth(program) <= MAX_DEPTH


def evaluate(program, features: dict[str, float]) -> float:
    if isinstance(program, str):
        value = float(features[program])
    elif isinstance(program, (int, float)):
        value = float(program)
    else:
        op = program[0]
        left = evaluate(program[1], features)
        if op == "abs":
            value = abs(left)
        elif op == "neg":
            value = -left
        else:
            right = evaluate(program[2], features)
            if op == "add":
                value = left + right
            elif op == "sub":
                value = left - right
            elif op == "mul":
                value = left * right
            elif op == "div":
                value = left / right if abs(right) >= 1e-9 else left
            elif op == "min":
                value = min(left, right)
            elif op == "max":
                value = max(left, right)
            else:
                raise ValueError(op)
    if not math.isfinite(value):
        return 0.0
    return max(-1e6, min(1e6, value))


def choose(program, action_features: list[dict[str, float]]) -> int:
    if not action_features:
        raise ValueError("empty action support")
    return max(range(len(action_features)), key=lambda i: (evaluate(program, action_features[i]), -i))


def action_feature_rows(view, actions) -> list[dict[str, float]]:
    """Extract the frozen, bounded feature map for a root's fixed action support."""
    board_tiles = [(r, c) for r in range(15) for c in range(15) if view.board.grid[r][c] is not None]
    score_difference = float(view.scores[view.player] - view.scores[1 - view.player])
    rows = []
    for move in actions:
        leave = remaining_letters(view.rack, move.placements)
        placements = {(p.row, p.col) for p in move.placements}
        exposed = set()
        for r, c in placements:
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                rr, cc = r + dr, c + dc
                if (0 <= rr < 15 and 0 <= cc < 15 and PREMIUMS[rr][cc]
                        and view.board.grid[rr][cc] is None and (rr, cc) not in placements):
                    exposed.add((rr, cc))
        opened_tw = sum(
            1 for r, c in exposed if PREMIUMS[r][c] == "TW"
        )
        vowels = sum(1 for tile in leave if tile in "AEIOU")
        consonants = sum(1 for tile in leave if tile in "BCDFGHJKLMNPQRSTVWXYZ")
        points = sum(LETTER_VALUES[tile] for tile in leave if tile != "?")
        rows.append({
            "equity": float(equity(view.board, view.rack, move, lexicon_name=view.lexicon.name)) / 100.0,
            "move_score": float(move.score) / 100.0,
            "leave_value": float(leave_value(leave, lexicon_name=view.lexicon.name)) / 100.0,
            "leave_tile_points": float(points) / 30.0,
            "leave_count": float(len(leave)) / 7.0,
            "vowel_consonant_imbalance": float(vowels - consonants) / 7.0,
            "bag_count": float(view.bag_count) / 80.0,
            "board_tile_count": float(len(board_tiles)) / 100.0,
            "score_difference_after_move": (score_difference + float(move.score)) / 500.0,
            "legal_count": float(len(actions)) / 225.0,
            "opened_triple_word_count": float(opened_tw) / 8.0,
            "exposed_premium_count": float(len(exposed)) / 20.0,
            "placements_count": float(len(move.placements)) / 7.0,
        })
    return rows


def regret(program, roots: list[dict]) -> float:
    if not roots:
        raise ValueError("empty root set")
    losses = []
    for root in roots:
        actions = root["actions"]
        index = choose(program, [row["features"] for row in actions])
        best = max(float(row["value"]) for row in actions)
        losses.append(best - float(actions[index]["value"]))
    return sum(losses) / len(losses)


def descriptor(program, roots: list[dict]) -> tuple[int, int]:
    by_phase = {"high": [], "low": []}
    for root in roots:
        actions = root["actions"]
        index = choose(program, [row["features"] for row in actions])
        best_equity = max(float(row["features"]["equity"]) for row in actions)
        chosen_equity = float(actions[index]["features"]["equity"])
        by_phase["high" if root["bag_count"] >= 20 else "low"].append(best_equity - chosen_equity)
    cells = []
    for name in ("high", "low"):
        values = by_phase[name]
        mean_loss = sum(values) / len(values) if values else 0.0
        cells.append(0 if mean_loss > 0.25 else 1 if mean_loss > 0.0 else 2)
    return tuple(cells)


def _random_tree(rng: random.Random, depth: int = 0):
    if depth >= 3 or rng.random() < 0.36:
        return rng.choice(TERMINALS)
    op = rng.choice(OPERATORS)
    arity = 1 if op in ("abs", "neg") else 2
    return [op, *(_random_tree(rng, depth + 1) for _ in range(arity))]


def _paths(program, prefix=()):
    found = [prefix]
    if isinstance(program, list):
        for index, child in enumerate(program[1:]):
            found.extend(_paths(child, prefix + (index,)))
    return found


def _get(program, path):
    for index in path:
        program = program[index + 1]
    return program


def _replace(program, path, subtree):
    if not path:
        return subtree
    clone = list(program)
    clone[path[0] + 1] = _replace(clone[path[0] + 1], path[1:], subtree)
    return clone


def _mutate(program, rng):
    for _ in range(30):
        candidate = _replace(program, rng.choice(_paths(program)), _random_tree(rng))
        if node_count(candidate) <= MAX_NODES and tree_depth(candidate) <= MAX_DEPTH:
            return candidate
    return _random_tree(rng)


def _crossover(left, right, rng):
    candidate = _replace(left, rng.choice(_paths(left)), _get(right, rng.choice(_paths(right))))
    return candidate if node_count(candidate) <= MAX_NODES and tree_depth(candidate) <= MAX_DEPTH else _mutate(left, rng)


@dataclass(frozen=True)
class EvolutionResult:
    method: str
    winner: dict
    archive: tuple[dict, ...]
    evaluated: int


def evolve(roots: list[dict], *, method: str, seed: int) -> EvolutionResult:
    if method not in ("qd", "scalar") or not roots:
        raise ValueError("invalid method or empty roots")
    rng = random.Random(seed)
    initial_rng = random.Random(7300000)
    programs = [_random_tree(initial_rng) for _ in range(INIT_PROGRAMS)]
    seen: set[str] = set()
    archive: dict[tuple[int, int], dict] = {}
    population: list[dict] = []

    def add(program, parent_ids=(), operator="initial"):
        key = canonical(program)
        if key in seen or not valid(program):
            return None
        seen.add(key)
        item = {"program": program, "id": program_id(program), "regret": regret(program, roots),
                "descriptor": list(descriptor(program, roots)), "nodes": node_count(program),
                "parent_ids": list(parent_ids), "operator": operator}
        if method == "qd":
            cell = tuple(item["descriptor"])
            old = archive.get(cell)
            if old is None or (item["regret"], item["nodes"], item["id"]) < (old["regret"], old["nodes"], old["id"]):
                archive[cell] = item
        else:
            population.append(item)
        return item

    for program in programs:
        add(program)
    while len(seen) < PROGRAM_BUDGET:
        if method == "qd":
            first_pool = second_pool = list(archive.values())
        else:
            ranked = sorted(population, key=lambda x: (x["regret"], x["nodes"], x["id"]))
            first_pool = second_pool = ranked[:min(32, len(ranked))]
        if not first_pool:
            break
        parent = rng.choice(first_pool)
        p = rng.random()
        if p < 0.70:
            child, op, parents = _mutate(parent["program"], rng), "subtree_mutation", [parent["id"]]
        elif p < 0.90:
            other = rng.choice(second_pool)
            child, op, parents = _crossover(parent["program"], other["program"], rng), "subtree_crossover", [parent["id"], other["id"]]
        else:
            child, op, parents = _random_tree(rng), "structural_mutation", [parent["id"]]
        add(child, parents, op)
    candidates = list(archive.values()) if method == "qd" else population
    if not candidates:
        raise RuntimeError("evolution produced no valid program")
    winner = min(candidates, key=lambda x: (x["regret"], x["nodes"], x["id"]))
    return EvolutionResult(method, winner, tuple(sorted(archive.values(), key=lambda x: x["descriptor"])), len(seen))
