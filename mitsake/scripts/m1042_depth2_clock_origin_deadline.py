"""M-1042 clock-origin comparison with durable per-arm checkpoints."""
from __future__ import annotations
import copy, hashlib, json, os, platform, random, subprocess, sys, time
from pathlib import Path
PKG=Path(__file__).resolve().parents[1]; REPO=PKG.parent
EXP=REPO/'ai-vault-scrabble'/'AI_Vault'/'experiments'; LEX=PKG/'lexicons'/'nwl23.txt'
FIXTURES=((10403007,'early',4),(10403017,'mid',10),(10403027,'late',None))
BASE=dict(candidates=12,trials=64,rollout_depth=2,rollout_depth_ms_cap=1200.0,
 exact_endgame=True,exact_endgame_tile_threshold=6,candidate_pool='equity_score_union',
 depth2_inner_eval='score',depth2_objective='spread',reply_eval='max_score',
 rollout_utility='legacy',depth2_transition='legacy',reject_score_sacrifice_override=True,
 search_depth2_allocator='uniform',search_depth2_parallel_inner_movegen=True)
def digest(x): return hashlib.sha256(repr(x).encode()).hexdigest()
def make_position(lex,seed,phase,plies):
 from scrabble_engine.game import Game
 from scrabble_engine.agents import GreedyAgent
 g=Game.new(lex,seed=seed); greedy=GreedyAgent()
 for i in range(100):
  if plies is not None and i>=plies: break
  if phase=='late' and 7<=len(g.bag)<=14: break
  g.apply(greedy.choose(g.public_view()))
 if phase=='late' and not 7<=len(g.bag)<=14: raise RuntimeError('late fixture missed bag window')
 return g
def run(g,fixture,rep,arm):
 from scrabble_engine.agents import SearchAgent
 cap={'matched_control':1185.0,'parity_control':3600000.0,'parity_treatment':3600000.0}.get(arm,1200.0)
 coop=arm in ('treatment','parity_treatment'); kw=dict(BASE); kw['rollout_depth_ms_cap']=cap
 agent=SearchAgent(seed=fixture^(0x10420000+rep),search_cooperative_movegen_deadline=coop,**kw)
 start=time.perf_counter(); move=agent.choose(g.public_view(g.turn)); wall=(time.perf_counter()-start)*1000
 s=agent.last_stats
 if s is None: raise RuntimeError('missing stats')
 if move is not None: copy.deepcopy(g).apply(move)
 visits=list(map(int,s.depth2_candidate_visits))
 return dict(arm=arm,action=repr(move),action_digest=digest(move),legal=move is not None,
  root_wall_ms=wall,configured_cap_ms=cap,cap_overrun_ms=max(0,wall-cap),
  effective_inner_deadline_ms=cap-15.0 if coop else cap,root_support=len(visits),
  root_ids=list(map(str,s.depth2_candidate_root_ids)),allocated_trial_ceiling=len(visits)*64,
  candidate_visits=visits,scheduled_visits=sum(visits),full_trials=int(s.depth2_trials_full),
  fallback=int(s.depth2_trials_fallback_depth1),cap_hit=bool(s.depth2_cap_hit),
  movegen_interrupted=bool(s.movegen_deadline_interrupted),root_interrupted=bool(s.root_movegen_interrupted),
  root_movegen_ms=float(s.root_movegen_ms),cap_meter_elapsed_ms=float(s.depth2_cap_meter_elapsed_ms),
  simulations=int(s.simulations))
def save_progress(path,rec):
 with path.open('a',encoding='utf-8') as f: f.write(json.dumps(rec)+'\n'); f.flush(); os.fsync(f.fileno())
 print(json.dumps(rec),flush=True)
def main():
 sys.path.insert(0,str(PKG)); progress=EXP/'M-1042_progress.jsonl'; out=EXP/'M-1042_profile.json'
 if progress.exists() or out.exists(): raise SystemExit('M-1042 artifacts exist; refuse overwrite')
 from scrabble_engine.lexicon import get_cached_lexicon
 os.environ['SCRABBLE_ENGINE']='rust'; lex=get_cached_lexicon(str(LEX.resolve()))
 rng=random.Random(10402039); results=[]
 for seed,phase,plies in FIXTURES:
  g=make_position(lex,seed,phase,plies)
  pos=dict(seed=seed,phase=phase,plies=len(g.history),bag_count=len(g.bag),position_digest=digest(g.public_view(g.turn)))
  warm={}
  for arm in ('control','matched_control','treatment'):
   rec=run(g,seed,100+len(warm),arm); rec.update(kind='warmup',fixture=seed); save_progress(progress,rec); warm[arm]=rec
  pos['warmup']=warm; pairs=[]
  for rep in range(4):
   arms=['control','matched_control','treatment']; rng.shuffle(arms); pair={'replicate':rep,'order':arms}
   for arm in arms:
    rec=run(g,seed,rep,arm); rec.update(kind='measured',fixture=seed,phase=phase,replicate=rep); save_progress(progress,rec); pair[arm]=rec
   parity_arms=['parity_control','parity_treatment']; rng.shuffle(parity_arms); parity={}
   for arm in parity_arms:
    rec=run(g,seed,rep,arm); rec.update(kind='parity',fixture=seed,phase=phase,replicate=rep); save_progress(progress,rec); parity[arm]=rec
   pair['parity']=parity; pairs.append(pair)
  pos['pairs']=pairs; results.append(pos)
 payload=dict(experiment_id='M-1042',status='PROFILE_COMPLETE',local_only=True,no_official_seeds=True,
  m1038='held_reserved_not_invoked',platform=platform.platform(),
  git_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip(),
  progress_artifact=progress.name,positions=results)
 out.write_text(json.dumps(payload,indent=2)+'\n',encoding='utf-8'); print(json.dumps(payload),flush=True)
if __name__=='__main__': main()
