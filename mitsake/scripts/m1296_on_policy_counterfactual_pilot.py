"""M1296: paired terminal action labels on fresh current-policy states."""
from __future__ import annotations

import hashlib
import itertools
import json
import random
import statistics
import sys
import time
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SEEDS = tuple(range(12960001, 12960017))
MAX_VIEWS = 8
MIN_VIEWS = 6
WORLDS = 4
POLICIES = ("max_score", "depth1_search")
SMOKE_SEEDS = tuple(range(12960991, 12961007))

sys.path.insert(0, str(ROOT))
from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import serialize_view
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.moves import notation
from scrabble_engine.native_bridge import native_best_play
from scripts import m1106_full_game_fixed_action_rollouts as rollout


def action_key(move) -> list:
    return [[int(p.row), int(p.col), str(p.letter), bool(p.is_blank)]
            for p in move.placements]


def is_same(a, b) -> bool:
    return tuple(sorted(tuple(x) for x in action_key(a))) == tuple(sorted(tuple(x) for x in action_key(b)))


def actor_view(view) -> dict:
    raw = serialize_view(view)
    p = int(view.player)
    raw["scores"] = [int(view.scores[p]), int(view.scores[1-p])]
    raw["player"] = 0
    return raw


def search_agent(seed: int) -> SearchAgent:
    return SearchAgent(
        seed=seed, candidates=6, trials=4, rollout_depth=1,
        candidate_pool="equity", reply_eval="max_score", rollout_utility="legacy",
        exact_endgame=True, exact_endgame_tile_threshold=6,
        reject_score_sacrifice_override=True, decision_trace=False,
        total_decision_deadline_ms=2000.0,
        search_cooperative_movegen_deadline=True,
        search_decision_deadline_reserve_ms=20.0,
    )


def collect_views(lexicon, seeds=SEEDS, max_views=MAX_VIEWS) -> tuple[list[dict], float]:
    selected = []
    started = time.perf_counter()
    for seed in seeds:
        game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
        agents = {player: search_agent(seed * 17 + player) for player in (0, 1)}
        for turn_index in range(120):
            if game.over:
                break
            player = game.turn
            view = game.public_view(player)
            move = agents[player].choose(view)
            if 20 <= view.bag_count <= 40 and move.kind == "play":
                alt = native_best_play(view.board, view.rack, lexicon).best
                if alt is not None and not is_same(move, alt):
                    selected.append({
                        "seed": seed, "turn_index": turn_index, "actor_seat": player,
                        "bag_count": int(view.bag_count), "scores_actor_order": [
                            int(view.scores[player]), int(view.scores[1-player])],
                        "view": actor_view(view),
                        "champion_key": action_key(move),
                        "max_score_key": action_key(alt),
                        "champion_notation": notation(view.board, move),
                        "max_score_notation": notation(view.board, alt),
                    })
                    break
            game.apply(move)
        if len(selected) >= max_views:
            break
    elapsed = time.perf_counter() - started
    return selected, elapsed


def wdl_value(outcome: str) -> float:
    return 1.0 if outcome == "W" else 0.5 if outcome == "D" else 0.0


def replay_check(view, hidden_rack, bag_order, policy, world_id, result) -> None:
    game = rollout.root_game(view)
    game.racks[1] = [rollout._tile(token) for token in hidden_rack]
    game.bag = [rollout._tile(token) for token in reversed(bag_order)]
    game.rng = random.Random(rollout._search_seed(world_id, policy, 9))
    game.assert_tile_invariant()
    for event in result["public_action_trace"]:
        if int(event["player"]) != game.turn:
            raise RuntimeError("counterfactual trace actor mismatch")
        player = game.turn
        before = int(game.scores[player])
        move = parse_macondo_play_line(game.board, event["action"], game.lexicon)
        game.apply(move)
        scored = int(game.scores[player] - before)
        if scored != int(event["score"]):
            raise RuntimeError("counterfactual trace score mismatch")
    if not game.over:
        raise RuntimeError("counterfactual trace did not reach terminal state")
    spread = int(rollout._utility(game, 0))
    outcome = "W" if spread > 0 else "D" if spread == 0 else "L"
    if spread != int(result["spread_actor_minus_opponent"]) or outcome != result["outcome"]:
        raise RuntimeError("counterfactual terminal replay mismatch")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(smoke=False) -> dict:
    prefix = "M1296_smoke" if smoke else "M1296"
    views_path = EXP / f"{prefix}_views.json"
    progress_path = EXP / f"{prefix}_counterfactual_progress.jsonl"
    summary_path = EXP / f"{prefix}_counterfactual_summary.json"
    freeze_path = EXP / f"{prefix}_source_freeze.json"
    if any(p.exists() for p in (views_path, progress_path, summary_path, freeze_path)):
        raise SystemExit("M1296 is one-shot; output collision")
    import scrabble_native
    native_path = Path(scrabble_native.__file__).resolve()
    code_paths = [Path(__file__).resolve(), Path(rollout.__file__).resolve(),
                  ROOT / "scrabble_engine" / "agents.py",
                  ROOT / "scrabble_engine" / "game.py",
                  ROOT / "scrabble_engine" / "m692_public_data.py",
                  ROOT / "lexicons" / "nwl23.txt", native_path]
    pip_freeze = subprocess.run([sys.executable,"-m","pip","freeze"],cwd=ROOT,
                                check=True,capture_output=True,text=True).stdout
    freeze = {"experiment":prefix,"stage":"frozen_before_trajectory_collection",
              "python":sys.version,"git_head":subprocess.run(["git","rev-parse","HEAD"],cwd=REPO,check=True,capture_output=True,text=True).stdout.strip(),
              "files_sha256":{str(p.relative_to(REPO)).replace("\\","/"):digest(p) for p in code_paths},
              "pip_freeze_sha256":hashlib.sha256(pip_freeze.encode()).hexdigest(),
              "seed_namespace":"12960991-12961006 excluded smoke" if smoke else "12960001-12960016 local development",
              "worlds_per_view":1 if smoke else WORLDS}
    with freeze_path.open("x",encoding="utf-8",newline="\n") as f:
        json.dump(freeze,f,indent=2);f.write("\n")
    lex = get_cached_lexicon(default_lexicon_path())
    seed_block = SMOKE_SEEDS if smoke else SEEDS
    max_views = 1 if smoke else MAX_VIEWS
    min_views = 1 if smoke else MIN_VIEWS
    worlds = 1 if smoke else WORLDS
    views, collection_wall = collect_views(lex,seed_block,max_views)
    if len(views) < min_views:
        payload = {"experiment":"M1296", "status":"INSUFFICIENT_ELIGIBLE_VIEWS",
                   "views":views, "eligible_views":len(views), "seeds_scanned":len(seed_block),
                   "collection_wall_seconds":collection_wall,
                   "learner_dataset_authorized":False}
        views_path.write_text(json.dumps(payload, indent=2)+"\n",encoding="utf-8")
        summary_path.write_text(json.dumps(payload, indent=2)+"\n",encoding="utf-8")
        print(json.dumps({k:v for k,v in payload.items() if k != "views"},indent=2),flush=True)
        return payload
    frozen = {"experiment":prefix, "selection":"first eligible differing action per seed in ascending seed order",
              "seeds_scanned": [r["seed"] for r in views], "views":views,
              "collection_wall_seconds":collection_wall}
    view_bytes = (json.dumps(frozen, indent=2)+"\n").encode()
    with views_path.open("x",encoding="utf-8",newline="\n") as f:
        f.write(view_bytes.decode())
    run_records = []
    world_records = []
    integrity_errors = []
    with progress_path.open("x",encoding="utf-8",newline="\n") as stream:
        for vi,row in enumerate(views):
            adapted = {"source":"M1296", "seed":row["seed"], "game_index":0,
                       "own_index":row["turn_index"], "result":"development",
                       "view":row["view"], "equity_key":row["champion_key"],
                       "score_key":row["max_score_key"], "equity_action":row["champion_notation"],
                       "score_action":row["max_score_notation"]}
            view = rollout.public_view(adapted,lex)
            template = rollout.root_game(view)
            roots = {"champion":rollout.move_from_key(view,row["champion_key"]),
                     "max_score":rollout.move_from_key(view,row["max_score_key"])}
            for wi in range(worlds):
                assignment_seed = int.from_bytes(hashlib.sha256(
                    f"M1296:assignment:{row['seed']}:{row['turn_index']}:{wi}".encode()).digest()[:8],"big")
                hidden_rack,bag_order = rollout.physical_assignment(
                    view.unseen,view.opponent_rack_size,assignment_seed)
                world_id = hashlib.sha256(f"M1296:world:{assignment_seed}".encode()).hexdigest()[:20]
                order = list(itertools.product(POLICIES,("champion","max_score")))
                random.Random(assignment_seed ^ 0x12960001).shuffle(order)
                for policy,root_name in order:
                    result = rollout.play_full_game(template,hidden_rack,bag_order,
                                                    roots[root_name],policy,world_id)
                    replay_check(view,hidden_rack,bag_order,policy,world_id,result)
                    record = {"view_index":vi,"seed":row["seed"],"turn_index":row["turn_index"],
                              "world_index":wi,"world_id":world_id,"policy":policy,
                              "root":root_name,"root_notation":row[f"{root_name}_notation"],
                              "outcome":result["outcome"],
                              "wdl_points":wdl_value(result["outcome"]),
                              "spread":result["spread_actor_minus_opponent"],
                              "terminal":result["terminal"],"turns":result["turns_after_root"],
                              "wall_ms":result["simulation_wall_ms"],
                              "charged_wall_ms_by_seat":result["charged_wall_ms_by_seat"],
                              "trace":result["public_action_trace"]}
                    world_records.append(record)
                    stream.write(json.dumps(record,separators=(",",":"))+"\n")
                    stream.flush()
        first = views[0]
        adapted = {"source":"M1296", "seed":first["seed"], "game_index":0,
                   "own_index":first["turn_index"], "result":"development",
                   "view":first["view"], "equity_key":first["champion_key"],
                   "score_key":first["max_score_key"]}
        first_view=rollout.public_view(adapted,lex)
        first_assignment=int.from_bytes(hashlib.sha256(
            f"M1296:assignment:{first['seed']}:{first['turn_index']}:0".encode()).digest()[:8],"big")
        first_rack,first_bag=rollout.physical_assignment(
            first_view.unseen,first_view.opponent_rack_size,first_assignment)
        first_world=hashlib.sha256(f"M1296:world:{first_assignment}".encode()).hexdigest()[:20]
        first_root=rollout.move_from_key(first_view,first["champion_key"])
        repeat=rollout.play_full_game(rollout.root_game(first_view),first_rack,first_bag,
                                      first_root,POLICIES[0],first_world)
        replay_check(first_view,first_rack,first_bag,POLICIES[0],first_world,repeat)
        initial=next(r for r in world_records if r["view_index"]==0 and r["world_index"]==0
                     and r["policy"]==POLICIES[0] and r["root"]=="champion")
        if (repeat["outcome"]!=initial["outcome"] or
                int(repeat["spread_actor_minus_opponent"])!=int(initial["spread"]) or
                repeat["public_action_trace"]!=initial["trace"]):
            integrity_errors.append("same-world counterfactual replay was nondeterministic")
        grouped = {}
        for vi,row in enumerate(views):
            per_policy = {}
            for policy in POLICIES:
                paired=[]
                for wi in range(worlds):
                    cells=[r for r in world_records if r["view_index"]==vi and r["world_index"]==wi and r["policy"]==policy]
                    by_root={r["root"]:r for r in cells}
                    if set(by_root)!={"champion","max_score"} or not all(x["terminal"] for x in by_root.values()):
                        raise RuntimeError(f"incomplete terminal pair at view {vi}, world {wi}, {policy}")
                    paired.append(by_root["max_score"]["wdl_points"]-by_root["champion"]["wdl_points"])
                per_policy[policy]={"mean_max_score_minus_champion_wdl":statistics.fmean(paired),
                                    "mean_spread_delta":statistics.fmean(
                                        [next(r["spread"] for r in world_records if r["view_index"]==vi and r["world_index"]==wi and r["policy"]==policy and r["root"]=="max_score")-
                                         next(r["spread"] for r in world_records if r["view_index"]==vi and r["world_index"]==wi and r["policy"]==policy and r["root"]=="champion") for wi in range(worlds)]),
                                    "world_deltas":paired}
            a,b=(per_policy[p]["mean_max_score_minus_champion_wdl"] for p in POLICIES)
            agrees=(a!=0 and b!=0 and (a>0)==(b>0))
            grouped[str(row["seed"]) ]={"view_index":vi,"turn_index":row["turn_index"],
                                         "bag_count":row["bag_count"],"actions":{"champion":row["champion_notation"],"max_score":row["max_score_notation"]},
                                         "by_continuation":per_policy,"nonzero_signs_agree":agrees}
        comparable=[x for x in grouped.values() if all(x["by_continuation"][p]["mean_max_score_minus_champion_wdl"]!=0 for p in POLICIES)]
        agreement=(sum(x["nonzero_signs_agree"] for x in comparable)/len(comparable)) if comparable else 0.0
        useful=sum(all(x["by_continuation"][p]["mean_max_score_minus_champion_wdl"]!=0 for p in POLICIES) for x in grouped.values())
        valid=len(world_records)==len(views)*worlds*len(POLICIES)*2 and all(x["terminal"] for x in world_records)
        if not valid:
            integrity_errors.append("incomplete or nonterminal counterfactual cells")
        gate=(not smoke and len(views)>=MIN_VIEWS and valid and useful>=4 and len(comparable)>0 and agreement>=0.75)
        payload={"experiment":"M1296","status":"COMPLETE_PAIRED_COUNTERFACTUAL_PILOT",
                 "views":len(views),"worlds_per_view":worlds,"terminal_rollouts":len(world_records),
                 "collection_wall_seconds":collection_wall,
                 "rollout_wall_seconds":sum(r["wall_ms"] for r in world_records)/1000.0,
                 "useful_views":useful,"nonzero_both_policy_views":len(comparable),
                 "cross_policy_sign_agreement":agreement,
                 "learner_dataset_gate_passed":gate,"strength_claim":False,
                 "integrity":"PASS" if not integrity_errors else "FAIL",
                 "integrity_errors":integrity_errors,
                 "per_view":grouped,"views_sha256":hashlib.sha256(view_bytes).hexdigest(),
                 "progress_sha256":digest(progress_path),"source_freeze_sha256":digest(freeze_path)}
        with summary_path.open("x",encoding="utf-8",newline="\n") as f:
            json.dump(payload,f,indent=2,allow_nan=False);f.write("\n")
    print(json.dumps({k:v for k,v in payload.items() if k!="per_view"},indent=2),flush=True)
    if integrity_errors:
        raise SystemExit(2)
    return payload


if __name__=="__main__":
    run(smoke="--smoke" in sys.argv[1:])
