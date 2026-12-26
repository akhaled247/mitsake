"""M1297: fixed linear pairwise learner on disjoint terminal counterfactuals."""
from __future__ import annotations

import hashlib
import json
import math
import os
import random
import shutil
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TRAIN_SEEDS = tuple(range(12970001, 12970049))
HOLDOUT_SEEDS = tuple(range(12970049, 12970073))
SMOKE_SEEDS = tuple(range(12970991, 12971007))
TRAIN_MAX, HOLDOUT_MAX, WORLDS = 32, 12, 4
POLICIES = ("max_score", "depth1_search")
FEATURE_NAMES = ("score", "equity", "tiles_played", "leave_points",
                 "leave_vowel_minus_consonant", "leave_duplicate_pairs", "leave_blanks")

sys.path.insert(0, str(ROOT))
from scrabble_engine.evaluate import equity, remaining_letters
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.tiles import face_value
from scripts import m1106_full_game_fixed_action_rollouts as rollout
from scripts import m1296_on_policy_counterfactual_pilot as source


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def freeze(prefix: str, seed_sets: dict, recovered_views_sha256: str | None = None) -> Path:
    mac = Path(rollout.__file__).resolve()
    files = [Path(__file__).resolve(), Path(source.__file__).resolve(), mac,
             ROOT / "scrabble_engine" / "agents.py", ROOT / "scrabble_engine" / "game.py",
             ROOT / "scrabble_engine" / "evaluate.py", ROOT / "scrabble_engine" / "m692_public_data.py",
             ROOT / "scrabble_engine" / "klv2_reader.py", ROOT / "lexicons" / "nwl23.txt"]
    from scrabble_engine.klv2_reader import DEFAULT_KLV2
    klv_path=Path(os.environ.get("MITSAKE_NWL23_KLV2_PATH",str(DEFAULT_KLV2))).expanduser()
    if klv_path.is_file(): files.append(klv_path.resolve())
    import scrabble_native
    files.append(Path(scrabble_native.__file__).resolve())
    pip = subprocess.run([sys.executable,"-m","pip","freeze"],cwd=ROOT,check=True,
                         capture_output=True,text=True).stdout
    file_hashes={}
    for p in files:
        try: name=str(p.relative_to(REPO)).replace("\\","/")
        except ValueError: name=str(p.resolve())
        file_hashes[name]=sha(p)
    data = {"experiment":prefix,"stage":"frozen_before_data_generation" if recovered_views_sha256 is None else "frozen_before_counterfactual_recovery",
            "git_head":subprocess.run(["git","rev-parse","HEAD"],cwd=REPO,check=True,capture_output=True,text=True).stdout.strip(),
            "python":sys.version,"pip_freeze_sha256":hashlib.sha256(pip.encode()).hexdigest(),
            "files_sha256":file_hashes,
            "klv2_path":str(klv_path.resolve()) if klv_path.is_file() else None,
            "seed_sets":seed_sets,"worlds_per_view":WORLDS,
            "recovered_views_sha256":recovered_views_sha256}
    path=EXP/f"{prefix}_source_freeze.json"
    with path.open("x",encoding="utf-8",newline="\n") as f:
        json.dump(data,f,indent=2);f.write("\n")
    return path


def view_move(view_row: dict, lexicon):
    row={"source":"M1297","seed":view_row["seed"],"game_index":0,
         "own_index":view_row["turn_index"],"result":"development",
         "view":view_row["view"],"equity_key":view_row["champion_key"],
         "score_key":view_row["max_score_key"]}
    view=rollout.public_view(row,lexicon)
    roots={"champion":rollout.move_from_key(view,view_row["champion_key"]),
           "max_score":rollout.move_from_key(view,view_row["max_score_key"])}
    return view,roots


def feature(view, move) -> list[float]:
    leave=remaining_letters(view.rack,move.placements)
    counts={}
    for token in leave: counts[token]=counts.get(token,0)+1
    vowels=sum(n for t,n in counts.items() if t in "AEIOU")
    consonants=sum(n for t,n in counts.items() if t not in "AEIOU?")
    points=sum(face_value(t,t=="?") for t in leave)
    duplicates=sum(n*(n-1)//2 for t,n in counts.items() if t!="?")
    return [float(move.score),float(equity(view.board,view.rack,move,lexicon_name=view.lexicon.name)),
            float(len(move.placements)),float(points),float(vowels-consonants),
            float(duplicates),float(counts.get("?",0))]


def fit_logistic(x: list[list[float]], y: list[int]) -> dict:
    means=[statistics.fmean([row[j] for row in x]) for j in range(len(FEATURE_NAMES))]
    scales=[]
    for j,m in enumerate(means):
        sd=math.sqrt(statistics.fmean([(row[j]-m)**2 for row in x]))
        scales.append(sd if sd>1e-12 else 1.0)
    z=[[ (row[j]-means[j])/scales[j] for j in range(len(FEATURE_NAMES))] for row in x]
    w=[0.0]*(len(FEATURE_NAMES)+1)
    for _ in range(2000):
        grads=[0.0]*len(w)
        for row,target in zip(z,y):
            linear=w[0]+sum(a*b for a,b in zip(w[1:],row))
            if linear>=0:
                q=math.exp(-linear);p=1.0/(1.0+q)
            else:
                q=math.exp(linear);p=q/(1.0+q)
            error=p-target
            grads[0]+=error
            for j,value in enumerate(row,1): grads[j]+=error*value
        n=len(y)
        grads[0]/=n
        for j in range(1,len(grads)): grads[j]=grads[j]/n + w[j]/n
        w=[a-0.05*g for a,g in zip(w,grads)]
    return {"means":means,"scales":scales,"weights":w}


def predict(model: dict, x: list[float]) -> tuple[bool,float]:
    z=[(value-m)/s for value,m,s in zip(x,model["means"],model["scales"])]
    linear=model["weights"][0]+sum(a*b for a,b in zip(model["weights"][1:],z))
    if linear>=0:
        q=math.exp(-linear);p=1/(1+q)
    else:
        q=math.exp(linear);p=q/(1+q)
    return p>=0.5,p


def percentile_ci(rows: list[float]) -> list[float]:
    rng=random.Random(12970101)
    draws=sorted(statistics.fmean([rows[rng.randrange(len(rows))] for _ in rows])
                 for _ in range(20_000))
    return [draws[499],draws[19_499]]


def run(smoke=False, recover_frozen_views=False) -> dict:
    prefix="M1297_smoke" if smoke else ("M1297_recovery" if recover_frozen_views else "M1297")
    paths={suffix:EXP/f"{prefix}_{suffix}" for suffix in
           ("source_freeze.json","views.json","progress.jsonl","model.json","summary.json")}
    if any(path.exists() for suffix,path in paths.items() if suffix!="views.json") or (
            not recover_frozen_views and paths["views.json"].exists()):
        raise SystemExit("M1297 output collision")
    if smoke and recover_frozen_views:
        raise SystemExit("smoke and frozen-view recovery are mutually exclusive")
    seed_sets={"smoke":list(SMOKE_SEEDS)} if smoke else {
        "train":list(TRAIN_SEEDS),"holdout":list(HOLDOUT_SEEDS)}
    frozen_path=EXP/"M1297_views.json"
    expected_views_hash="4378d6628d7af55289f6743a642bffd32097d1dbe9bf41a09047f2d9e045bdc9"
    if recover_frozen_views and sha(frozen_path)!=expected_views_hash:
        raise SystemExit("frozen M1297 public views hash mismatch")
    freeze_path=freeze(prefix,seed_sets,expected_views_hash if recover_frozen_views else None)
    lex=get_cached_lexicon(default_lexicon_path())
    if recover_frozen_views:
        shutil.copyfile(frozen_path,paths["views.json"])
        views_payload=json.loads(paths["views.json"].read_text(encoding="utf-8"))
        train_rows,holdout_rows=views_payload["train"],views_payload["holdout"]
        if ([r["seed"] for r in train_rows] != [12970001,12970002,12970003,12970004,12970005,12970007,12970008,12970009,12970011,12970013,12970014,12970015,12970016,12970017,12970018,12970019,12970021,12970022,12970023,12970024,12970025,12970026,12970027,12970028,12970029,12970030,12970031,12970032,12970033,12970034,12970035,12970036] or
                [r["seed"] for r in holdout_rows] != list(range(12970049,12970061))):
            raise SystemExit("frozen M1297 public view seed coverage mismatch")
        collection_wall=0.0
    else:
        collection_started=time.perf_counter()
        if smoke:
            rows,_=source.collect_views(lex,SMOKE_SEEDS,1)
            train_rows,holdout_rows=rows,[]
        else:
            train_rows,_=source.collect_views(lex,TRAIN_SEEDS,TRAIN_MAX)
            holdout_rows,_=source.collect_views(lex,HOLDOUT_SEEDS,HOLDOUT_MAX)
        collection_wall=time.perf_counter()-collection_started
        views_payload={"experiment":prefix,"train":train_rows,"holdout":holdout_rows,
                       "collection_wall_seconds":collection_wall}
        with paths["views.json"].open("x",encoding="utf-8",newline="\n") as f:
            json.dump(views_payload,f,indent=2);f.write("\n")
    if smoke:
        summary={"experiment":"M1297","status":"SMOKE_COLLECTION_ONLY",
                 "eligible_views":len(train_rows),"collection_wall_seconds":collection_wall,
                 "training_or_validation_performed":False,"strength_claim":False,
                 "source_freeze_sha256":sha(freeze_path)}
        with paths["summary.json"].open("x",encoding="utf-8",newline="\n") as f:
            json.dump(summary,f,indent=2);f.write("\n")
        print(json.dumps(summary,indent=2),flush=True)
        return summary
    if len(train_rows)<24 or len(holdout_rows)<8:
        summary={"experiment":"M1297","status":"INSUFFICIENT_DISJOINT_VIEWS",
                 "train_views":len(train_rows),"holdout_views":len(holdout_rows),
                 "model_fit":False,"strength_claim":False,
                 "collection_wall_seconds":collection_wall}
        with paths["summary.json"].open("x",encoding="utf-8",newline="\n") as f:
            json.dump(summary,f,indent=2);f.write("\n")
        print(json.dumps(summary,indent=2),flush=True)
        return summary

    pair_labels=[]
    all_views=train_rows+holdout_rows
    view_cells={}
    rollout_started=time.perf_counter()
    with paths["progress.jsonl"].open("x",encoding="utf-8",newline="\n") as stream:
        for vi,row in enumerate(all_views):
            split="train" if vi<len(train_rows) else "holdout"
            view,roots=view_move(row,lex)
            x=[b-a for a,b in zip(feature(view,roots["champion"]),feature(view,roots["max_score"]))]
            group={"split":split,"seed":row["seed"],"features":x,"worlds":{}}
            for wi in range(WORLDS):
                assignment_seed=int.from_bytes(hashlib.sha256(
                    f"M1297:assignment:{row['seed']}:{row['turn_index']}:{wi}".encode()).digest()[:8],"big")
                hidden,bag=rollout.physical_assignment(view.unseen,view.opponent_rack_size,assignment_seed)
                world_id=hashlib.sha256(f"M1297:world:{assignment_seed}".encode()).hexdigest()[:20]
                for policy in POLICIES:
                    pair={}
                    for root_name in ("champion","max_score"):
                        result=rollout.play_full_game(rollout.root_game(view),hidden,bag,
                                                      roots[root_name],policy,world_id)
                        source.replay_check(view,hidden,bag,policy,world_id,result)
                        pair[root_name]={"wdl":source.wdl_value(result["outcome"]),
                                         "spread":int(result["spread_actor_minus_opponent"]),
                                         "outcome":result["outcome"],"terminal":result["terminal"],
                                         "trace":result["public_action_trace"],
                                         "wall_ms":result["simulation_wall_ms"]}
                    pair["delta_wdl"]=pair["max_score"]["wdl"]-pair["champion"]["wdl"]
                    pair["delta_spread"]=pair["max_score"]["spread"]-pair["champion"]["spread"]
                    group["worlds"].setdefault(str(wi),{})[policy]=pair
                    record={"view_index":vi,"split":split,"seed":row["seed"],
                            "world_index":wi,"world_id":world_id,"policy":policy,
                            "champion":pair["champion"],"max_score":pair["max_score"],
                            "delta_wdl":pair["delta_wdl"],"delta_spread":pair["delta_spread"]}
                    stream.write(json.dumps(record,separators=(",",":"))+"\n")
                    stream.flush()
            view_cells[vi]=group
        # Re-run one frozen same-world cell to detect hidden nondeterminism.
        first=all_views[0]
        first_view,first_roots=view_move(first,lex)
        first_assignment=int.from_bytes(hashlib.sha256(
            f"M1297:assignment:{first['seed']}:{first['turn_index']}:0".encode()).digest()[:8],"big")
        first_hidden,first_bag=rollout.physical_assignment(
            first_view.unseen,first_view.opponent_rack_size,first_assignment)
        first_world=hashlib.sha256(f"M1297:world:{first_assignment}".encode()).hexdigest()[:20]
        repeated=rollout.play_full_game(rollout.root_game(first_view),first_hidden,first_bag,
                                        first_roots["champion"],POLICIES[0],first_world)
        source.replay_check(first_view,first_hidden,first_bag,POLICIES[0],first_world,repeated)
        first_pair=view_cells[0]["worlds"]["0"][POLICIES[0]]["champion"]
        if (repeated["outcome"]!=first_pair["outcome"] or
                int(repeated["spread_actor_minus_opponent"])!=int(first_pair["spread"]) or
                repeated["public_action_trace"]!=first_pair["trace"]):
            raise RuntimeError("M1297 same-world replay was nondeterministic")
        rollout_wall=time.perf_counter()-rollout_started

    train_examples=[]
    for vi in range(len(train_rows)):
        group=view_cells[vi]
        ds={p:statistics.fmean([group["worlds"][str(w)][p]["delta_wdl"] for w in range(WORLDS)]) for p in POLICIES}
        if ds[POLICIES[0]]!=0 and ds[POLICIES[1]]!=0 and (ds[POLICIES[0]]>0)==(ds[POLICIES[1]]>0):
            train_examples.append({"seed":group["seed"],"x":group["features"],
                                   "y":int(ds[POLICIES[0]]>0),"deltas":ds})
    class_counts={"champion":sum(1 for x in train_examples if x["y"]==0),
                  "max_score":sum(1 for x in train_examples if x["y"]==1)}
    if len(train_examples)<20 or min(class_counts.values())<6:
        summary={"experiment":"M1297","status":"INSUFFICIENT_STABLE_TRAIN_LABELS",
                 "train_views":len(train_rows),"holdout_views":len(holdout_rows),
                 "stable_train_labels":len(train_examples),"class_counts":class_counts,
                 "rollout_wall_seconds":rollout_wall,"model_fit":False,
                 "strength_claim":False}
        with paths["summary.json"].open("x",encoding="utf-8",newline="\n") as f:
            json.dump(summary,f,indent=2);f.write("\n")
        print(json.dumps(summary,indent=2),flush=True)
        return summary

    train_started=time.perf_counter()
    model=fit_logistic([e["x"] for e in train_examples],[e["y"] for e in train_examples])
    train_seconds=time.perf_counter()-train_started
    with paths["model.json"].open("x",encoding="utf-8",newline="\n") as f:
        json.dump({"feature_names":FEATURE_NAMES,"model":model,"stable_train_labels":len(train_examples),
                   "class_counts":class_counts,"training_seeds":[e["seed"] for e in train_examples]},f,indent=2);f.write("\n")
    prediction_started=time.perf_counter()
    predictions={}
    for vi in range(len(train_rows),len(all_views)):
        group=view_cells[vi]
        choose,prob=predict(model,group["features"])
        predictions[vi]={"choose_max_score":choose,"probability":prob,
                         "features":group["features"]}
    predict_seconds=time.perf_counter()-prediction_started

    policy_metrics={}
    for policy in POLICIES:
        cluster_deltas=[];spread_deltas=[];switches=0
        for vi in range(len(train_rows),len(all_views)):
            group=view_cells[vi]
            choose=predictions[vi]["choose_max_score"]
            switches+=int(choose)
            wdls=[];spreads=[]
            for wi in range(WORLDS):
                pair=group["worlds"][str(wi)][policy]
                wdls.append(pair["delta_wdl"] if choose else 0.0)
                spreads.append(pair["delta_spread"] if choose else 0.0)
            cluster_deltas.append(statistics.fmean(wdls))
            spread_deltas.append(statistics.fmean(spreads))
        ci=percentile_ci(cluster_deltas)
        policy_metrics[policy]={"mean_heldout_delta_wdl":statistics.fmean(cluster_deltas),
                                "cluster_bootstrap_95_ci":ci,
                                "mean_heldout_delta_spread":statistics.fmean(spread_deltas),
                                "spread_ci95":percentile_ci(spread_deltas),
                                "switches":switches,"view_deltas":cluster_deltas}
    pass_gate=(all(policy_metrics[p]["mean_heldout_delta_wdl"]>=0.05 and
                   policy_metrics[p]["cluster_bootstrap_95_ci"][0]>0 and
                   policy_metrics[p]["switches"]>=3 for p in POLICIES))
    summary={"experiment":"M1297","status":"COMPLETE_DISJOINT_PAIRWISE_PILOT",
             "train_views":len(train_rows),"holdout_views":len(holdout_rows),
             "stable_train_labels":len(train_examples),"class_counts":class_counts,
             "collection_wall_seconds":collection_wall,"rollout_wall_seconds":rollout_wall,
             "training_seconds":train_seconds,"prediction_seconds":predict_seconds,
             "heldout_by_policy":policy_metrics,"advance_to_prototype":pass_gate,
             "integrity":"PASS","integrity_errors":[],
             "strength_claim":False,"model_sha256":sha(paths["model.json"]),
             "views_sha256":sha(paths["views.json"]),"progress_sha256":sha(paths["progress.jsonl"]),
             "source_freeze_sha256":sha(freeze_path)}
    with paths["summary.json"].open("x",encoding="utf-8",newline="\n") as f:
        json.dump(summary,f,indent=2,allow_nan=False);f.write("\n")
    print(json.dumps({k:v for k,v in summary.items() if k!="heldout_by_policy"}|
                     {"heldout_by_policy":{p:{k:v for k,v in d.items() if k!="view_deltas"}
                                           for p,d in policy_metrics.items()}},indent=2),flush=True)
    return summary


if __name__=="__main__":
    run(smoke="--smoke" in sys.argv[1:],recover_frozen_views="--recover-frozen-views" in sys.argv[1:])
