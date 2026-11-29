"""M855 local reachable-state information-set merge feasibility diagnostic."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import random
import sys
import time
from collections import Counter
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
os.environ.setdefault("SCRABBLE_ENGINE", "rust")
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.agents import GreedyAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_exchanges, generate_plays, pass_move
from scrabble_engine.m851_information_set import InformationSetTable, information_state_key, sample_hidden_rack
from scrabble_engine.tiles import Tile

TARGET_ROOTS = 8
WORLDS_PER_ROOT = 16
CAPTURE_SECONDS = 570.0


def digest_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def digest_file(path: Path) -> str:
    return digest_bytes(path.read_bytes())


def write_new(path: Path, payload: object) -> None:
    if path.exists():
        raise FileExistsError(f"refusing to overwrite M855 artifact {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def emit(stream, **fields) -> None:
    row = json.dumps(fields, sort_keys=True)
    stream.write(row + "\n")
    stream.flush()
    print(row, flush=True)


def move_key(move) -> str:
    return json.dumps(
        [move.kind, move.score, move.main_word, move.row, move.col, move.direction,
         sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements), list(move.exchange)],
        separators=(",", ":"),
    )


def legal_action_map(view) -> dict[str, object]:
    plays = generate_plays(view.board, view.rack, view.lexicon)
    actions = list(plays)
    if view.bag_count >= 7:
        actions.extend(generate_exchanges(view.rack, view.bag_count))
    actions.append(pass_move())
    result = {}
    for action in actions:
        key = move_key(action)
        if key in result:
            raise RuntimeError("duplicate legal action identity")
        result[key] = action
    return result


def validate_seed_binding(reservation: dict, experiment_id: str, seed_first: int, seed_last: int) -> None:
    expected = (int(reservation["seed_first"]), int(reservation["seed_last"]))
    actual = (int(seed_first), int(seed_last))
    if reservation.get("experiment_id") != experiment_id or actual != expected:
        raise ValueError(f"active seed frame {actual} does not match reservation {expected} for {experiment_id}")
    if reservation.get("status") != "LOCAL_SEEDS_RESERVED_NOT_INVOKED":
        raise ValueError("seed reservation is not in the uninvoked state")


def root_eligible(game: Game, view, play_count: int, ply: int) -> bool:
    return (
        not game.over
        and ply >= 4
        and 8 <= len(game.bag) <= 35
        and len(game.racks[0]) == 7
        and len(game.racks[1]) == 7
        and play_count >= 12
    )


def capture(output_dir: Path, seed_first: int, seed_last: int, experiment_id: str) -> int:
    output_dir.mkdir(parents=True, exist_ok=True)
    progress_path = output_dir / "capture_progress.jsonl"
    positions_path = output_dir / "positions.json"
    result_path = output_dir / "capture_result.json"
    if any(path.exists() for path in (progress_path, positions_path, result_path)):
        raise FileExistsError("M855 capture outputs already exist")
    seeds = tuple(range(seed_first, seed_last + 1))
    if len(seeds) != 32:
        raise ValueError("M855 requires the frozen 32-seed reservation")
    lex_path = default_lexicon_path().resolve(strict=True)
    lex = get_cached_lexicon(str(lex_path))
    agent = GreedyAgent()
    roots = []
    attempts = []
    started = time.perf_counter()
    with progress_path.open("x", encoding="utf-8", newline="\n") as stream:
        emit(stream, phase="capture_start", lexicon_sha256=digest_file(lex_path),
             seed_first=seed_first, seed_last=seed_last)
        for seed in seeds:
            if time.perf_counter() - started >= CAPTURE_SECONDS:
                break
            game = Game.new(lex, seed=seed)
            attempt = {"seed": seed, "status": "RUNNING"}
            for ply in range(160):
                if game.over:
                    attempt.update(status="GAME_ENDED", plies=ply)
                    break
                view = game.public_view(game.turn)
                plays = generate_plays(view.board, view.rack, lex)
                if root_eligible(game, view, len(plays), ply):
                    game.assert_tile_invariant()
                    state = game.to_dict()
                    roots.append({
                        "index": len(roots), "seed": seed, "ply": ply,
                        "root_player": game.turn, "legal_root_plays": len(plays),
                        "state": state,
                        "state_sha256": digest_bytes(json.dumps(
                            state, sort_keys=True, separators=(",", ":")
                        ).encode()),
                    })
                    attempt.update(status="CAPTURED", plies=ply,
                                   position_index=len(roots)-1,
                                   legal_root_plays=len(plays), bag_count=len(game.bag))
                    emit(stream, phase="root_captured", **attempt)
                    break
                game.apply(agent.choose(view))
                game.assert_tile_invariant()
            else:
                attempt.update(status="PLY_LIMIT", plies=160)
            attempts.append(attempt)
            if attempt["status"] != "CAPTURED":
                emit(stream, phase="game_finished", **attempt)
            if len(roots) == TARGET_ROOTS:
                break
        cohort = {
            "experiment_id": experiment_id,
            "status": "CAPTURE_TARGET_MET" if len(roots) == TARGET_ROOTS else "COHORT_INFEASIBLE",
            "seed_range": [seed_first, seed_last], "roots": roots,
            "attempts": attempts, "elapsed_seconds": time.perf_counter()-started,
            "lexicon_path": str(lex_path), "lexicon_sha256": digest_file(lex_path),
            "nwl23_local_only": True, "macondo_invocations": 0, "cloud_processing": False,
        }
        write_new(positions_path, cohort)
        summary = {"experiment_id":experiment_id, "status":cohort["status"],
                   "roots":len(roots), "distinct_seeds":len({x['seed'] for x in roots}),
                   "elapsed_seconds":cohort["elapsed_seconds"],
                   "positions_sha256":digest_file(positions_path)}
        write_new(result_path, summary)
        emit(stream, phase="capture_complete", **summary)
    return 0 if len(roots) == TARGET_ROOTS else 2


def _world_state(position: dict, lex, rng: random.Random) -> tuple[Game, tuple[str, ...]]:
    base = Game.from_dict(copy.deepcopy(position["state"]), lex)
    player = int(position["root_player"])
    view = base.public_view(player)
    opponent = 1 - player
    rack_counts, bag_counts = sample_hidden_rack(
        Counter(view.unseen), view.opponent_rack_size, rng
    )
    rack_tokens = [token for token, count in sorted(rack_counts.items()) for _ in range(count)]
    bag_tokens = [token for token, count in sorted(bag_counts.items()) for _ in range(count)]
    rng.shuffle(bag_tokens)
    state = copy.deepcopy(position["state"])
    state["racks"][opponent] = rack_tokens
    state["bag"] = bag_tokens
    world = Game.from_dict(state, lex)
    world.assert_tile_invariant()
    if world.public_view(player).unseen != view.unseen:
        raise RuntimeError("determinized world changed the public unseen multiset")
    return world, tuple(sorted(rack_tokens))


def rollout(cohort_path: Path, cohort_freeze_path: Path, output_dir: Path, experiment_id: str) -> int:
    progress_path = output_dir / "rollout_progress.jsonl"
    results_path = output_dir / "rollout_results.json"
    summary_path = output_dir / "rollout_result.json"
    if any(path.exists() for path in (progress_path, results_path, summary_path)):
        raise FileExistsError("M855 rollout outputs already exist")
    cohort_bytes = cohort_path.read_bytes()
    cohort_hash = digest_bytes(cohort_bytes)
    freeze = json.loads(cohort_freeze_path.read_text(encoding="utf-8"))
    if cohort_hash != freeze["positions_sha256"]:
        raise RuntimeError("cohort hash differs from frozen cohort")
    cohort = json.loads(cohort_bytes)
    if cohort.get("experiment_id") != experiment_id:
        raise RuntimeError("cohort experiment ID does not match frozen registration")
    if cohort.get("status") != "CAPTURE_TARGET_MET" or len(cohort.get("roots", [])) != TARGET_ROOTS:
        raise RuntimeError("M855 requires the frozen complete root cohort")
    lex_path = default_lexicon_path().resolve(strict=True)
    lex = get_cached_lexicon(str(lex_path))
    if digest_file(lex_path) != cohort["lexicon_sha256"]:
        raise RuntimeError("local lexicon hash changed")
    greedy = GreedyAgent()
    root_rows = []
    with progress_path.open("x", encoding="utf-8", newline="\n") as stream:
        emit(stream, phase="rollout_start", cohort_sha256=cohort_hash,
             lexicon_sha256=cohort["lexicon_sha256"])
        for position in cohort["roots"]:
            base = Game.from_dict(copy.deepcopy(position["state"]), lex)
            player = int(position["root_player"])
            base_view = base.public_view(player)
            baseline_move = greedy.choose(base_view)
            baseline_id = move_key(baseline_move)
            base_legal = legal_action_map(base_view)
            if baseline_id not in base_legal:
                raise RuntimeError("Greedy root action is absent from full legal action map")
            shared_table = InformationSetTable()
            groups: dict[str, dict] = {}
            world_rows = []
            for world_index in range(WORLDS_PER_ROOT):
                world_seed = 855000000 + int(position["seed"])*100 + world_index
                world, hidden_rack = _world_state(position, lex, random.Random(world_seed))
                if information_state_key(world.public_view(player)) != information_state_key(base_view):
                    raise RuntimeError("root information key changed across hidden worlds")
                world.apply(base_legal[baseline_id])
                if world.over or world.turn != 1-player:
                    world_rows.append({"world_index":world_index,"status":"NO_OPPONENT_DECISION",
                                       "hidden_rack":hidden_rack})
                    continue
                opponent_view = world.public_view(world.turn)
                opponent_move = greedy.choose(opponent_view)
                world.apply(opponent_move)
                world.assert_tile_invariant()
                if world.over or world.turn != player:
                    world_rows.append({"world_index":world_index,"status":"NO_SECOND_DECISION",
                                       "hidden_rack":hidden_rack})
                    continue
                next_view = world.public_view(player)
                actions = legal_action_map(next_view)
                if not actions:
                    raise RuntimeError("empty legal action set")
                action_ids = tuple(actions)
                node = shared_table.node_for(next_view, action_ids)
                det_key = json.dumps([asdict(information_state_key(next_view)), hidden_rack],
                                     sort_keys=True,separators=(",", ":"))
                key_digest = digest_bytes(json.dumps(asdict(information_state_key(next_view)),
                    sort_keys=True,separators=(",", ":")).encode())
                group = groups.setdefault(key_digest, {
                    "info_key": asdict(information_state_key(next_view)),
                    "hidden_racks": [], "action_ids": list(action_ids),
                    "determinization_keys": [], "world_indices": [],
                })
                if group["action_ids"] != list(action_ids):
                    raise RuntimeError("same shared information key has different legal actions")
                group["hidden_racks"].append(hidden_rack)
                group["determinization_keys"].append(det_key)
                group["world_indices"].append(world_index)
                selected_id = node.select_ucb()
                selected_move = actions[selected_id]
                world.apply(selected_move)
                if not world.over and world.turn == 1-player:
                    reply_view = world.public_view(world.turn)
                    world.apply(greedy.choose(reply_view))
                reward = float(world.scores[player] - world.scores[1-player])
                node.update(selected_id, reward)
                world_rows.append({
                    "world_index":world_index,"status":"SECOND_DECISION_VISITED",
                    "hidden_rack":hidden_rack,"info_key_sha256":key_digest,
                    "selected_action":selected_id,"reward_spread":reward,
                    "shared_node_visits":sum(node.visits.values()),
                    "determinization_key":det_key,
                    "legal_action_count":len(action_ids),
                })
                emit(stream, phase="world_done", seed=position["seed"],
                     world_index=world_index, status=world_rows[-1]["status"],
                     legal_actions=len(action_ids), shared_node_visits=sum(node.visits.values()))
            merge_groups = []
            for key, group in groups.items():
                distinct_hidden = sorted(set(group["hidden_racks"]))
                group["distinct_hidden_racks"] = distinct_hidden
                group["shared_visits"] = len(group["world_indices"])
                group["distinct_determinization_nodes"] = len(set(group["determinization_keys"]))
                if group["shared_visits"] >= 2 and len(distinct_hidden) >= 2:
                    merge_groups.append(key)
            root_rows.append({
                "seed":position["seed"],"state_sha256":position["state_sha256"],
                "root_player":player,"root_action":baseline_id,
                "worlds":world_rows,"information_groups":groups,
                "merge_groups_with_distinct_hidden_racks":merge_groups,
                "shared_information_nodes":len(groups),
                "determinization_nodes":sum(len(set(g["determinization_keys"])) for g in groups.values()),
                "eligible_merge":bool(merge_groups),
            })
            emit(stream, phase="root_done", seed=position["seed"],
                 worlds=WORLDS_PER_ROOT, second_decisions=sum(r["status"]=="SECOND_DECISION_VISITED" for r in world_rows),
                 merge_groups=len(merge_groups), status="DONE")
        passes=sum(row["eligible_merge"] for row in root_rows)
        results={"experiment_id":experiment_id,"roots":root_rows}
        write_new(results_path, results)
        summary={"experiment_id":experiment_id,"status":"MERGE_FEASIBILITY_PASS" if passes>=4 else "MERGE_FEASIBILITY_FAIL",
                 "roots":len(root_rows),"roots_with_distinct_hidden_merge":passes,
                 "worlds_per_root":WORLDS_PER_ROOT,"cohort_sha256":cohort_hash,
                 "results_sha256":digest_file(results_path)}
        write_new(summary_path, summary)
        emit(stream, phase="rollout_complete", **summary)
    return 0 if passes>=4 else 2


def main() -> None:
    parser=argparse.ArgumentParser()
    parser.add_argument('--phase',choices=('capture','rollout'),required=True)
    parser.add_argument('--experiment-id',required=True)
    parser.add_argument('--seed-reservation',type=Path,required=True)
    parser.add_argument('--seed-first',type=int,required=True)
    parser.add_argument('--seed-last',type=int,required=True)
    parser.add_argument('--output-dir',type=Path,required=True)
    parser.add_argument('--cohort',type=Path)
    parser.add_argument('--cohort-freeze',type=Path)
    args=parser.parse_args()
    reservation=json.loads(args.seed_reservation.read_text(encoding='utf-8'))
    validate_seed_binding(reservation,args.experiment_id,args.seed_first,args.seed_last)
    if args.phase=='capture':
        code=capture(args.output_dir,args.seed_first,args.seed_last,args.experiment_id)
    else:
        if args.cohort is None or args.cohort_freeze is None:
            parser.error('rollout requires --cohort and --cohort-freeze')
        args.output_dir.mkdir(parents=True,exist_ok=True)
        code=rollout(args.cohort,args.cohort_freeze,args.output_dir,args.experiment_id)
    raise SystemExit(code)


if __name__=='__main__':
    main()
