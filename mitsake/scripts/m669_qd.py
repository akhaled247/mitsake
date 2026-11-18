"""Deterministic safe-grammar GP and MAP-Elites treatment for M669."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
DATA = EXP / "M-669_data"
FREEZE = EXP / "M-669_program_source_freeze.json"
PROGRAMS = ("move_score", "score_diff_after_move", "leave_value",
            "leave_tile_points", "leave_count", "vowel_consonant_imbalance",
            "board_occupancy", "opened_triple_word_count",
            "opponent_rack_points", "equity", 1.0)
OPS = ("add", "sub", "mul", "div", "min", "max", "abs", "neg")
MAX_NODES = 31
MAX_DEPTH = 6


def digest_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def verify_source_freeze():
    freeze = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
    for relative, expected in freeze["source_sha256"].items():
        if digest_bytes((ROOT / relative).read_bytes()) != expected:
            raise RuntimeError(f"M669 frozen source changed: {relative}")


def canonical(program) -> str:
    return json.dumps(program, separators=(",", ":"), sort_keys=False)


def node_count(program) -> int:
    if not isinstance(program, list):
        return 1
    return 1 + sum(node_count(x) for x in program[1:])


def tree_depth(program) -> int:
    if not isinstance(program, list):
        return 1
    return 1 + max(tree_depth(x) for x in program[1:])


def random_tree(rng: random.Random, depth: int = 0):
    if depth >= 3 or rng.random() < 0.36:
        return rng.choice(PROGRAMS)
    op = rng.choice(OPS)
    arity = 1 if op in ("abs", "neg") else 2
    return [op, *(random_tree(rng, depth + 1) for _ in range(arity))]


def evaluate(program, features: dict[str, float]) -> float:
    if isinstance(program, str):
        return float(features[program])
    if isinstance(program, (int, float)):
        return float(program)
    op = program[0]
    if op == "abs":
        value = abs(evaluate(program[1], features))
    elif op == "neg":
        value = -evaluate(program[1], features)
    else:
        left = evaluate(program[1], features)
        right = evaluate(program[2], features)
        if op == "add":
            value = left + right
        elif op == "sub":
            value = left - right
        elif op == "mul":
            value = left * right
        elif op == "div":
            value = left / right if abs(right) > 1e-9 else left
        elif op == "min":
            value = min(left, right)
        elif op == "max":
            value = max(left, right)
        else:
            raise ValueError(op)
    return max(-1e6, min(1e6, value)) if math.isfinite(value) else 0.0


def replace_at(program, path: tuple[int, ...], subtree):
    if not path:
        return subtree
    clone = list(program)
    clone[path[0] + 1] = replace_at(clone[path[0] + 1], path[1:], subtree)
    return clone


def paths(program, prefix=()):
    out = [prefix]
    if isinstance(program, list):
        for index, child in enumerate(program[1:]):
            out.extend(paths(child, prefix + (index,)))
    return out


def get_at(program, path):
    node = program
    for index in path:
        node = node[index + 1]
    return node


def bounded(program) -> bool:
    return node_count(program) <= MAX_NODES and tree_depth(program) <= MAX_DEPTH


def mutate(program, rng):
    for _ in range(30):
        path = rng.choice(paths(program))
        candidate = replace_at(program, path, random_tree(rng))
        if bounded(candidate):
            return candidate
    return random_tree(rng)


def crossover(left, right, rng):
    left_path = rng.choice(paths(left))
    right_path = rng.choice(paths(right))
    candidate = replace_at(left, left_path, get_at(right, right_path))
    return candidate if bounded(candidate) else mutate(left, rng)


def structural_mutation(program, rng):
    path = rng.choice(paths(program))
    current = get_at(program, path)
    if isinstance(current, list):
        replacement = rng.choice(PROGRAMS)
    else:
        replacement = random_tree(rng, 1)
    candidate = replace_at(program, path, replacement)
    return candidate if bounded(candidate) else mutate(program, rng)


def regret(program, positions):
    total = 0.0
    for position in positions:
        actions = position["actions"]
        chosen = max(
            range(len(actions)),
            key=lambda index: (evaluate(program, actions[index]["features"]), -index),
        )
        total += position["best_value"] - actions[chosen]["exact_value"]
    return total / max(1, len(positions))


def descriptor(program, positions):
    pred, score, leave = [], [], []
    for position in positions:
        for action in position["actions"]:
            features = action["features"]
            pred.append(evaluate(program, features))
            score.append(features["move_score"])
            leave.append(features["leave_value"])

    def correlation(left, right):
        n = len(left)
        if n < 2:
            return 0.0
        ml, mr = sum(left) / n, sum(right) / n
        vl = sum((x - ml) ** 2 for x in left)
        vr = sum((x - mr) ** 2 for x in right)
        if vl <= 1e-18 or vr <= 1e-18:
            return 0.0
        return sum((x - ml) * (y - mr) for x, y in zip(left, right)) / math.sqrt(vl * vr)

    def bin_value(value):
        return 0 if value < -0.15 else 2 if value > 0.15 else 1

    return (bin_value(correlation(pred, score)), bin_value(correlation(pred, leave)))


def candidate(program, positions):
    return {
        "program": program,
        "id": digest_bytes(canonical(program).encode()),
        "fitness": regret(program, positions),
        "descriptor": descriptor(program, positions),
        "nodes": node_count(program),
    }


def offspring(parent, second, rng):
    choice = rng.random()
    if choice < 0.70:
        return mutate(parent["program"], rng), "subtree_mutation", [parent["id"]]
    if choice < 0.90:
        return crossover(parent["program"], second["program"], rng), "subtree_crossover", [parent["id"], second["id"]]
    return structural_mutation(parent["program"], rng), "structural_mutation", [parent["id"]]


def evolve_arm(positions, seed, qd: bool, deadline: float):
    rng = random.Random(seed)
    evaluated = {}
    archive = {}
    global_best = None

    def add(program, operator="shared_initial_population", parent_ids=None):
        nonlocal global_best
        key = canonical(program)
        if key in evaluated:
            return False
        item = candidate(program, positions)
        item["operator"] = operator
        item["parent_ids"] = list(parent_ids or [])
        evaluated[key] = item
        if global_best is None or (item["fitness"], item["nodes"], item["id"]) < (
            global_best["fitness"], global_best["nodes"], global_best["id"]
        ):
            global_best = item
        cell = item["descriptor"]
        incumbent = archive.get(cell)
        if incumbent is None or (item["fitness"], item["nodes"], item["id"]) < (
            incumbent["fitness"], incumbent["nodes"], incumbent["id"]
        ):
            archive[cell] = item
        return True

    common_rng = random.Random(6695000)
    initial = [random_tree(common_rng) for _ in range(64)]
    for program in initial:
        add(program)

    while len(evaluated) < 2048:
        if time.monotonic() >= deadline:
            raise TimeoutError("M669 total evolution exceeded 1800 seconds")
        if qd and archive:
            elites = list(archive.values())
            first = rng.choice(elites)
            second = rng.choice(elites)
        else:
            ranked = sorted(evaluated.values(), key=lambda x: (x["fitness"], x["nodes"], x["id"]))
            tournament = ranked[: min(32, len(ranked))]
            first = rng.choice(tournament)
            second = rng.choice(tournament)
        child, operator, parent_ids = offspring(first, second, rng)
        if not bounded(child):
            continue
        add(child, operator, parent_ids)
        if len(evaluated) % 256 == 0:
            print(
                f"M669 {'QD' if qd else 'single-objective'} progress: "
                f"{len(evaluated)}/2048 programs; cells={len(archive)}",
                flush=True,
            )
    winner = min(archive.values(), key=lambda x: (x["fitness"], x["nodes"], x["id"])) if qd else global_best
    return winner, archive, len(evaluated)


def evolve():
    verify_source_freeze()
    positions_path = DATA / "development_labels.json"
    manifest_path = DATA / "collection_manifest.json"
    positions = json.loads(positions_path.read_text(encoding="utf-8"))
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if len(positions) < 25:
        raise RuntimeError("M669 development feasibility floor failed")
    started = time.monotonic()
    deadline = started + 1800
    qd, archive, qd_count = evolve_arm(positions, 6695001, True, deadline)
    control, _, control_count = evolve_arm(positions, 6695002, False, deadline)
    elapsed = time.monotonic() - started
    if elapsed > 1800:
        raise TimeoutError("M669 evolution exceeded 1800 seconds")
    frozen = {
        "experiment": "M669",
        "development_labels_sha256": digest_bytes(positions_path.read_bytes()),
        "collection_manifest_sha256": digest_bytes(manifest_path.read_bytes()),
        "development_games": len(positions),
        "qd_programs_evaluated": qd_count,
        "control_programs_evaluated": control_count,
        "qd_winner": qd,
        "single_objective_winner": control,
        "qd_archive": [
            {
                "descriptor": list(cell),
                "id": item["id"],
                "fitness": item["fitness"],
                "nodes": item["nodes"],
                "program": item["program"],
                "operator": item["operator"],
                "parent_ids": item["parent_ids"],
            }
            for cell, item in sorted(archive.items())
        ],
        "qd_occupied_cells": len(archive),
        "runtime_seconds": elapsed,
        "program_grammar": {"terminals": list(PROGRAMS), "operators": list(OPS)},
    }
    data = json.dumps(frozen, sort_keys=True, separators=(",", ":")).encode()
    frozen["program_freeze_sha256"] = digest_bytes(data)
    out_path = DATA / "program_freeze.json"
    out_path.write_text(json.dumps(frozen, sort_keys=True, indent=2), encoding="utf-8")
    print(json.dumps({
        "qd_development_regret": qd["fitness"],
        "single_objective_development_regret": control["fitness"],
        "qd_cells": len(archive),
        "runtime_seconds": elapsed,
        "program_freeze_sha256": digest_bytes(out_path.read_bytes()),
    }, indent=2))


def score():
    verify_source_freeze()
    freeze_path = DATA / "program_freeze.json"
    heldout_path = DATA / "heldout_labels.json"
    if not freeze_path.is_file() or not heldout_path.is_file():
        raise RuntimeError("program freeze and held-out labels are both required")
    freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    positions = json.loads(heldout_path.read_text(encoding="utf-8"))
    programs = {
        "qd": freeze["qd_winner"]["program"],
        "single_objective": freeze["single_objective_winner"]["program"],
    }
    per_game = {name: [] for name in (*programs, "static_equity")}
    for position in positions:
        exact_best = position["best_value"]
        selected = {}
        for name, program in programs.items():
            action_index = max(
                range(len(position["actions"])),
                key=lambda index: (evaluate(program, position["actions"][index]["features"]), -index),
            )
            selected[name] = exact_best - position["actions"][action_index]["exact_value"]
        equity_index = max(
            range(len(position["actions"])),
            key=lambda index: (position["actions"][index]["features"]["equity"], -index),
        )
        selected["static_equity"] = exact_best - position["actions"][equity_index]["exact_value"]
        for name in per_game:
            per_game[name].append(selected[name])
    rng = np.random.Generator(np.random.PCG64(6695001))
    metrics = {}
    for name, values in per_game.items():
        metrics[name] = {"mean_regret": sum(values) / max(1, len(values)), "per_game": values}
    comparisons = {}
    for candidate_name in ("qd", "single_objective"):
        differences = [
            per_game["static_equity"][i] - per_game[candidate_name][i]
            for i in range(len(positions))
        ]
        bootstrap = []
        for _ in range(10_000):
            indices = rng.integers(0, len(differences), size=len(differences))
            bootstrap.append(sum(differences[int(index)] for index in indices) / len(differences))
        bootstrap.sort()
        comparisons[candidate_name] = {
            "equity_minus_candidate_regret": sum(differences) / len(differences),
            "ci95": [bootstrap[249], bootstrap[9749]],
        }
    result = {
        "experiment": "M669",
        "heldout_labels_sha256": digest_bytes(heldout_path.read_bytes()),
        "program_freeze_sha256": digest_bytes(freeze_path.read_bytes()),
        "heldout_games": len(positions),
        "metrics": metrics,
        "improvement_vs_static_equity": comparisons,
        "qd_minus_control_regret": metrics["single_objective"]["mean_regret"] - metrics["qd"]["mean_regret"],
        "qd_occupied_cells": freeze["qd_occupied_cells"],
    }
    out_path = DATA / "heldout_results.json"
    out_path.write_text(json.dumps(result, sort_keys=True, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("evolve", "score"))
    args = parser.parse_args()
    evolve() if args.command == "evolve" else score()


if __name__ == "__main__":
    main()
