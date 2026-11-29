"""M762 phase-stratified same-state fixed-root latency diagnostic."""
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
SEEDS=tuple(range(920000,920040)); TARGETS=(("opening",0),("midgame",10),("late_game",20))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def clone(g):
 c=Game(g.lexicon,seed=g.seed,endgame_mode=g.endgame_mode); c.rng.setstate(g.rng.getstate()); c.board=g.board.copy(); c.bag=list(g.bag); c.racks=[list(g.racks[0]),list(g.racks[1])]; c.scores=list(g.scores); c.turn=g.turn; c.consecutive_zeros=g.consecutive_zeros; c.over=g.over; c.end_reason=g.end_reason; c.adjustment=dict(g.adjustment) if g.adjustment else None; c.history=list(g.history); return c
def snapshot_states(lex):
 states=[]; manifest=[]
 for idx,seed in enumerate(SEEDS):
  g=Game.new(lex,seed=seed); captured={"opening":not g.over}
  if not g.over: states.append((seed,"opening",0,clone(g)))
  for ply in range(1,21):
   plays=generate_plays(g.board,g.racks[g.turn],lex)
   move=max(plays,key=lambda m:(m.score,stable_candidate_id(m))) if plays else pass_move()
   g.apply(move)
   if g.over: break
   for phase,target in TARGETS[1:]:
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
def main():
 ap=argparse.ArgumentParser(); ap.add_argument("--out",type=Path,required=True); a=ap.parse_args(); lex=get_cached_lexicon(str(default_lexicon_path()))
 states,manifest=snapshot_states(lex)
 # Warmup is outside the registered position bank.
 for seed in (919998,919999):
  for arm in ARMS: run_one(lex,Game.new(lex,seed=seed),seed,arm)
 pairs=[]
 for seed,phase,ply,state in states:
  idx=seed-SEEDS[0]; phase_idx=next(i for i,(name,_) in enumerate(TARGETS) if name==phase); order=ARMS if (idx+phase_idx)%2==0 else tuple(reversed(ARMS)); rows={}
  for arm in order: rows[arm]=run_one(lex,clone(state),seed,arm)
  u=rows[ARMS[0]]; p=rows[ARMS[1]]
  reasons=[]
  if len(u["root_ids"])!=12 or len(p["root_ids"])!=12: reasons.append("root_width_below_12")
  if u["root_ids"]!=p["root_ids"]: reasons.append("root_id_mismatch")
  for arm,label in ((u,"uniform"),(p,"paired")):
   if not arm["active"] or arm["requested_calls"]!=96 or arm["full"]!=96 or arm["fallback"]!=0 or arm["cap_hit"] or sum(arm["visits"])!=96 or sum(arm["root_visits"])!=96: reasons.append(label+"_work_or_cap")
   if len(arm["worker_jobs"])!=16 or sum(arm["worker_jobs"])!=96: reasons.append(label+"_worker_accounting")
  if sorted(u["visits"])!=[8]*12: reasons.append("uniform_visit_schedule")
  if sorted(p["visits"])!=[2]*6+[6]*3+[14]+[26]*2: reasons.append("paired_visit_schedule")
  pairs.append({"seed":seed,"phase":phase,"ply":ply,"order":list(order),"valid":not reasons,"invalid_reasons":reasons,"uniform":u,"paired":p,"wall_ratio":p["wall_seconds"]/u["wall_seconds"],"cpu_ratio":p["process_cpu_seconds"]/u["process_cpu_seconds"]})
 summaries={}
 for phase,_ in TARGETS:
  ps=[x for x in pairs if x["phase"]==phase and x["valid"]]; summary={}
  for key in ("wall_ratio","cpu_ratio"):
   vals=[x[key] for x in ps]; summary[key]={"n":len(vals),"mean":statistics.mean(vals) if vals else None,"median":statistics.median(vals) if vals else None,"geometric_mean":math.exp(statistics.mean(math.log(v) for v in vals)) if vals and all(v>0 for v in vals) else None,"paired_faster_count":sum(v<1 for v in vals)}
  summary["action_agreements"]=sum(x["uniform"]["move_id"]==x["paired"]["move_id"] for x in ps); summary["invalid_pairs"]=sum(x["phase"]==phase and not x["valid"] for x in pairs); summaries[phase]=summary
 enough=all(summaries[name]["wall_ratio"]["n"]>=16 for name,_ in TARGETS)
 out={"experiment_id":"M-762","status":"MECHANISM_DIAGNOSTIC_COMPLETE" if enough else "INCONCLUSIVE_PHASE_FEASIBILITY","strength_claim":False,"phase_summaries":summaries,"pairs":pairs,"state_count":len(states),"state_manifest":manifest,"runtime":{"platform":platform.platform(),"python":sys.version,"logical_cpus":os.cpu_count(),"agents_sha256":sha(ROOT/"scrabble_engine"/"agents.py"),"native_search_sha256":sha(ROOT/"scrabble_native"/"src"/"search.rs"),"lexicon_sha256":sha(default_lexicon_path())}}
 a.out.parent.mkdir(parents=True,exist_ok=True); a.out.write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8"); print(json.dumps({"status":out["status"],"state_count":len(states),"phases":summaries,"out":str(a.out)},indent=2)); return 0 if enough else 1
if __name__=="__main__": raise SystemExit(main())
