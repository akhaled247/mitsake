"""Exact parity and paired latency check for streaming native softmax."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from scrabble_engine import native_bridge
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scrabble_engine.opponent_belief import update_rack_posterior
from scripts.m312_posterior_phase_audit import _prior_move,_view
from scripts.m310_candidate_audit import _with_zero_streaks
from scripts.m315_ex279_timing_gate import _seed


def _nearest(values,f):
    x=sorted(values);return x[min(len(x)-1,int(f*len(x)))] if x else None


def audit(trace:Path,output:Path,lexicon_path:str,compare_compact:bool=False):
    games=defaultdict(list)
    for line in trace.open(encoding="utf-8"):
        r=json.loads(line);games[(int(r["seed"]),int(r["game_index"]))].append(r)
    lex=get_cached_lexicon(lexicon_path); selected=[]
    for (seed,game),raw in sorted(games.items()):
        rows=_with_zero_streaks(sorted(raw,key=lambda x:int(x["turn_index"])))
        for i,r in enumerate(rows):
            if r.get("agent_id")=="macondo-simming" and r.get("move_kind")=="play" and i>0 and rows[i-1].get("agent_id")=="search" and i+1<len(rows) and rows[i+1].get("agent_id")=="search":
                selected.append((seed,game,r,rows[i-1],rows[i+1]));break
    rows_out=[];errors=[];original=native_bridge.native_softmax_action_probabilities
    try:
        for pos,(seed,game,reply,previous_row,current_row) in enumerate(selected):
            previous=_view(previous_row,lex);current=_view(current_row,lex);move=_prior_move(previous_row,previous,lex)
            seed_rng=_seed(seed,game,int(reply["turn_index"]))
            def run(streaming):
                calls=[]
                if compare_compact:
                    target=native_bridge.native_softmax_action_probabilities_streaming
                else:
                    target=native_bridge.native_softmax_action_probabilities_streaming if streaming else original
                def measured(*args,**kwargs):
                    if compare_compact:
                        kwargs["compact_dedup"]=streaming
                    elif streaming:
                        kwargs["compact_dedup"]=False
                    t=time.perf_counter();value=target(*args,**kwargs);elapsed=(time.perf_counter()-t)*1000
                    calls.append({"elapsed_ms":elapsed,"values":value});return value
                native_bridge.native_softmax_action_probabilities=measured
                try:
                    t=time.perf_counter()
                    posterior=update_rack_posterior(previous,move,current,
                        rng=random.Random(seed_rng),particle_budget=64,temperature=3.0,
                        normalized_softmax=True,batch_normalized_softmax=True)
                    wall=(time.perf_counter()-t)*1000
                finally:native_bridge.native_softmax_action_probabilities=original
                return posterior,calls,wall
            if pos%2==0:
                old,old_calls,old_wall=run(False);new,new_calls,new_wall=run(True)
            else:
                new,new_calls,new_wall=run(True);old,old_calls,old_wall=run(False)
            try:
                old_values=old_calls[0]["values"];new_values=new_calls[0]["values"]
                counts_equal=[a[1]==b[1] for a,b in zip(old_values,new_values,strict=True)]
                errors_p=[abs(a[0]-b[0]) for a,b in zip(old_values,new_values,strict=True)]
                parity=(len(old_values)==64 and len(new_values)==64 and all(counts_equal)
                    and max(errors_p,default=0.0)<=1e-12
                    and old.updated==new.updated and old.fallback_reason==new.fallback_reason
                    and len(old.particles)==len(new.particles)
                    and dict(old.particles).keys()==dict(new.particles).keys()
                    and max((abs(dict(old.particles)[k]-dict(new.particles)[k]) for k in dict(old.particles)),default=0.0)<=1e-12
                    and abs(old.effective_sample_size-new.effective_sample_size)<=1e-12)
                rows_out.append({"seed":seed,"game_index":game,"reply_turn_index":int(reply["turn_index"]),
                    "order":"old_then_stream" if pos%2==0 else "stream_then_old",
                    "old_native_ms":old_calls[0]["elapsed_ms"],"stream_native_ms":new_calls[0]["elapsed_ms"],
                    "old_update_ms":old_wall,"stream_update_ms":new_wall,
                    "max_probability_abs_error":max(errors_p,default=0.0),
                    "legal_counts_equal":all(counts_equal),"parity":parity,
                    "old_ess":old.effective_sample_size,"stream_ess":new.effective_sample_size,
                    "fallback":old.fallback_reason or new.fallback_reason})
            except Exception as exc: errors.append({"seed":seed,"error":f"{type(exc).__name__}: {exc}"})
    finally:native_bridge.native_softmax_action_probabilities=original
    old_t=[x["old_native_ms"] for x in rows_out];new_t=[x["stream_native_ms"] for x in rows_out]
    speed=[(a-b)/a for a,b in zip(old_t,new_t) if a>0]
    all_parity=len(rows_out)==20 and all(x["parity"] for x in rows_out) and not errors
    report={"schema_version":1,"experiment_id":"M-329" if compare_compact else "M-328",
        "purpose":"Exact streaming likelihood parity/timing; no strength claim",
        "trace_path":str(trace),"trace_sha256":hashlib.sha256(trace.read_bytes()).hexdigest(),
        "selected_positions":len(selected),"completed_pairs":len(rows_out),"errors":errors,
        "exact_parity_all_20":all_parity,"median_speedup_fraction":statistics.median(speed) if speed else None,
        "old_native_ms":{"median":statistics.median(old_t) if old_t else None,"p90":_nearest(old_t,.9),"max":max(old_t) if old_t else None},
        "stream_native_ms":{"median":statistics.median(new_t) if new_t else None,"p90":_nearest(new_t,.9),"max":max(new_t) if new_t else None},
        "screen_passed":all_parity and statistics.median(speed)>=.15 and _nearest(new_t,.9)<=_nearest(old_t,.9),"states":rows_out}
    output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8");return report


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--turn-jsonl",type=Path,required=True)
    p.add_argument("--output-json",type=Path,required=True);p.add_argument("--lexicon",default=str(default_lexicon_path()))
    p.add_argument("--compare-compact",action="store_true")
    a=p.parse_args();r=audit(a.turn_jsonl,a.output_json,a.lexicon,a.compare_compact);print(json.dumps({k:v for k,v in r.items() if k!="states"},indent=2));return 0 if r["screen_passed"] else 1

if __name__=="__main__":raise SystemExit(main())
