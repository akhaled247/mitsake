"""M326 grouped live-reply audit for compact top-K softmax denominators."""

from __future__ import annotations

import argparse
from collections import Counter
import json
import math
import random
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))

from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scrabble_engine.moves import Move
from scrabble_engine.native_bridge import native_softmax_action_probabilities_topk
from scrabble_engine.rules import Placement,score_placements
from scrabble_engine.tiles import Tile
from scripts.m310_candidate_audit import _actual_key,_public_unseen,_rack,_with_zero_streaks
from scripts.m314_live_reply_likelihood import _conditioning_mass,_raw_score,_reply_seed,_sample_conditional_rack


def _ci(values,seed):
    rng=random.Random(seed); means=sorted(statistics.mean(rng.choice(values) for _ in values) for _ in range(10000))
    return [means[250],means[9749]]


def audit(trace_path:Path, exact_path:Path, output_path:Path, lexicon_path:str, cap:float,
          include_observed_if_outside:bool=True):
    exact=json.loads(exact_path.read_text(encoding="utf-8"))
    exact_rows={(int(r["seed"]),int(r["game_index"]),int(r["turn_index"])):r for r in exact["reply_likelihoods"]}
    games=defaultdict(list)
    for line in trace_path.open(encoding="utf-8"):
        row=json.loads(line);games[(int(row["seed"]),int(row["game_index"]))].append(row)
    lex=get_cached_lexicon(lexicon_path); results=[]; errors=[]; start=time.perf_counter()
    for (seed,game),raw in sorted(games.items()):
        rows=_with_zero_streaks(sorted(raw,key=lambda r:int(r["turn_index"])))
        for i,row in enumerate(rows):
            if row.get("agent_id")!="macondo-simming" or i==0 or rows[i-1].get("agent_id")!="search": continue
            if row.get("move_kind")!="play" or i+1>=len(rows) or rows[i+1].get("agent_id")!="search": continue
            if time.perf_counter()-start>=cap: break
            key=(seed,game,int(row["turn_index"]))
            try:
                boardrow=row["board_before"]
                from scripts.m310_candidate_audit import _board
                board=_board(boardrow); move_key=_actual_key(row)
                placements=[Placement(r,c,l,b) for r,c,l,b in move_key]
                scored=score_placements(board,placements,lex)
                if scored.score!=_raw_score(row): raise ValueError("observed move score mismatch")
                observed=Move(kind="play",placements=tuple(placements),score=scored.score,
                    words=scored.words,main_word=scored.main_word,direction=scored.direction,
                    row=scored.row,col=scored.col)
                own=_rack(rows[i+1]["acting_rack_before"])
                pool=_public_unseen(boardrow,own); rack_size=int(row["rack_sizes_before"][int(row["player"])])
                required=Counter("?" if blank else letter for _,_,letter,blank in move_key)
                mass=_conditioning_mass(pool,required,rack_size)
                # Use a single advancing RNG stream, matching M314's per-reply prefix.
                rr=random.Random(_reply_seed(seed,int(row["turn_index"])))
                racks=[_sample_conditional_rack(pool,required,rack_size,rr) for _ in range(64)]
                per_k={}
                for k in (32,64,128):
                    t=time.perf_counter()
                    probs=native_softmax_action_probabilities_topk(
                        board,racks,observed,lex,3.0,k,
                        include_observed_if_outside=include_observed_if_outside)
                    elapsed=(time.perf_counter()-t)*1000
                    mean=statistics.mean(p for p,_,_ in probs)
                    per_k[str(k)]={"log_probability":math.log(mass)+math.log(max(mean,1e-300)),
                        "mean_probability":mean,"native_ms":elapsed,
                        "mean_retained":statistics.mean(n for _,n,_ in probs),
                        "observed_in_top_fraction":statistics.mean(hit for *_,hit in probs)}
                exact_lp=float(exact_rows[key]["log_probability_by_temperature"]["3"])
                results.append({"seed":seed,"game_index":game,"turn_index":key[2],
                    "exact_log_probability_tau3":exact_lp,"topk":per_k})
            except Exception as exc:
                errors.append({"seed":seed,"game_index":game,"turn_index":key[2],
                    "error":f"{type(exc).__name__}: {exc}"})
        if time.perf_counter()-start>=cap: break
    bygame=defaultdict(list)
    for r in results: bygame[(r["seed"],r["game_index"])].append(r)
    summaries={}
    for k in (32,64,128):
        deltas=[];folds=[]
        if len(results)==218 and len(bygame)==20:
            for gamekey,group in bygame.items():
                d=statistics.mean(r["topk"][str(k)]["log_probability"]-r["exact_log_probability_tau3"] for r in group)
                deltas.append(d);folds.append({"game":gamekey,"replies":len(group),"delta_per_reply":d})
        ci=_ci(deltas,32600+k) if deltas else None
        summaries[str(k)]={"mean_delta_per_reply":statistics.mean(deltas) if deltas else None,
            "game_bootstrap_ci95":ci,"folds_no_worse_than_minus_005":sum(v>=-.05 for v in deltas),
            "median_native_ms_per_reply":statistics.median([r["topk"][str(k)]["native_ms"] for r in results]) if results else None,
            "p90_native_ms_per_reply":sorted([r["topk"][str(k)]["native_ms"] for r in results])[min(len(results)-1,int(.9*len(results)))] if results else None,
            "folds":folds}
    report={"schema_version":1,"experiment_id":"M-326" if include_observed_if_outside else "M-327",
        "include_observed_if_outside":include_observed_if_outside,
        "purpose":"Compact denominator likelihood/runtime screen; discovery only",
        "trace_path":str(trace_path),"exact_reference":str(exact_path),"worlds":64,"temperature":3.0,
        "selected_replies":218,"evaluated_replies":len(results),"represented_games":len(bygame),
        "complete":len(results)==218 and len(bygame)==20 and not errors,"errors":errors,
        "budgets":summaries,"wall_seconds":time.perf_counter()-start,"replies":results}
    output_path.parent.mkdir(parents=True,exist_ok=True);output_path.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--turn-jsonl",type=Path,required=True)
    p.add_argument("--exact-json",type=Path,required=True);p.add_argument("--output-json",type=Path,required=True)
    p.add_argument("--lexicon",default=str(default_lexicon_path()));p.add_argument("--wall-cap-seconds",type=float,default=14400)
    p.add_argument("--strict-topk-policy",action="store_true",help="assign zero probability to observed actions outside the top-K set")
    a=p.parse_args();r=audit(a.turn_jsonl,a.exact_json,a.output_json,a.lexicon,a.wall_cap_seconds,
        include_observed_if_outside=not a.strict_topk_policy)
    print(json.dumps({k:v for k,v in r.items() if k!="replies"},indent=2));return 0 if r["complete"] else 1


if __name__=="__main__":raise SystemExit(main())
