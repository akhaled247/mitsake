"""M-1040 local support/work smoke and clock diagnostic."""
from __future__ import annotations
import argparse, hashlib, json, os, platform, random, subprocess, sys, time
from pathlib import Path

PKG=Path(__file__).resolve().parents[1]; REPO=PKG.parent
EXP=REPO/'ai-vault-scrabble'/'AI_Vault'/'experiments'
LEX=PKG/'lexicons'/'nwl23.txt'
SMOKE=((10400037,'early',4),(10400047,'mid',10),(10400057,'late',None))
FORMAL=((10401007,'early',4),(10401017,'mid',10),(10401027,'late',None))
BASE=dict(candidates=12,trials=64,rollout_depth=2,rollout_depth_ms_cap=1200.0,
 exact_endgame=True,exact_endgame_tile_threshold=6,candidate_pool='equity_score_union',
 depth2_inner_eval='score',depth2_objective='spread',reply_eval='max_score',
 rollout_utility='legacy',depth2_transition='legacy',reject_score_sacrifice_override=True,
 search_depth2_allocator='uniform',search_depth2_parallel_inner_movegen=True)

def sha(x): return hashlib.sha256(repr(x).encode()).hexdigest()
def position(lex,seed,phase,plies):
 from scrabble_engine.game import Game
 from scrabble_engine.agents import GreedyAgent
 g=Game.new(lex,seed=seed); a=GreedyAgent()
 for i in range(100):
  if plies is not None and i>=plies: break
  if phase=='late' and 7<=len(g.bag)<=14: break
  g.apply(a.choose(g.public_view()))
 if phase=='late' and not 7<=len(g.bag)<=14: raise RuntimeError('late fixture missed bag window')
 return g
def run(g,fixture,rep,arm):
 import copy
 from scrabble_engine.agents import SearchAgent
 search_seed=fixture ^ (0x10400000+rep)
 cooperative=arm=='treatment'; cap=1185.0 if arm=='matched_control' else 1200.0
 kwargs=dict(BASE); kwargs['rollout_depth_ms_cap']=cap
 a=SearchAgent(seed=search_seed,search_cooperative_movegen_deadline=cooperative,**kwargs)
 t=time.perf_counter(); move=a.choose(g.public_view(g.turn)); wall=time.perf_counter()-t
 s=a.last_stats
 if s is None: raise RuntimeError('missing search stats')
 if move is not None: copy.deepcopy(g).apply(move)
 visits=list(map(int,s.depth2_candidate_visits))
 return dict(action=repr(move),action_hash=sha(move),legal=move is not None,wall_ms=wall*1000,
   arm=arm,configured_cap_ms=cap,effective_inner_deadline_ms=1185 if arm!='control' else 1200,
   cap_overrun_ms=max(0,wall*1000-cap),root_support=len(visits),allocated_trials=len(visits)*64,
   candidate_visits=visits,full_trials=int(s.depth2_trials_full),fallback=int(s.depth2_trials_fallback_depth1),
   cap_hit=bool(s.depth2_cap_hit),movegen_interrupted=bool(s.movegen_deadline_interrupted),
   root_interrupted=bool(s.root_movegen_interrupted),simulations=int(s.simulations))
def main():
 sys.path.insert(0,str(PKG))
 p=argparse.ArgumentParser(); p.add_argument('--smoke',action='store_true'); a=p.parse_args()
 out=EXP/('M-1040_smoke_10400037.json' if a.smoke else 'M-1040_profile.json')
 if out.exists(): raise SystemExit(f'refuse overwrite {out}')
 from scrabble_engine.lexicon import get_cached_lexicon
 os.environ['SCRABBLE_ENGINE']='rust'; lex=get_cached_lexicon(str(LEX.resolve()))
 fixtures=SMOKE if a.smoke else FORMAL; rng=random.Random(10400039); positions=[]
 for seed,phase,plies in fixtures:
  g=position(lex,seed,phase,plies); row=dict(seed=seed,phase=phase,plies=len(g.history),bag_count=len(g.bag),position_hash=sha(g.public_view(g.turn)))
  # Warm both arms once per position; never score first-call initialization.
  warm={}
  for arm in ('control','matched_control','treatment'):
   start=time.perf_counter(); warm[arm]=run(g,seed,100+len(warm),arm); warm[arm]['warmup_wall_ms']=(time.perf_counter()-start)*1000
  row['warmup']=warm
  reps=1 if a.smoke else 4; pairs=[]
  for rep in range(reps):
   arms=['control','matched_control','treatment']; rng.shuffle(arms); pair={}
   for arm in arms: pair[arm]=run(g,seed,rep,arm)
   pair['order']=arms; pairs.append(pair)
  row['pairs']=pairs; positions.append(row)
 payload=dict(experiment_id='M-1040_SMOKE' if a.smoke else 'M-1040',status='SMOKE_ONLY' if a.smoke else 'PROFILE_COMPLETE',local_only=True,no_official_seeds=True,m1038='held_reserved_not_invoked',platform=platform.platform(),git_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip(),positions=positions)
 out.write_text(json.dumps(payload,indent=2)+'\n',encoding='utf-8'); print(json.dumps(payload,indent=2))
if __name__=='__main__': main()
