"""M-1043 amortized polling smoke/profile with durable checkpoints."""
from __future__ import annotations
import argparse, copy, hashlib, json, os, platform, random, subprocess, sys, time
from pathlib import Path
PKG=Path(__file__).resolve().parents[1]; REPO=PKG.parent
EXP=REPO/'ai-vault-scrabble'/'AI_Vault'/'experiments'; LEX=PKG/'lexicons'/'nwl23.txt'
SMOKE=((10404007,'early',4),(10404017,'mid',10),(10404027,'late',None))
FORMAL=((10405007,'early',4),(10405017,'mid',10),(10405027,'late',None))
BASE=dict(candidates=12,trials=64,rollout_depth=2,rollout_depth_ms_cap=1200.0,
 exact_endgame=True,exact_endgame_tile_threshold=6,candidate_pool='equity_score_union',
 depth2_inner_eval='score',depth2_objective='spread',reply_eval='max_score',
 rollout_utility='legacy',depth2_transition='legacy',reject_score_sacrifice_override=True,
 search_depth2_allocator='uniform',search_depth2_parallel_inner_movegen=True)
def digest(x): return hashlib.sha256(repr(x).encode()).hexdigest()
def fixture(lex,seed,phase,plies):
 from scrabble_engine.game import Game
 from scrabble_engine.agents import GreedyAgent
 g=Game.new(lex,seed=seed); a=GreedyAgent()
 for i in range(100):
  if plies is not None and i>=plies: break
  if phase=='late' and 7<=len(g.bag)<=14: break
  g.apply(a.choose(g.public_view()))
 if phase=='late' and not 7<=len(g.bag)<=14: raise RuntimeError('late fixture missed bag window')
 return g
def run(g,seed,rep,arm,smoke=False):
 from scrabble_engine.agents import SearchAgent
 parity=arm.startswith('parity_'); cap=(3600000.0 if parity else (1185.0 if arm in ('control','smoke_control') else 1200.0))
 cooperative=arm in ('treatment','parity_treatment','smoke_treatment')
 kw=dict(BASE); kw['rollout_depth_ms_cap']=cap
 a=SearchAgent(seed=seed^(0x10430000+rep),search_cooperative_movegen_deadline=cooperative,**kw)
 t=time.perf_counter(); move=a.choose(g.public_view(g.turn)); wall=(time.perf_counter()-t)*1000
 s=a.last_stats
 if s is None: raise RuntimeError('missing SearchStats')
 if move is not None: copy.deepcopy(g).apply(move)
 visits=list(map(int,s.depth2_candidate_visits)); ids=list(map(str,s.depth2_candidate_root_ids))
 return dict(arm=arm,action=repr(move),action_digest=digest(move),legal=move is not None,
  root_wall_ms=wall,configured_cap_ms=cap,cap_overrun_ms=max(0,wall-cap),
  root_support=len(visits),root_ids=ids,allocated_trial_ceiling=len(visits)*64,
  candidate_visits=visits,scheduled_visits=sum(visits),full_trials=int(s.depth2_trials_full),
  fallback=int(s.depth2_trials_fallback_depth1),cap_hit=bool(s.depth2_cap_hit),
  movegen_interrupted=bool(s.movegen_deadline_interrupted),root_interrupted=bool(s.root_movegen_interrupted),
  root_movegen_ms=float(s.root_movegen_ms),cap_meter_elapsed_ms=float(s.depth2_cap_meter_elapsed_ms),
  simulations=int(s.simulations))
def save(path,row):
 with path.open('a',encoding='utf-8') as f: f.write(json.dumps(row)+'\n'); f.flush(); os.fsync(f.fileno())
 print(json.dumps({k:row[k] for k in ('kind','fixture','phase','replicate','arm','root_support','scheduled_visits','full_trials','fallback','root_wall_ms','movegen_interrupted') if k in row}),flush=True)
def main():
 parser=argparse.ArgumentParser(); parser.add_argument('--smoke',action='store_true'); args=parser.parse_args()
 sys.path.insert(0,str(PKG)); smoke=args.smoke
 progress=EXP/'M-1043_smoke_progress.jsonl' if smoke else EXP/'M-1043_progress.jsonl'
 out=EXP/'M-1043_disjoint_smoke.json' if smoke else EXP/'M-1043_profile.json'
 if progress.exists() or out.exists(): raise SystemExit('M-1043 artifacts exist; refuse overwrite')
 from scrabble_engine.lexicon import get_cached_lexicon
 os.environ['SCRABBLE_ENGINE']='rust'; lex=get_cached_lexicon(str(LEX.resolve()))
 fixtures=SMOKE if smoke else FORMAL; results=[]; rng=random.Random(10405039)
 for seed,phase,plies in fixtures:
  g=fixture(lex,seed,phase,plies); row=dict(seed=seed,phase=phase,plies=len(g.history),bag_count=len(g.bag),position_digest=digest(g.public_view(g.turn)))
  if smoke:
   c=run(g,seed,0,'smoke_control',True); c.update(kind='smoke',fixture=seed,phase=phase); save(progress,c)
   t=run(g,seed,0,'smoke_treatment',True); t.update(kind='smoke',fixture=seed,phase=phase); save(progress,t)
   row['control']=c; row['treatment']=t
  else:
   warm={}
   for arm in ('control','treatment'):
    x=run(g,seed,100+len(warm),arm); x.update(kind='warmup',fixture=seed,phase=phase); save(progress,x); warm[arm]=x
   row['warmup']=warm; pairs=[]
   for rep in range(4):
    arms=['control','treatment']; rng.shuffle(arms); pair={'replicate':rep,'order':arms}
    for arm in arms:
     x=run(g,seed,rep,arm); x.update(kind='measured',fixture=seed,phase=phase,replicate=rep); save(progress,x); pair[arm]=x
    parity={}; arms=['parity_control','parity_treatment']; rng.shuffle(arms)
    for arm in arms:
     x=run(g,seed,rep,arm); x.update(kind='parity',fixture=seed,phase=phase,replicate=rep); save(progress,x); parity[arm]=x
    pair['parity']=parity; pairs.append(pair)
   row['pairs']=pairs
  results.append(row)
 payload=dict(experiment_id='M-1043_SMOKE' if smoke else 'M-1043',status='SMOKE_COMPLETE' if smoke else 'PROFILE_COMPLETE',
  local_only=True,no_official_seeds=True,m1038='held_reserved_not_invoked',platform=platform.platform(),
  git_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip(),progress_artifact=progress.name,positions=results)
 out.write_text(json.dumps(payload,indent=2)+'\n',encoding='utf-8'); print(json.dumps(payload),flush=True)
if __name__=='__main__': main()
