"""M628 bounded shared-history action-value discovery on legal NWL23 states."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import random
import sys
import time
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.agents import GreedyAgent
from scrabble_engine.game import Game, play_match
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.moves import all_actions, generate_plays, tie_key

EXPERIMENTS = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXPERIMENTS / "M-628_shared_history_search_preregistration.md"
FREEZE = EXPERIMENTS / "M-628_implementation_freeze.json"
DEV_RESULTS = EXPERIMENTS / "M-628_development_results.json"
DEV_ANALYSIS = EXPERIMENTS / "M-628_development_analysis.json"
HELDOUT_RESULTS = EXPERIMENTS / "M-628_heldout_results.json"

FIRST_SEED = 20270693
DEV_LAST_SEED = 20270712
LAST_SEED = 20270732
MAX_ALTERNATIVE_WORLDS = 64
WORLD_PROPOSAL_CAP = 512
PER_SEED_CAP_SECONDS = 60.0
TOTAL_CAP_SECONDS = 1200.0
MIN_TURN = 8
MAX_TURN = 35
MIN_BOARD_TILES = 8
MIN_BAG_TILES = 21
MIN_BASE_PLAYS = 2
MAX_BASE_PLAYS = 64
COMMON_DRAW_SUFFIX = 14


class CapturedState(Exception):
    pass


class SeedTimeLimit(Exception):
    pass


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def _jsonable(value):
    if isinstance(value, tuple):
        return [_jsonable(item) for item in value]
    if isinstance(value, list):
        return [_jsonable(item) for item in value]
    if isinstance(value, dict):
        return {str(key): _jsonable(item) for key, item in value.items()}
    return value


def _atomic_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temporary.replace(path)


def _clone_game(game: Game) -> Game:
    data = copy.deepcopy(game.to_dict())
    return Game.from_dict(data, game.lexicon)


def action_identity(move) -> tuple:
    return move.kind, tie_key(move)


def action_identity_json(move) -> list:
    return _jsonable(action_identity(move))


def public_observation_key(game: Game, player: int) -> tuple:
    """Complete public history and acting-player observation; excludes hidden split."""
    if player != game.turn:
        raise ValueError("observation key requires the side to move")
    view = game.public_view(player)
    board = tuple(
        tuple(None if tile is None else tile.token() for tile in row)
        for row in game.board.grid
    )
    history = tuple(
        (
            item["player"],
            item["notation"],
            item["score"],
            tuple(item["scores"]),
            item["end"],
        )
        for item in game.history
    )
    return (
        board,
        tuple(sorted(tile.token() for tile in view.rack)),
        tuple(sorted((str(letter), int(count)) for letter, count in view.unseen.items() if count)),
        view.opponent_rack_size,
        view.bag_count,
        tuple(view.scores),
        view.player,
        game.turn,
        game.consecutive_zeros,
        game.endgame_mode,
        history,
    )


def _observation_digest(key: tuple) -> str:
    encoded = json.dumps(_jsonable(key), sort_keys=True, separators=(",", ":")).encode()
    return sha256_bytes(encoded)


def make_alternate_worlds(
    game: Game,
    *,
    proposal_seed: int,
    max_alternatives: int = MAX_ALTERNATIVE_WORLDS,
    proposal_cap: int = WORLD_PROPOSAL_CAP,
) -> tuple[list[Game], dict]:
    """Swap hidden rack/bag-prefix tiles while holding the next 14 draws fixed."""
    if len(game.bag) < MIN_BAG_TILES:
        raise ValueError(f"bag must contain at least {MIN_BAG_TILES} tiles")
    game.assert_tile_invariant()
    base_data = copy.deepcopy(game.to_dict())
    opponent = 1 - game.turn
    base_rack = list(base_data["racks"][opponent])
    base_bag = list(base_data["bag"])
    prefix_size = len(base_bag) - COMMON_DRAW_SUFFIX
    if prefix_size < 1 or not base_rack:
        raise ValueError("no mutable rack/bag-prefix tiles")

    worlds = [_clone_game(game)]
    seen = {tuple(sorted(base_rack))}
    events: list[dict] = []
    rng = random.Random(proposal_seed)
    duplicate_count = 0

    for proposal_index in range(proposal_cap):
        if len(worlds) >= max_alternatives + 1:
            break
        swap_count = rng.randint(1, min(3, len(base_rack), prefix_size))
        rack_indices = sorted(rng.sample(range(len(base_rack)), swap_count))
        bag_indices = sorted(rng.sample(range(prefix_size), swap_count))
        rack_tokens = list(base_rack)
        bag_tokens = list(base_bag)
        swaps = []
        for rack_index, bag_index in zip(rack_indices, bag_indices, strict=True):
            old_rack = rack_tokens[rack_index]
            old_bag = bag_tokens[bag_index]
            rack_tokens[rack_index] = old_bag
            bag_tokens[bag_index] = old_rack
            swaps.append(
                {
                    "rack_index": rack_index,
                    "bag_prefix_index": bag_index,
                    "rack_tile_before": old_rack,
                    "bag_tile_before": old_bag,
                }
            )
        rack_key = tuple(sorted(rack_tokens))
        if rack_key in seen:
            duplicate_count += 1
            events.append({"proposal": proposal_index, "status": "DUPLICATE", "swaps": swaps})
            continue

        world_data = copy.deepcopy(base_data)
        world_data["racks"][opponent] = rack_tokens
        world_data["bag"] = bag_tokens
        world = Game.from_dict(world_data, game.lexicon)
        world.assert_tile_invariant()
        if world.bag[-COMMON_DRAW_SUFFIX:] != game.bag[-COMMON_DRAW_SUFFIX:]:
            raise AssertionError("world mutation changed the common draw suffix")
        if public_observation_key(world, game.turn) != public_observation_key(game, game.turn):
            raise AssertionError("world mutation changed the acting player's observation")
        seen.add(rack_key)
        worlds.append(world)
        events.append({"proposal": proposal_index, "status": "RETAINED", "swaps": swaps})

    return worlds, {
        "proposal_seed": proposal_seed,
        "proposal_cap": proposal_cap,
        "proposals_made": len(events),
        "duplicate_proposals": duplicate_count,
        "actual_worlds": 1,
        "alternative_worlds": len(worlds) - 1,
        "bag_prefix_size": prefix_size,
        "common_draw_suffix": COMMON_DRAW_SUFFIX,
        "events": events,
    }


def evaluate_action_one_reply(game: Game, root_player: int, action) -> int:
    """Exact score-margin delta for the action and one deterministic Greedy reply."""
    if game.turn != root_player:
        raise ValueError("root player must be the side to move")
    child = _clone_game(game)
    start_margin = child.scores[root_player] - child.scores[1 - root_player]
    child.apply(action)
    if not child.over:
        reply = GreedyAgent().choose(child.public_view())
        child.apply(reply)
    end_margin = child.scores[root_player] - child.scores[1 - root_player]
    return end_margin - start_margin


def _best_action_index(values: list[int], action_ids: list[tuple]) -> int:
    return min(range(len(values)), key=lambda index: (-values[index], action_ids[index]))


def analyze_shared_information_group(
    worlds: list[Game], root_player: int, *, deadline: float | None = None
) -> dict:
    if len(worlds) < 2:
        return {"status": "INELIGIBLE_TOO_FEW_WORLDS", "world_count": len(worlds)}
    reference_key = public_observation_key(worlds[0], root_player)
    if any(public_observation_key(world, root_player) != reference_key for world in worlds[1:]):
        raise AssertionError("worlds do not share a complete public observation")

    common_racks = {
        tuple(sorted(tile.token() for tile in world.racks[1 - root_player])) for world in worlds
    }
    if len(common_racks) != len(worlds):
        raise AssertionError("world group contains duplicate hidden racks")

    actions = all_actions(
        worlds[0].board,
        tuple(worlds[0].racks[root_player]),
        worlds[0].lexicon,
        len(worlds[0].bag),
    )
    actions.sort(key=action_identity)
    action_ids = [action_identity(action) for action in actions]
    if len(actions) < 2:
        return {
            "status": "INELIGIBLE_ACTION_SUPPORT",
            "world_count": len(worlds),
            "action_count": len(actions),
        }
    if len(set(action_ids)) != len(action_ids):
        raise AssertionError("canonical action identities are not unique")

    for world in worlds[1:]:
        other = all_actions(
            world.board,
            tuple(world.racks[root_player]),
            world.lexicon,
            len(world.bag),
        )
        if set(action_identity(move) for move in other) != set(action_ids):
            raise AssertionError("legal action support differs within a shared information set")

    matrix: list[list[int]] = []
    for action in actions:
        if deadline is not None and time.perf_counter() >= deadline:
            raise SeedTimeLimit("per-seed analysis cap reached during action/world evaluation")
        row = []
        for world in worlds:
            if deadline is not None and time.perf_counter() >= deadline:
                raise SeedTimeLimit("per-seed analysis cap reached during action/world evaluation")
            row.append(evaluate_action_one_reply(world, root_player, action))
        matrix.append(row)

    world_best_indices = [
        _best_action_index([matrix[action_index][world_index] for action_index in range(len(actions))], action_ids)
        for world_index in range(len(worlds))
    ]
    shared_sums = [sum(row) for row in matrix]
    shared_index = _best_action_index(shared_sums, action_ids)
    shared_value = Fraction(shared_sums[shared_index], len(worlds))
    clairvoyant_value = Fraction(
        sum(matrix[action_index][world_index] for world_index, action_index in enumerate(world_best_indices)),
        len(worlds),
    )
    gap = clairvoyant_value - shared_value
    if gap < 0:
        raise AssertionError("clairvoyant finite-action value fell below shared-action value")

    distinct_best = sorted({action_ids[index] for index in world_best_indices})
    return {
        "status": "ANALYZED",
        "world_count": len(worlds),
        "distinct_hidden_racks": len(common_racks),
        "action_count": len(actions),
        "shared_action_id": _jsonable(action_ids[shared_index]),
        "shared_value": {"numerator": shared_value.numerator, "denominator": shared_value.denominator},
        "clairvoyant_value": {
            "numerator": clairvoyant_value.numerator,
            "denominator": clairvoyant_value.denominator,
        },
        "clairvoyance_gap": float(gap),
        "clairvoyance_gap_exact": {"numerator": gap.numerator, "denominator": gap.denominator},
        "distinct_worldwise_best_action_count": len(distinct_best),
        "worldwise_best_action_ids": [_jsonable(action_id) for action_id in distinct_best],
        "action_ids": [_jsonable(action_id) for action_id in action_ids],
        "action_value_matrix": matrix,
        "world_opponent_racks": [
            sorted(tile.token() for tile in world.racks[1 - root_player]) for world in worlds
        ],
    }


def _capture_eligible_state(game: Game, view, started: float, seed_deadline: float) -> dict | None:
    if time.perf_counter() >= seed_deadline:
        raise SeedTimeLimit("per-seed state-generation cap reached")
    turn_index = len(game.history)
    if not (MIN_TURN <= turn_index <= MAX_TURN):
        return None
    if game.board.tile_count() < MIN_BOARD_TILES or len(game.bag) < MIN_BAG_TILES:
        return None
    play_count = len(generate_plays(view.board, view.rack, view.lexicon))
    if not (MIN_BASE_PLAYS <= play_count <= MAX_BASE_PLAYS):
        return None
    game.assert_tile_invariant()
    return {
        "seed": game.seed,
        "turn_index": turn_index,
        "root_player": game.turn,
        "root_legal_plays": play_count,
        "bag_count": len(game.bag),
        "board_tiles": game.board.tile_count(),
        "state": copy.deepcopy(game.to_dict()),
        "captured_after_seconds": round(time.perf_counter() - started, 6),
    }


class CaptureFirstEligibleState:
    def __init__(self, game: Game, started: float, seed_deadline: float, attempt: dict):
        self.game = game
        self.started = started
        self.seed_deadline = seed_deadline
        self.attempt = attempt
        self.greedy = GreedyAgent()

    def choose(self, view):
        if self.attempt.get("captured") is None:
            record = _capture_eligible_state(self.game, view, self.started, self.seed_deadline)
            if record is not None:
                self.attempt["captured"] = record
                raise CapturedState
        return self.greedy.choose(view)


def _proposal_seed(seed: int, turn_index: int) -> int:
    return (seed * 1_000_003 + turn_index * 9_176 + 628) & 0xFFFFFFFF


def _clone_worlds_for_common_path(worlds: list[Game], root_player: int, deadline: float):
    grouped: dict[tuple, list[dict]] = defaultdict(list)
    root_action_id = None
    path_records = []
    for world_index, original in enumerate(worlds):
        if time.perf_counter() >= deadline:
            raise SeedTimeLimit("per-seed cap reached while building common histories")
        world = _clone_game(original)
        root_action = GreedyAgent().choose(world.public_view())
        current_root_id = action_identity(root_action)
        if root_action_id is None:
            root_action_id = current_root_id
        elif current_root_id != root_action_id:
            raise AssertionError("same root observation produced different Greedy actions")
        world.apply(root_action)
        if world.over:
            path_records.append({"world_index": world_index, "status": "ROOT_ACTION_TERMINAL"})
            continue
        opponent_action = GreedyAgent().choose(world.public_view())
        world.apply(opponent_action)
        if world.over:
            path_records.append({"world_index": world_index, "status": "OPPONENT_ACTION_TERMINAL"})
            continue
        key = public_observation_key(world, root_player)
        digest = _observation_digest(key)
        grouped[key].append(
            {
                "world": world,
                "world_index": world_index,
                "opponent_rack": sorted(tile.token() for tile in world.racks[1 - root_player]),
                "root_action_id": _jsonable(current_root_id),
                "opponent_action_id": _jsonable(action_identity(opponent_action)),
                "observation_sha256": digest,
            }
        )
        path_records.append(
            {
                "world_index": world_index,
                "status": "GROUPED",
                "opponent_action_id": _jsonable(action_identity(opponent_action)),
                "observation_sha256": digest,
            }
        )

    groups = []
    for key, members in grouped.items():
        groups.append({"key": key, "digest": _observation_digest(key), "members": members})
    groups.sort(key=lambda group: (-len(group["members"]), group["digest"]))
    return root_action_id, groups, path_records


def _state_seed_result(seed: int, lexicon, total_deadline: float) -> dict:
    started = time.perf_counter()
    seed_deadline = min(started + PER_SEED_CAP_SECONDS, total_deadline)
    game = Game.new(lexicon, seed=seed)
    attempt = {"captured": None}
    capture_agents = [
        CaptureFirstEligibleState(game, started, seed_deadline, attempt),
        CaptureFirstEligibleState(game, started, seed_deadline, attempt),
    ]
    try:
        play_match(game, lambda player: capture_agents[player], max_turns=120)
    except CapturedState:
        pass
    except SeedTimeLimit as exc:
        return {
            "seed": seed,
            "status": "PER_SEED_TIMEOUT_DURING_GENERATION",
            "reason": str(exc),
            "elapsed_seconds": round(time.perf_counter() - started, 6),
        }

    captured = attempt["captured"]
    if captured is None:
        status = "PER_SEED_TIMEOUT" if time.perf_counter() >= seed_deadline else "NO_ELIGIBLE_STATE"
        return {"seed": seed, "status": status, "elapsed_seconds": round(time.perf_counter() - started, 6)}

    base = Game.from_dict(captured["state"], lexicon)
    proposal_seed = _proposal_seed(seed, captured["turn_index"])
    worlds, world_audit = make_alternate_worlds(base, proposal_seed=proposal_seed)
    root_player = captured["root_player"]
    root_action_id, groups, path_records = _clone_worlds_for_common_path(worlds, root_player, seed_deadline)
    eligible_groups = []
    for group in groups:
        distinct_members = []
        seen_racks = set()
        for member in group["members"]:
            rack_key = tuple(member["opponent_rack"])
            if rack_key not in seen_racks:
                seen_racks.add(rack_key)
                distinct_members.append(member)
        if len(distinct_members) >= 2:
            eligible_groups.append({**group, "members": distinct_members})
    eligible_groups.sort(key=lambda group: (-len(group["members"]), group["digest"]))
    common_summary = [
        {
            "observation_sha256": group["digest"],
            "world_count": len(group["members"]),
            "distinct_opponent_racks": len(
                {tuple(member["opponent_rack"]) for member in group["members"]}
            ),
        }
        for group in groups
    ]
    result = {
        "seed": seed,
        "status": "NO_COMMON_MULTIWORLD_HISTORY",
        "capture": {key: value for key, value in captured.items() if key != "state"},
        "root_action_id": _jsonable(root_action_id),
        "world_audit": world_audit,
        "path_worlds": path_records,
        "common_history_groups": common_summary,
        "elapsed_seconds": round(time.perf_counter() - started, 6),
    }
    if time.perf_counter() >= seed_deadline:
        result["status"] = "PER_SEED_TIMEOUT_BEFORE_ACTION_EVALUATION"
        return result
    if not eligible_groups:
        return result

    selected = eligible_groups[0]
    selected_worlds = [member["world"] for member in selected["members"]]
    if len(selected_worlds) < 2:
        raise AssertionError("eligible common-history group unexpectedly has fewer than two worlds")
    summary = analyze_shared_information_group(selected_worlds, root_player, deadline=seed_deadline)
    result["selected_group_sha256"] = selected["digest"]
    result["selected_group_worlds"] = [
        {
            "world_index": member["world_index"],
            "opponent_rack": member["opponent_rack"],
            "opponent_action_id": member["opponent_action_id"],
        }
        for member in selected["members"]
    ]
    result["analysis"] = summary
    result["status"] = summary["status"]
    result["elapsed_seconds"] = round(time.perf_counter() - started, 6)
    return result


def _source_hashes() -> dict:
    paths = (
        "game.py",
        "agents.py",
        "moves.py",
        "rules.py",
        "board.py",
        "tiles.py",
    )
    return {
        f"mitsake/scrabble_engine/{relative}": sha256_file(ROOT / "mitsake" / "scrabble_engine" / relative)
        for relative in paths
    }


def _verify_heldout_freeze() -> dict:
    if not FREEZE.exists():
        raise RuntimeError("held-out collection requires M628_implementation_freeze.json")
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    checks = {
        "status": freeze.get("status") == "FROZEN_AFTER_DEVELOPMENT",
        "runner_hash": freeze.get("runner_sha256") == sha256_file(Path(__file__).resolve()),
        "prereg_hash": freeze.get("preregistration_sha256") == sha256_file(PREREG),
        "source_hashes": freeze.get("source_sha256") == _source_hashes(),
        "development_results_hash": DEV_RESULTS.exists()
        and freeze.get("development_results_sha256") == sha256_file(DEV_RESULTS),
        "development_analysis_hash": DEV_ANALYSIS.exists()
        and freeze.get("development_analysis_sha256") == sha256_file(DEV_ANALYSIS),
    }
    if not all(checks.values()):
        raise RuntimeError(f"held-out freeze verification failed: {checks}")
    return freeze


def _seed_range(split: str) -> range:
    if split == "development":
        return range(FIRST_SEED, DEV_LAST_SEED + 1)
    if split == "heldout":
        _verify_heldout_freeze()
        return range(DEV_LAST_SEED + 1, LAST_SEED + 1)
    raise ValueError(split)


def collect(split: str, *, resume: bool = False) -> dict:
    lexicon_path = ROOT / "mitsake" / "lexicons" / "nwl23.txt"
    lexicon = get_cached_lexicon(str(lexicon_path.resolve()))
    output_path = DEV_RESULTS if split == "development" else HELDOUT_RESULTS
    seeds = list(_seed_range(split))
    expected_meta = {
        "experiment_id": "M-628",
        "split": split,
        "status": "COLLECTING",
        "seeds": seeds,
        "preregistration_sha256": sha256_file(PREREG),
        "runner_sha256": sha256_file(Path(__file__).resolve()),
        "source_sha256": _source_hashes(),
        "lexicon": {"path": str(lexicon_path.resolve()), "sha256": sha256_file(lexicon_path)},
        "constants": {
            "max_alternative_worlds": MAX_ALTERNATIVE_WORLDS,
            "world_proposal_cap": WORLD_PROPOSAL_CAP,
            "per_seed_cap_seconds": PER_SEED_CAP_SECONDS,
            "total_cap_seconds": TOTAL_CAP_SECONDS,
            "min_turn": MIN_TURN,
            "max_turn": MAX_TURN,
            "min_board_tiles": MIN_BOARD_TILES,
            "min_bag_tiles": MIN_BAG_TILES,
            "min_base_plays": MIN_BASE_PLAYS,
            "max_base_plays": MAX_BASE_PLAYS,
            "common_draw_suffix": COMMON_DRAW_SUFFIX,
        },
    }
    if output_path.exists():
        if not resume:
            raise FileExistsError(f"result exists; pass --resume only for an identical partial run: {output_path}")
        payload = json.loads(output_path.read_text(encoding="utf-8"))
        for key, value in expected_meta.items():
            if payload.get(key) != value:
                raise RuntimeError(f"resume metadata mismatch in {key}")
        if payload.get("status") != "COLLECTING":
            raise RuntimeError("cannot resume a completed or terminal split")
    else:
        payload = {**expected_meta, "rows": []}
    completed = {row["seed"] for row in payload["rows"]}
    started = time.perf_counter()
    for seed in seeds:
        if seed in completed:
            continue
        if time.perf_counter() - started >= TOTAL_CAP_SECONDS:
            payload["status"] = "TOTAL_WALL_CAP"
            payload["elapsed_seconds"] = round(time.perf_counter() - started, 6)
            _atomic_json(output_path, payload)
            return payload
        try:
            row = _state_seed_result(seed, lexicon, started + TOTAL_CAP_SECONDS)
        except SeedTimeLimit as exc:
            row = {"seed": seed, "status": "PER_SEED_TIMEOUT", "reason": str(exc)}
        payload["rows"].append(row)
        _atomic_json(output_path, payload)
    payload["status"] = "COMPLETE"
    payload["elapsed_seconds"] = round(time.perf_counter() - started, 6)
    _atomic_json(output_path, payload)
    return payload


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=("development", "heldout"), required=True)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    payload = collect(args.split, resume=args.resume)
    counts = Counter(row["status"] for row in payload["rows"])
    print(
        json.dumps(
            {
                "experiment_id": "M-628",
                "split": args.split,
                "status": payload["status"],
                "seed_rows": len(payload["rows"]),
                "row_status_counts": dict(sorted(counts.items())),
                "elapsed_seconds": payload.get("elapsed_seconds"),
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
