"""M605 fresh-cohort, label-blind rack-posterior action-support study."""
from __future__ import annotations

import argparse, hashlib, json, math, random, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
sys.path.insert(0, str(ENGINE)); sys.path.insert(0, str(ENGINE / "scripts"))
import m569_posterior_blend_vs_uniform as m569
from scrabble_engine.board import Board
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import native_softmax_action_probabilities_streaming
from scrabble_engine.opponent_belief import update_rack_posterior, update_resample_move_rack_posterior
from scrabble_engine.tiles import Tile

EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
TURNS = EXP / "bench-external/M-605_macondo_simming_20270373_40games_turns.jsonl"
PREDICTIONS = EXP / "M-605_prediction_rows.jsonl"
PREDICTION_FREEZE = EXP / "M-605_prediction_freeze.json"
SCORING_FREEZE = EXP / "M-605_scoring_freeze.json"
ANALYSIS_FREEZE = EXP / "M-605_analysis_source_freeze.json"
RESULTS = EXP / "M-605_results.json"
PARTICLES, TEMPERATURE = 64, 4.0

def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def verify_manifest(path):
    manifest=json.loads(path.read_text(encoding="utf-8"))
    for item in manifest["files"]:
        source=ROOT/item["path"]
        if digest(source)!=item["sha256"] or source.stat().st_size!=item["bytes"]:
            raise AssertionError(("frozen source mismatch",item["path"]))
    return manifest
def board_from_rows(rows):
    b=Board()
    for r,line in enumerate(rows):
        for c,ch in enumerate(line):
            if ch != ".": b.place(r,c,Tile(ch.upper(),ch.islower()))
    return b
def counter_tokens(counter): return [t for t in sorted(counter) for _ in range(counter[t])]
def tokens_to_rack(tokens): return tuple(Tile("?",True) if t=="?" else Tile(t.upper(),t.islower()) for t in tokens)
def draw_likelihood(unseen,rack,drawn):
    bag=unseen.copy(); bag.subtract(Counter(rack))
    if any(x<0 for x in bag.values()) or any(drawn[t]>bag[t] for t in drawn): return 0.0
    n=sum(bag.values()); k=sum(drawn.values())
    if k>n:return 0.0
    return math.prod(math.comb(bag[t],v) for t,v in drawn.items())/math.comb(n,k) if k else 1.0
def condition_particles(posterior, unseen, drawn, seed):
    vals=[]
    for rack,w in posterior.particles:
        like=draw_likelihood(unseen,rack,drawn); z=float(w)*like
        if z>0: vals.append((list(rack),z))
    total=sum(w for _,w in vals)
    if total: return [(r,w/total) for r,w in vals]
    return []
def uniform_racks(unseen,size,seed):
    pool=counter_tokens(unseen); rng=random.Random(seed)
    return [sorted(rng.sample(pool,size)) for _ in range(PARTICLES)]
def replay_integrity(by_game, lexicon):
    reports=[]
    for gi in range(40):
        records=sorted(by_game[gi],key=lambda x:int(x["turn_index"])); seed=20270373+gi
        if [int(x["turn_index"]) for x in records]!=list(range(len(records))): raise AssertionError(("turn sequence",seed))
        game=m569.Game.new(lexicon,seed=seed); seat=int(records[0]["search_seat"])
        for row in records:
            if (game.turn!=int(row["player"]) or game.scores!=row["scores_before"] or m569.board_rows(game)!=row["board_before"]
                or len(game.bag)!=int(row["bag_count_before"]) or [len(r) for r in game.racks]!=row["rack_sizes_before"]):
                raise AssertionError(("pre-state mismatch",seed,row["turn_index"]))
            player=int(row["player"])
            if player==seat:
                if "acting_rack_before" in row: raise AssertionError(("search rack leakage",seed,row["turn_index"]))
            else:
                rack=Counter("?" if t.is_blank else t.letter for t in game.racks[player])
                from scrabble_engine.tiles import rack_token
                if row.get("acting_rack_before")!=rack_token(game.racks[player]): raise AssertionError(("Macondo rack mismatch",seed,row["turn_index"]))
            game.apply(m569.move_from_row(row))
            if (m569.board_rows(game)!=row["board_after"] or game.scores!=row["scores_after"]
                or len(game.bag)!=int(row["bag_count_after"]) or [len(r) for r in game.racks]!=row["rack_sizes_after"]):
                raise AssertionError(("post-state mismatch",seed,row["turn_index"]))
        if not game.over: raise AssertionError(("incomplete game",seed))
        reports.append({"seed":seed,"turn_rows":len(records),"terminal":True,"end_reason":game.end_reason})
    return {"games":reports,"game_count":len(reports),"turn_rows":sum(x["turn_rows"] for x in reports)}

def predict():
    analysis_manifest=verify_manifest(ANALYSIS_FREEZE)
    rows=[json.loads(s) for s in TURNS.read_text(encoding="utf-8").splitlines() if s]
    by_game=defaultdict(list)
    for row in rows: by_game[int(row["game_index"])].append(row)
    if sorted(by_game)!=list(range(40)): raise AssertionError("expected 40 games")
    lex=get_cached_lexicon(str(default_lexicon_path()))
    audit=replay_integrity(by_game,lex)
    predictions=[]
    for gi in range(40):
        rec=by_game[gi]; seed=20270373+gi
        game=m569.Game.new(lex,seed=seed); seat=int(rec[0]["search_seat"])
        plays=0; prev_view=prev_move=prev_search=prev_row=None; selected=False
        for ti,row in enumerate(rec):
            view=game.public_view()
            eligible=(not selected and game.turn==seat and plays>=5 and len(game.bag)>=25
                and prev_row is not None and int(prev_row["player"])!=seat and prev_row["move_kind"]=="play"
                and prev_search is not None and prev_move is not None and prev_move.kind=="play"
                and 1<=len(prev_move.placements)<=6 and ti+1<len(rec))
            move=m569.move_from_row(row)
            if eligible:
                rngseed=seed*1009+int(row["turn_index"])
                ctrl=update_rack_posterior(prev_view,prev_move,view,rng=random.Random(rngseed),particle_budget=64,
                    temperature=4.0,normalized_softmax=True,batch_normalized_softmax=True,
                    max_inference_seconds=.5,inference_batch_size=64,deadline_aware_batch=True)
                trt=update_resample_move_rack_posterior(prev_view,prev_move,view,rng=random.Random(rngseed),
                    particle_budget=64,temperature=4.0,move_proposals_per_particle=1,inference_budget_seconds=.5)
                prior_unseen=Counter(view.unseen); before=Counter(t.token() for t in game.bag)
                game.apply(move); drawn=before-Counter(t.token() for t in game.bag)
                target_view=game.public_view(seat); target=rec[ti+1]
                if int(target["player"])==seat or target["board_before"]!=m569.board_rows(game):
                    raise AssertionError(("target transition mismatch",gi,ti))
                cp=condition_particles(ctrl,prior_unseen,drawn,rngseed+1)
                tp=condition_particles(trt,prior_unseen,drawn,rngseed+2)
                ur=uniform_racks(target_view.unseen,target_view.opponent_rack_size,rngseed+3)
                if not ctrl.updated or not cp: cp=[(x,1/PARTICLES) for x in uniform_racks(target_view.unseen,target_view.opponent_rack_size,rngseed+4)]
                if not trt.updated or not tp: tp=[(x,1/PARTICLES) for x in uniform_racks(target_view.unseen,target_view.opponent_rack_size,rngseed+5)]
                predictions.append({"game_index":gi,"seed":seed,"source_search_turn":int(row["turn_index"]),
                    "target_turn":int(target["turn_index"]),"search_seat":seat,"board_rows":m569.board_rows(game),
                    "control":[{"rack":r,"weight":w} for r,w in cp],"treatment":[{"rack":r,"weight":w} for r,w in tp],
                    "uniform":ur,"control_updated":bool(ctrl.updated),"treatment_updated":bool(trt.updated),
                    "control_fallback":ctrl.fallback_reason,"treatment_fallback":trt.fallback_reason,
                    "control_ess":float(ctrl.effective_sample_size),"treatment_ess":float(trt.effective_sample_size),
                    "control_ms":float(ctrl.sampling_seconds*1000),"treatment_ms":float(trt.sampling_seconds*1000),
                    "treatment_complete":bool(trt.resample_move_complete),"treatment_unique":int(trt.resample_move_unique_after),
                    "predictor_read_target_action":False})
                selected=True
            else: game.apply(move)
            if int(row["player"])==seat:
                if move.kind=="play":plays+=1
                prev_view,prev_move,prev_search=view,move,row
            prev_row=row
    if len(predictions)<30: raise RuntimeError(f"only {len(predictions)} predictions")
    PREDICTIONS.write_text("".join(json.dumps(x,sort_keys=True)+"\n" for x in predictions),encoding="utf-8")
    freeze={"experiment_id":"M-605","status":"PREDICTIONS_FROZEN_BEFORE_TARGET_LABEL_SCORING",
        "source_turn_sha256":digest(TURNS),"analysis_source_freeze_sha256":digest(ANALYSIS_FREEZE),
        "prediction_rows_sha256":digest(PREDICTIONS),"prediction_rows":len(predictions),
        "replay_integrity":audit,"prediction_code_sha256":digest(Path(__file__)),"target_action_used_by_predictor":False,
        "temperature":4.0,"particles":64,"inference_budget_ms":500,"treatment_proposals_per_particle":1}
    PREDICTION_FREEZE.write_text(json.dumps(freeze,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"frozen_rows":len(predictions),"prediction_sha256":freeze["prediction_rows_sha256"],"replay_games":audit["game_count"]}))

def score():
    verify_manifest(SCORING_FREEZE)
    freeze=json.loads(PREDICTION_FREEZE.read_text(encoding="utf-8"))
    if digest(TURNS)!=freeze["source_turn_sha256"] or digest(PREDICTIONS)!=freeze["prediction_rows_sha256"]: raise AssertionError("prediction changed")
    turns=[json.loads(s) for s in TURNS.read_text(encoding="utf-8").splitlines() if s]; by=defaultdict(dict)
    for r in turns:by[int(r["game_index"])][int(r["turn_index"])]=r
    lex=get_cached_lexicon(str(default_lexicon_path())); data=[]; targets=[]
    for p in map(json.loads,PREDICTIONS.read_text(encoding="utf-8").splitlines()):
        target=by[p["game_index"]][p["target_turn"]]
        if int(target["player"])==p["search_seat"] or target["move_kind"]!="play":continue
        board=board_from_rows(p["board_rows"]); actual=m569.move_from_row(target)
        probs={}
        for arm in ("control","treatment","uniform"):
            racks=p[arm]; weighted=arm!="uniform"
            racklist=[x["rack"] for x in racks] if weighted else racks
            weights=[float(x["weight"]) for x in racks] if weighted else [1/len(racks)]*len(racks)
            native=native_softmax_action_probabilities_streaming(board,[tokens_to_rack(x) for x in racklist],actual,lex,4.0,compact_dedup=False)
            probs[arm]=sum(w*float(v[0]) for w,v in zip(weights,native,strict=True))
        # Phase 1 retains only support bits; likelihood summaries remain unopened
        # unless the preregistered support and runtime gates pass.
        data.append({"game_index":p["game_index"],"target_turn":p["target_turn"],
            "control_supported":probs["control"]>0,"treatment_supported":probs["treatment"]>0,
            "uniform_supported":probs["uniform"]>0,"control_ess":p["control_ess"],"treatment_ess":p["treatment_ess"],
            "control_ms":p["control_ms"],"treatment_ms":p["treatment_ms"],"control_fallback":p["control_fallback"],
            "treatment_fallback":p["treatment_fallback"],"treatment_complete":p["treatment_complete"],"treatment_unique":p["treatment_unique"]})
        targets.append((p, target))
    if len(data)<30: raise RuntimeError(f"only {len(data)} target plays")
    games=sorted({x["game_index"] for x in data})
    ts=statistics.fmean(x["treatment_supported"] for x in data); cs=statistics.fmean(x["control_supported"] for x in data)
    median_ms=statistics.median(x["treatment_ms"] for x in data)
    gate=ts>=.70 and ts-cs>=.15 and median_ms<=500
    likelihood_opened=bool(gate and cs>=.70)
    mean_delta=ci=None; positive=negative=False
    if likelihood_opened:
        deltas={g:[] for g in games}
        for p,target in targets:
            board=board_from_rows(p["board_rows"]); actual=m569.move_from_row(target); probs={}
            for arm in ("control","treatment"):
                hypotheses=p[arm]; racks=[x["rack"] for x in hypotheses]
                weights=[float(x["weight"]) for x in hypotheses]
                native=native_softmax_action_probabilities_streaming(board,[tokens_to_rack(x) for x in racks],actual,lex,4.0,compact_dedup=False)
                probs[arm]=sum(w*float(v[0]) for w,v in zip(weights,native,strict=True))
            deltas[p["game_index"]].append(math.log(max(probs["treatment"],1e-300))-math.log(max(probs["control"],1e-300)))
        gm=np.array([statistics.fmean(deltas[g]) for g in games]); rng=np.random.default_rng(605)
        boot=np.array([rng.choice(gm,len(gm),replace=True).mean() for _ in range(20000)])
        ci=[float(x) for x in np.quantile(boot,[.025,.975])]; mean_delta=float(gm.mean())
        positive=ci[0]>.05; negative=ci[1]<=0
    result={"experiment_id":"M-605","status":"COMPLETE","interpretation":"fresh-cohort predictive mechanism test; no strength inference",
        "prediction_freeze_sha256":digest(PREDICTION_FREEZE),"eligible_games":len(games),"eligible_target_plays":len(data),
        "control_support_rate":cs,"treatment_support_rate":ts,"uniform_support_rate":statistics.fmean(x["uniform_supported"] for x in data),
        "support_delta_treatment_minus_control":ts-cs,"control_median_inference_ms":statistics.median(x["control_ms"] for x in data),
        "treatment_median_inference_ms":median_ms,"treatment_mean_ess":statistics.fmean(x["treatment_ess"] for x in data),
        "treatment_update_rate":statistics.fmean(x["treatment_fallback"] is None for x in data),
        "treatment_complete_rate":statistics.fmean(x["treatment_complete"] for x in data),
        "treatment_mean_unique_particles":statistics.fmean(x["treatment_unique"] for x in data),
        "support_gate_pass":gate,"likelihood_analyzed":likelihood_opened,
        "treatment_minus_control_mean_nats_per_play":mean_delta,"game_cluster_bootstrap_ci95":ci,
        "registered_predictive_gate":positive,"registered_rejection_gate":negative,
        "state_rows":data,"strength_inference":False,"default_change_authorized":False}
    RESULTS.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:result[k] for k in ("status","eligible_target_plays","control_support_rate","treatment_support_rate","uniform_support_rate","treatment_median_inference_ms","support_gate_pass","likelihood_analyzed","treatment_minus_control_mean_nats_per_play","game_cluster_bootstrap_ci95")}))

if __name__=="__main__":
    ap=argparse.ArgumentParser();g=ap.add_mutually_exclusive_group(required=True);g.add_argument("--predict",action="store_true");g.add_argument("--score",action="store_true");a=ap.parse_args();predict() if a.predict else score()
