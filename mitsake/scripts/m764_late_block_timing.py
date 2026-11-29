"""M764 block-aggregated repeated late-position latency diagnostic."""
from __future__ import annotations
import argparse, hashlib, json, math, os, platform, random, statistics, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
os.environ["SCRABBLE_ENGINE"]="rust"; os.environ["MITSAKE_SEARCH_PARALLEL_WORKERS"]="16"
from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scrabble_engine.moves import generate_plays,pass_move
from scrabble_engine.search_sampling import stable_candidate_id
ARMS=("parallel_uniform_fixed12","parallel_paired_sequential_halving")
SEEDS=tuple(range(940000,940024)); TARGETS=(("late_game",20),)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def clone(g):
 c=Game(g.lexicon,seed=g.seed,endgame_mode=g.endgame_mode); c.rng.setstate(g.rng.getstate()); c.board=g.board.copy(); c.bag=list(g.bag); c.racks=[list(g.racks[0]),list(g.racks[1])]; c.scores=list(g.scores); c.turn=g.turn; c.consecutive_zeros=g.consecutive_zeros; c.over=g.over; c.end_reason=g.end_reason; c.adjustment=dict(g.adjustment) if g.adjustment else None; c.history=list(g.history); return c
def snapshot_states(lex):
 states=[]; manifest=[]
 for idx,seed in enumerate(SEEDS):
  g=Game.new(lex,seed=seed); captured={}
  for ply in range(1,21):
   plays=generate_plays(g.board,g.racks[g.turn],lex)
   move=max(plays,key=lambda m:(m.score,stable_candidate_id(m))) if plays else pass_move()
   g.apply(move)
   if g.over: break
   for phase,target in TARGETS:
    if ply==target: states.append((seed,phase,ply,clone(g))); captured[phase]=True
  for phase,target in TARGETS:
   if not captured.get(phase,False): manifest.append({"seed":seed,"phase":phase,"target_ply":target,"status":"MISSING","reason":"trajectory_ended_or_failed_before_target"})
   else: manifest.append({"seed":seed,"phase":phase,"target_ply":target,"status":"CAPTURED"})
 return states,manifest
def run_one(lex,g,seed,arm):
 agent=SearchAgent(seed=seed,candidates=12,trials=8,rollout_depth=2,rollout_depth_ms_cap=6000.0,exact_endgame=False,candidate_pool="equity_score_union",depth2_objective="spread",depth2_transition="legacy",search_parallel_rollouts=True,search_parallel_root_policy="legacy_fixed",search_depth2_allocator=arm)
 t=time.perf_counter(); c=time.process_time(); move=agent.choose(g.public_view()); cpu=time.process_time()-c; wall=time.perf_counter()-t; g.apply(move)
 s=agent.last_stats; rec=agent.depth2_decision_budget_records[-1]
 return {"wall_seconds":wall,"process_cpu_seconds":cpu,"move_id":stable_candidate_id(move),"root_ids":list(s.depth2_candidate_root_ids),"visits":list(s.depth2_candidate_visits),"root_visits":list(s.parallel_root_visits),"full":s.depth2_trials_full,"fallback":s.depth2_trials_fallback_depth1,"cap_hit":bool(s.depth2_cap_hit),"worker_jobs":list(s.parallel_worker_jobs),"active":bool(rec.get("allocator_active")),"requested_calls":int(rec.get("requested_calls",0))}
def timed_block(lex,state,seed,arm):
 rows=[]; t=time.perf_counter(); c=time.process_time()
 for _ in range(8): rows.append(run_one(lex,clone(state),seed,arm))
 return {"wall_seconds":time.perf_counter()-t,"process_cpu_seconds":time.process_time()-c,"decisions":rows}
def valid_block(block,arm):
 expected=[8]*12 if arm==ARMS[0] else [2]*6+[6]*3+[14]+[26]*2
 for d in block["decisions"]:
  if len(d["root_ids"])!=12 or not d["active"] or d["requested_calls"]!=96 or d["full"]!=96 or d["fallback"]!=0 or d["cap_hit"]: return False
  if sorted(d["visits"])!=expected or sum(d["root_visits"])!=96: return False
  if len(d["worker_jobs"])!=16 or sum(d["worker_jobs"])!=96: return False
 return all(d["root_ids"]==block["decisions"][0]["root_ids"] for d in block["decisions"])
def main():
 ap=argparse.ArgumentParser(); ap.add_argument("--out",type=Path,required=True); a=ap.parse_args(); lex=get_cached_lexicon(str(default_lexicon_path()))
 states,manifest=snapshot_states(lex)
 for seed in (939998,939999):
  for arm in ARMS: run_one(lex,Game.new(lex,seed=seed),seed,arm)
 pairs=[]
 for seed,phase,ply,state in states:
  blocks=[]
  for order in (ARMS,tuple(reversed(ARMS))):
   row={}
   for arm in order: row[arm]=timed_block(lex,state,seed,arm)
   valid=all(valid_block(row[arm],arm) for arm in ARMS) and row[ARMS[0]]["decisions"][0]["root_ids"]==row[ARMS[1]]["decisions"][0]["root_ids"]
   blocks.append({"order":list(order),"valid":valid,"uniform":row[ARMS[0]],"paired":row[ARMS[1]],"wall_ratio":row[ARMS[1]]["wall_seconds"]/row[ARMS[0]]["wall_seconds"],"cpu_ratio":row[ARMS[1]]["process_cpu_seconds"]/row[ARMS[0]]["process_cpu_seconds"]})
  all_root_sets=[d["root_ids"] for b in blocks for arm in ARMS for d in b["uniform" if arm==ARMS[0] else "paired"]["decisions"]]
  same_roots=bool(all_root_sets) and all(ids==all_root_sets[0] for ids in all_root_sets)
  is_valid=all(b["valid"] for b in blocks) and same_roots
  pairs.append({"seed":seed,"ply":ply,"valid":is_valid,"same_roots_all_calls":same_roots,"blocks":blocks,"state_wall_ratio":math.exp(statistics.mean(math.log(b["wall_ratio"]) for b in blocks)),"state_cpu_ratio":math.exp(statistics.mean(math.log(b["cpu_ratio"]) for b in blocks))})
 valid=[p for p in pairs if p["valid"]]
 def summary(key):
  vals=[p[key] for p in valid]
  return {"n":len(vals),"geometric_mean":math.exp(statistics.mean(math.log(v) for v in vals)) if vals else None,"median":statistics.median(vals) if vals else None,"paired_costs_more_count":sum(v>1 for v in vals)}
 order_summaries=[]
 for i in range(2):
  bs=[p["blocks"][i] for p in valid]
  order_summaries.append({"order":bs[0]["order"] if bs else [],"n":len(bs),"wall_geometric_mean":math.exp(statistics.mean(math.log(b["wall_ratio"]) for b in bs)) if bs else None,"cpu_geometric_mean":math.exp(statistics.mean(math.log(b["cpu_ratio"]) for b in bs)) if bs else None})
 enough=len(valid)>=16
 out={"experiment_id":"M-764","status":"MEASUREMENT_REPLICATION_COMPLETE" if enough else "INCONCLUSIVE_FEASIBILITY","strength_claim":False,"valid_states":len(valid),"invalid_states":len(pairs)-len(valid),"state_wall_ratio":summary("state_wall_ratio"),"state_cpu_ratio":summary("state_cpu_ratio"),"block_order_summaries":order_summaries,"pairs":pairs,"state_count":len(states),"state_manifest":manifest,"runtime":{"platform":platform.platform(),"python":sys.version,"logical_cpus":os.cpu_count(),"agents_sha256":sha(ROOT/"scrabble_engine"/"agents.py"),"native_search_sha256":sha(ROOT/"scrabble_native"/"src"/"search.rs"),"lexicon_sha256":sha(default_lexicon_path())}}
 a.out.parent.mkdir(parents=True,exist_ok=True); a.out.write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8"); print(json.dumps({"status":out["status"],"valid_states":len(valid),"wall":out["state_wall_ratio"],"cpu":out["state_cpu_ratio"],"orders":order_summaries,"out":str(a.out)},indent=2)); return 0 if enough else 1
if __name__=="__main__": raise SystemExit(main())
