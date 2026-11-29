"""M761 same-position fixed-root allocator latency diagnostic."""
from __future__ import annotations
import argparse, hashlib, json, math, os, platform, statistics, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT.parent
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
os.environ["SCRABBLE_ENGINE"]="rust"
os.environ["MITSAKE_SEARCH_PARALLEL_WORKERS"]="16"
from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.search_sampling import stable_candidate_id
ARMS=("parallel_uniform_fixed12","parallel_paired_sequential_halving")
SEEDS=tuple(range(910000,910040))
def sha(path:Path)->str:
 h=hashlib.sha256(); h.update(path.read_bytes()); return h.hexdigest()
def run_one(lex,seed,arm):
 game=Game.new(lex,seed=seed)
 agent=SearchAgent(seed=seed,candidates=12,trials=8,rollout_depth=2,rollout_depth_ms_cap=6000.0,exact_endgame=False,candidate_pool="equity_score_union",depth2_objective="spread",depth2_transition="legacy",search_parallel_rollouts=True,search_parallel_root_policy="legacy_fixed",search_depth2_allocator=arm)
 t0=time.perf_counter(); c0=time.process_time(); move=agent.choose(game.public_view()); cpu=time.process_time()-c0; wall=time.perf_counter()-t0
 game.apply(move)
 stats=agent.last_stats; record=agent.depth2_decision_budget_records[-1]
 return {"wall_seconds":wall,"process_cpu_seconds":cpu,"move_id":stable_candidate_id(move),"root_ids":list(stats.depth2_candidate_root_ids),"visits":list(stats.depth2_candidate_visits),"root_visits":list(stats.parallel_root_visits),"full":stats.depth2_trials_full,"fallback":stats.depth2_trials_fallback_depth1,"cap_hit":bool(stats.depth2_cap_hit),"worker_jobs":list(stats.parallel_worker_jobs),"active":bool(record.get("allocator_active")),"requested_calls":int(record.get("requested_calls",0))}
def main():
 ap=argparse.ArgumentParser(); ap.add_argument("--out",type=Path,required=True); a=ap.parse_args()
 lex=get_cached_lexicon(str(default_lexicon_path()))
 # Warm native/runtime paths outside the registered 40-position sample.
 for s in (909000,909001):
  order=ARMS if s==909000 else tuple(reversed(ARMS))
  for arm in order: run_one(lex,s,arm)
 pairs=[]
 for index,seed in enumerate(SEEDS):
  order=ARMS if index%2==0 else tuple(reversed(ARMS)); rows={}
  for arm in order: rows[arm]=run_one(lex,seed,arm)
  u=rows["parallel_uniform_fixed12"]; p=rows["parallel_paired_sequential_halving"]
  valid=(len(u["root_ids"])==12 and u["root_ids"]==p["root_ids"] and u["active"] and p["active"] and u["requested_calls"]==p["requested_calls"]==96 and u["full"]==p["full"]==96 and u["fallback"]==p["fallback"]==0 and not u["cap_hit"] and not p["cap_hit"] and sum(u["visits"])==sum(p["visits"])==96 and sorted(u["visits"])==[8]*12 and sorted(p["visits"])==[2]*6+[6]*3+[14]+[26]*2 and len(u["worker_jobs"])==len(p["worker_jobs"])==16 and sum(u["worker_jobs"])==sum(p["worker_jobs"])==96)
  pairs.append({"seed":seed,"order":list(order),"valid":valid,"root_ids_match":u["root_ids"]==p["root_ids"],"uniform":u,"paired":p,"wall_ratio_paired_over_uniform":p["wall_seconds"]/u["wall_seconds"],"cpu_ratio_paired_over_uniform":p["process_cpu_seconds"]/u["process_cpu_seconds"]})
 valid_pairs=[x for x in pairs if x["valid"]]
 def summary(key):
  xs=[x[key] for x in valid_pairs]
  return {"n":len(xs),"mean":statistics.mean(xs) if xs else None,"median":statistics.median(xs) if xs else None,"geometric_mean":math.exp(statistics.mean(math.log(v) for v in xs)) if xs and all(v>0 for v in xs) else None}
 out={"experiment_id":"M-761","status":"MECHANISM_DIAGNOSTIC_COMPLETE" if len(valid_pairs)>=24 else "INCONCLUSIVE_FEASIBILITY","strength_claim":False,"valid_pairs":len(valid_pairs),"invalid_pairs":40-len(valid_pairs),"wall_ratio_summary":summary("wall_ratio_paired_over_uniform"),"cpu_ratio_summary":summary("cpu_ratio_paired_over_uniform"),"pairs":pairs,"runtime":{"platform":platform.platform(),"python":sys.version,"logical_cpus":os.cpu_count(),"allocator_source_sha256":sha(ROOT/"scrabble_engine"/"agents.py"),"native_source_sha256":sha(ROOT/"scrabble_native"/"src"/"search.rs"),"lexicon_sha256":sha(default_lexicon_path())}}
 a.out.parent.mkdir(parents=True,exist_ok=True); a.out.write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({"status":out["status"],"valid_pairs":out["valid_pairs"],"wall_ratio":out["wall_ratio_summary"],"cpu_ratio":out["cpu_ratio_summary"],"out":str(a.out)},indent=2))
 return 0 if len(valid_pairs)>=24 else 1
if __name__=="__main__": raise SystemExit(main())
