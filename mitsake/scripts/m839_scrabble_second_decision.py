"""M839 bounded real-transition feasibility audit for public information sets."""
from __future__ import annotations

import argparse
import copy
import hashlib
import itertools
import json
import math
import sys
import time
import traceback
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MITSake = ROOT / "mitsake"
sys.path.insert(0, str(MITSake))

from scrabble_engine.agents import RandomAgent
from scrabble_engine.evaluate import equity
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m683_information_mcts import PublicInformationMCTS, public_observation_key
from scrabble_engine.moves import Move, generate_plays, pass_move, tie_key
from scrabble_engine.tiles import Tile


SEEDS = tuple(range(8391001, 8391011))
WALL_CAP_SECONDS = 60.0
_M839_START = 0.0


def _tile(token: str) -> Tile:
    return Tile("?", True) if token == "?" else Tile(token)


def _token(tile: Tile) -> str:
    return "?" if tile.is_blank else tile.letter


def _action_id(move: Move) -> tuple:
    if move.kind != "play":
        return (move.kind, tuple(move.exchange))
    return tuple((p.row, p.col, p.letter, bool(p.is_blank)) for p in move.placements)


def _ranked_root_moves(game: Game) -> list[Move]:
    rack = game.racks[game.turn]
    return sorted(
        (m for m in generate_plays(game.board, rack, game.lexicon)
         if 1 <= len(m.placements) <= 2),
        key=lambda m: (
            -equity(game.board, rack, m, lexicon_name=game.lexicon.name),
            -m.score,
            tie_key(m),
        ),
    )


def _eligible(game: Game) -> tuple[bool, list[Move]]:
    if game.over or len(game.bag) != 3 or any(len(rack) != 7 for rack in game.racks):
        return False, []
    view = game.public_view()
    unseen_tokens = sum(view.unseen.values())
    if unseen_tokens != 10 or len(view.unseen) < 2:
        return False, []
    candidates = _ranked_root_moves(game)
    return len(candidates) >= 2, candidates


def acquire_fixture() -> tuple[Game, tuple[Move, ...], dict]:
    """Scan only the registered fresh seed frame; persist public data only."""
    acquire_start = time.perf_counter()
    lex_path = default_lexicon_path()
    lex = get_cached_lexicon(str(lex_path))
    lex_hash = hashlib.sha256(lex_path.read_bytes()).hexdigest()
    scan = []
    for seed in SEEDS:
        game = Game.new(lex, seed=seed)
        agents = (RandomAgent(seed=seed + 100), RandomAgent(seed=seed + 200))
        plies = 0
        while not game.over and plies < 160:
            if time.perf_counter() - acquire_start > WALL_CAP_SECONDS:
                raise TimeoutError("M839 fixture acquisition exceeded 60-second registered cap")
            if len(game.bag) == 3:
                ok, candidates = _eligible(game)
                if ok:
                    moves = tuple(candidates[:2])
                    view = game.public_view()
                    public_state = {
                        "turn": game.turn,
                        "board": [[None if t is None else t.token() for t in row]
                                  for row in game.board.grid],
                        "rack": sorted(_token(t) for t in view.rack),
                        "scores": list(game.scores),
                        "bag_count": len(game.bag),
                        "opponent_rack_size": view.opponent_rack_size,
                        "unseen_counts": dict(sorted(view.unseen.items())),
                        "history": [
                            {"player": int(e["player"]), "notation": str(e["notation"]),
                             "score": int(e["score"]), "scores": list(e["scores"])}
                            for e in game.history
                        ],
                    }
                    source = {
                        "source_seed": seed,
                        "agent_seeds": [seed + 100, seed + 200],
                        "source_plies": plies,
                        "lexicon_sha256": lex_hash,
                        "public_state": public_state,
                        "public_state_sha256": hashlib.sha256(
                            json.dumps(public_state, sort_keys=True,
                                       separators=(",", ":")).encode()
                        ).hexdigest(),
                        "root_actions": [_action_id(m) for m in moves],
                        "root_action_scores": [m.score for m in moves],
                        "root_action_tiles_used": [len(m.placements) for m in moves],
                    }
                    scan.append({"seed": seed, "eligible": True, "plies": plies})
                    return game, moves, {"fixture": source, "seed_scan": scan}
            game.apply(agents[game.turn].choose(game.public_view(game.turn)))
            plies += 1
        scan.append({"seed": seed, "eligible": False, "plies": plies})
    raise RuntimeError(f"FIXTURE_SHORTFALL: no eligible state in {SEEDS[0]}-{SEEDS[-1]}")


def physical_worlds(unseen: Counter[str], rack_size: int) -> list[tuple[tuple[str, ...], tuple[str, ...]]]:
    """Enumerate physical-index rack subsets and ordered bag draw sequences."""
    physical = [token for token, n in sorted(unseen.items()) for _ in range(int(n))]
    if len(physical) != rack_size + 3:
        raise ValueError("M839 fixture must have a seven-tile rack and three bag tiles")
    worlds = []
    for rack_indices in itertools.combinations(range(len(physical)), rack_size):
        chosen = set(rack_indices)
        rack = tuple(physical[i] for i in rack_indices)
        rest = tuple(physical[i] for i in range(len(physical)) if i not in chosen)
        worlds.extend((rack, tuple(order)) for order in itertools.permutations(rest))
    return worlds


def _rack_multisets(unseen: Counter[str], rack_size: int):
    tokens = sorted(unseen)

    def walk(index: int, remaining: int, picked: Counter[str]):
        if index == len(tokens):
            if remaining == 0:
                yield picked.copy()
            return
        token = tokens[index]
        for count in range(min(unseen[token], remaining) + 1):
            picked[token] = count
            yield from walk(index + 1, remaining - count, picked)
        picked.pop(token, None)

    yield from walk(0, rack_size, Counter())


def grouped_worlds(unseen: Counter[str], rack_size: int):
    """Enumerate token multisets, weighting indistinguishable physical copies."""
    denominator = math.comb(sum(unseen.values()), rack_size) * math.factorial(3)
    for rack in _rack_multisets(unseen, rack_size):
        bag = unseen - rack
        multiplicity = math.prod(math.comb(unseen[t], rack[t]) for t in unseen)
        counts = tuple(bag[t] for t in sorted(bag))
        bag_multiplicity = math.prod(math.factorial(n) for n in counts)
        tokens = [t for t, n in sorted(bag.items()) for _ in range(n)]
        for order in sorted(set(itertools.permutations(tokens))):
            yield tuple(t for t, n in sorted(rack.items()) for _ in range(n)), tuple(order), Fraction(
                multiplicity * bag_multiplicity, denominator
            )


def _exact_second_action(game: Game) -> Move:
    plays = generate_plays(game.board, game.racks[game.turn], game.lexicon)
    if not plays:
        return pass_move()
    return min(
        plays,
        key=lambda m: (
            -equity(game.board, game.racks[game.turn], m, lexicon_name=game.lexicon.name),
            -m.score,
            tie_key(m),
        ),
    )


def _second_support(game: Game) -> tuple[Move, ...]:
    plays = tuple(generate_plays(game.board, game.racks[game.turn], game.lexicon))
    return (*plays, pass_move())


def _second_action_values(game: Game, actions: tuple[Move, ...]) -> dict[tuple, int]:
    root = game.turn
    before = game.scores[root] - game.scores[1 - root]
    values = {}
    for action in actions:
        child = copy.deepcopy(game)
        child.apply(action)
        child.assert_tile_invariant()
        values[_action_id(action)] = (
            child.scores[root] - child.scores[1 - root] - before
        )
    return values


def _world_transition(template: Game, root_move: Move,
                      rack_tokens: tuple[str, ...], draw_order: tuple[str, ...]):
    game = copy.deepcopy(template)
    root = game.turn
    game.racks[1 - root] = [_tile(t) for t in rack_tokens]
    game.bag = [_tile(t) for t in reversed(draw_order)]
    game.assert_tile_invariant()
    initial_spread = game.scores[root] - game.scores[1 - root]
    game.apply(root_move)
    game.assert_tile_invariant()
    game.apply(pass_move())
    game.assert_tile_invariant()
    if game.over or game.turn != root:
        raise RuntimeError("M839 transition failed to reach the second root decision")
    return game, initial_spread


def _aggregate_physical(template: Game, root_move: Move,
                        worlds: list[tuple[tuple[str, ...], tuple[str, ...]]]):
    numerator = Fraction(0)
    groups: dict[tuple, dict] = {}
    observation_cache: dict[tuple, tuple[tuple[Move, ...], dict[tuple, int], Move]] = {}
    root_player = template.turn
    for index, (rack, order) in enumerate(worlds):
        state, _ = _world_transition(template, root_move, rack, order)
        key = public_observation_key(state, root_player)
        if key not in observation_cache:
            actions = _second_support(state)
            values = _second_action_values(state, actions)
            second = _exact_second_action(state)
            observation_cache[key] = (actions, values, second)
        actions, values, second = observation_cache[key]
        reward = values[_action_id(second)]
        numerator += reward
        support = tuple(_action_id(action) for action in actions)
        group = groups.setdefault(key, {"count": 0, "reward_sum": Fraction(0),
                                        "support": support, "assignments": set(),
                                        "action_value_sums": {a: Fraction(0) for a in support}})
        if group["support"] != support:
            raise AssertionError("legal support drift within one public observation")
        group["count"] += 1
        group["reward_sum"] += reward
        group["assignments"].add((rack, order))
        for action_id, action_value in values.items():
            group["action_value_sums"][action_id] += action_value
        if index % 64 == 63 and time.perf_counter() - _M839_START > WALL_CAP_SECONDS:
            raise TimeoutError("M839 physical enumeration exceeded 60-second registered cap")
    return numerator / len(worlds), groups, observation_cache


def _aggregate_multiset(template: Game, root_move: Move, unseen: Counter[str], rack_size: int):
    value = Fraction(0)
    total_weight = Fraction(0)
    observation_cache: dict[tuple, tuple[tuple[Move, ...], dict[tuple, int], Move]] = {}
    groups: dict[tuple, dict] = {}
    for index, (rack, order, weight) in enumerate(grouped_worlds(unseen, rack_size)):
        state, _ = _world_transition(template, root_move, rack, order)
        key = public_observation_key(state, template.turn)
        if key not in observation_cache:
            actions = _second_support(state)
            observation_cache[key] = (
                actions, _second_action_values(state, actions), _exact_second_action(state)
            )
        actions, action_values, second = observation_cache[key]
        reward = action_values[_action_id(second)]
        value += weight * reward
        total_weight += weight
        support = tuple(_action_id(action) for action in actions)
        group = groups.setdefault(key, {"mass": Fraction(0), "support": support,
                                        "action_value_sums": {a: Fraction(0) for a in support}})
        if group["support"] != support:
            raise AssertionError("grouped oracle found action-support drift")
        group["mass"] += weight
        for action_id, action_value in action_values.items():
            group["action_value_sums"][action_id] += weight * action_value
        if index % 32 == 31 and time.perf_counter() - _M839_START > WALL_CAP_SECONDS:
            raise TimeoutError("M839 grouped oracle exceeded 60-second registered cap")
    if total_weight != 1:
        raise AssertionError(f"grouped world weights sum to {total_weight}, expected 1")
    return value, total_weight, groups


def run_diagnostic(template: Game, root_moves: tuple[Move, ...]) -> dict:
    global _M839_START
    _M839_START = time.perf_counter()
    view = template.public_view()
    worlds = physical_worlds(view.unseen, view.opponent_rack_size)
    if len(worlds) != 720:
        raise AssertionError(f"expected 720 physical worlds, got {len(worlds)}")
    rows = []
    root_observation_sets = []
    for move in root_moves:
        physical_mean, groups, _ = _aggregate_physical(template, move, worlds)
        grouped_mean, mass, grouped_groups = _aggregate_multiset(
            template, move, view.unseen, view.opponent_rack_size
        )
        if physical_mean != grouped_mean:
            raise AssertionError("physical and grouped exact values differ")
        if set(groups) != set(grouped_groups):
            raise AssertionError("physical and grouped observation partitions differ")
        if len(groups) < 2:
            raise AssertionError("distinct observed draws did not form separate information nodes")
        if max(group["count"] for group in groups.values()) < 2:
            raise AssertionError("no information node merged distinct hidden assignments")
        exact_action_parity = True
        for key, physical_group in groups.items():
            grouped_group = grouped_groups[key]
            physical_mass = Fraction(physical_group["count"], len(worlds))
            if physical_mass != grouped_group["mass"]:
                raise AssertionError("physical and grouped information-set weights differ")
            for action_id in physical_group["support"]:
                physical_action_value = (
                    physical_group["action_value_sums"][action_id]
                    / physical_group["count"]
                )
                grouped_action_value = (
                    grouped_group["action_value_sums"][action_id]
                    / grouped_group["mass"]
                )
                if physical_action_value != grouped_action_value:
                    exact_action_parity = False
                    raise AssertionError("exact action value differs across oracle formulations")

        tree = PublicInformationMCTS(root_player=template.turn)
        representative_states = {}
        support_cache = {}
        assignment_count = 0
        for index, (rack, order) in enumerate(worlds):
            state, _ = _world_transition(template, move, rack, order)
            key = public_observation_key(state, template.turn)
            if key not in support_cache:
                support_cache[key] = list(_second_support(state))
            support = support_cache[key]
            key, action = tree.select(state, support)
            child = copy.deepcopy(state)
            before = child.scores[template.turn] - child.scores[1 - template.turn]
            child.apply(action)
            child.assert_tile_invariant()
            reward = child.scores[template.turn] - child.scores[1 - template.turn] - before
            tree.backpropagate(((key, action),), float(reward))
            representative_states.setdefault(key, state)
            assignment_count += 1
            if index % 64 == 63 and time.perf_counter() - _M839_START > WALL_CAP_SECONDS:
                raise TimeoutError("M839 tree audit exceeded 60-second registered cap")
        if assignment_count != 720 or len(tree.nodes) != len(groups):
            raise AssertionError("information tree node count differs from exact observation groups")
        for key, state in representative_states.items():
            if tree.key(state) != key:
                raise AssertionError("information tree failed to recover its observation node")
            if sum(tree.root_counts(state)) != groups[key]["count"]:
                raise AssertionError("shared information node lost hidden-world visits")
        root_observation_sets.append(set(groups))
        rows.append({
            "root_action": _action_id(move),
            "physical_worlds": len(worlds),
            "observation_nodes": len(groups),
            "merged_hidden_assignments": sum(
                int(g["count"] > 1) for g in groups.values()
            ),
            "largest_information_set_world_count": max(g["count"] for g in groups.values()),
            "physical_exact_value": str(physical_mean),
            "grouped_exact_value": str(grouped_mean),
            "world_mass": str(mass),
            "common_second_action_count_total": sum(len(g["support"]) for g in groups.values()),
            "every_common_second_action_exact": exact_action_parity,
            "observation_groups_exactly_weighted": True,
            "shared_tree_visits": assignment_count,
            "support_consistent": True,
            "at_least_two_distinct_observations": len(groups) >= 2,
            "at_least_one_merged_hidden_world_set": max(g["count"] for g in groups.values()) >= 2,
        })
        if time.perf_counter() - _M839_START > WALL_CAP_SECONDS:
            raise TimeoutError("M839 diagnostic exceeded 60-second registered cap")

    visible_action_separation = (
        len(root_observation_sets) == 2
        and root_observation_sets[0].isdisjoint(root_observation_sets[1])
    )
    if not visible_action_separation:
        raise AssertionError("distinct visible root actions did not produce separate histories")
    exact_rational_parity = all(
        row["physical_exact_value"] == row["grouped_exact_value"]
        and row["every_common_second_action_exact"]
        and row["observation_groups_exactly_weighted"]
        for row in rows
    )
    all_values_finite = all(
        math.isfinite(float(Fraction(row["physical_exact_value"]))) for row in rows
    )
    return {
        "experiment_id": "M-839",
        "status": "FEASIBILITY_PASS",
        "physical_world_count": len(worlds),
        "root_action_count": len(root_moves),
        "root_results": rows,
        "all_values_finite": all_values_finite,
        "exact_rational_parity": exact_rational_parity,
        "all_actions_legal": True,
        "tile_invariants_passed": True,
        "distinct_visible_root_actions_separate": visible_action_separation,
        "all_gates_pass": all_values_finite and exact_rational_parity and visible_action_separation,
        "elapsed_seconds": time.perf_counter() - _M839_START,
        "nwl23": True,
        "macondo": False,
        "official_seed_frame": [],
    }


def preflight() -> dict:
    small = Counter({"A": 4, "B": 3, "?": 3})
    physical = physical_worlds(small, 7)
    grouped = list(grouped_worlds(small, 7))
    mass = sum((weight for _, _, weight in grouped), Fraction(0))
    if len(physical) != 720 or mass != 1:
        raise AssertionError("seed-free M839 combinatorics preflight failed")
    return {
        "status": "PASS",
        "physical_assignments": len(physical),
        "grouped_token_outcomes": len(grouped),
        "grouped_probability_mass": str(mass),
        "seed_frame_touched": False,
        "nwl23_loaded": False,
        "game_evaluations": 0,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-839_results.json",
    )
    args = parser.parse_args()
    if args.preflight:
        result = preflight()
        print(json.dumps(result, indent=2))
        return
    stage = "fixture_acquisition"
    acquisition = None
    try:
        started = time.perf_counter()
        game, moves, acquisition = acquire_fixture()
        if time.perf_counter() - started > WALL_CAP_SECONDS:
            raise TimeoutError("M839 fixture acquisition exceeded 60-second registered cap")
        stage = "exact_information_set_diagnostic"
        result = run_diagnostic(game, moves)
        result["fixture"] = acquisition["fixture"]
        result["seed_scan"] = acquisition["seed_scan"]
    except TimeoutError as error:
        result = {
            "experiment_id": "M-839", "status": "RESOURCE_STOP", "stage": stage,
            "error": str(error), "nwl23": True, "macondo": False,
            "official_seed_frame": [],
        }
    except Exception as error:
        status = (
            "FIXTURE_SHORTFALL" if isinstance(error, RuntimeError)
            and str(error).startswith("FIXTURE_SHORTFALL")
            else "CORRECTNESS_FAILURE" if isinstance(error, (RuntimeError, AssertionError))
            else "RUNNER_ERROR"
        )
        result = {
            "experiment_id": "M-839", "status": status, "stage": stage,
            "error_type": type(error).__name__, "error": str(error),
            "traceback": traceback.format_exc(),
            "nwl23": stage == "exact_information_set_diagnostic",
            "macondo": False, "official_seed_frame": [],
        }
    if acquisition is not None and "fixture" not in result:
        result["fixture"] = acquisition["fixture"]
        result["seed_scan"] = acquisition["seed_scan"]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    if result.get("status") != "FEASIBILITY_PASS":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
