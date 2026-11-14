"""M484 independent full-depth-2 posterior/uniform decision-regret diagnostic."""
from __future__ import annotations
import argparse, hashlib, json, math, random, statistics, sys, time
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT.parent
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from scrabble_engine.agents import _rank_search_candidates, diagnostic_shared_trial_racks
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value, native_rank_search_candidates
from scrabble_engine.opponent_belief import update_rack_posterior
from scrabble_engine.search_sampling import stable_candidate_id
from scrabble_engine.tiles import Tile
from scripts.m310_candidate_audit import _with_zero_streaks
from scripts.m312_posterior_phase_audit import _prior_move, _view

GAMES=5; BASE_SEED=20268183; PILOT=32; REFERENCE=128; PARTICLES=64; TAU=3.0
POSTERIOR_CAP=0.500; ANALYSIS_CAP=3600.0; CANDIDATES=12
EX=REPO/'ai-vault-scrabble/AI_Vault/experiments'; PANEL=EX/'M-484-panel'
TRACE=PANEL/'M-484_control.jsonl'; AUDIT=PANEL/'M-484_control_M310_audit.json';


def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def seed(state,purpose):
 b=f"M484:{state['seed']}:{state['game_index']}:{state['turn_index']}:{purpose}".encode('ascii')
 return int.from_bytes(hashlib.sha256(b).digest()[:8],'little')

def read_states(lexicon):
 audit=json.loads(AUDIT.read_text(encoding='utf-8'))
 if audit.get('scheduled_games_with_search_turns')!=GAMES or audit.get('selected_positions')!=GAMES*4:
  raise ValueError('M310 did not select four positions in all five games')
 for row in audit['positions']:
  if not row.get('rust_python_order_match') or not row.get('actual_transition_verified'):
   raise ValueError('M310 parity or public transition integrity failed')
 selected={(int(x['seed']),int(x['game_index']),int(x['turn_index'])):x for x in audit['positions']}
 grouped=defaultdict(list)
 with TRACE.open(encoding='utf-8') as fh:
  for line in fh:
   if line.strip():
    r=json.loads(line)
    if r.get('experiment_id')!='M-484-control': raise ValueError('trace identity mismatch')
    grouped[(int(r['seed']),int(r['game_index']))].append(r)
 out=[]
 for group,rows in sorted(grouped.items()):
  rows.sort(key=lambda r:int(r['turn_index']))
  search=[r for r in _with_zero_streaks(rows) if r.get('agent_id')=='search']
  prev=None
  for cur in search:
   key=(int(cur['seed']),int(cur['game_index']),int(cur['turn_index']))
   if key in selected:
    a=selected[key];state={'seed':key[0],'game_index':key[1],'turn_index':key[2],
      'bag_bin':a['bag_bin'],'bag_count':int(cur['bag_count_before']),
      'current_view':_view(cur,lexicon),'previous_view':None,'previous_move':None}
    if prev is not None:
     state['previous_view']=_view(prev,lexicon);state['previous_move']=_prior_move(prev,state['previous_view'],lexicon)
    out.append(state)
   prev=cur
 return sorted(out,key=lambda s:(s['seed'],s['game_index'],s['turn_index']))

def posterior_for(state):
 if state['previous_view'] is None or state['previous_move'] is None:
  return {'updated':False,'fallback_reason':'no_previous_action','particles':[],'ess':None,'wall_ms':0.0,'count':0}
 t=time.perf_counter()
 p=update_rack_posterior(state['previous_view'],state['previous_move'],state['current_view'],
   rng=random.Random(seed(state,'posterior')),particle_budget=PARTICLES,temperature=TAU,
   normalized_softmax=True,batch_normalized_softmax=True,max_inference_seconds=POSTERIOR_CAP,
   inference_batch_size=64,deadline_aware_batch=True)
 return {'updated':bool(p.updated),'fallback_reason':p.fallback_reason,'particles':list(p.particles),
   'ess':float(p.effective_sample_size),'count':int(p.particle_count),'wall_ms':(time.perf_counter()-t)*1000}

def racks_for(state,purpose,count,use_post,post):
 view=state['current_view'];rng=random.Random(seed(state,purpose))
 if use_post and post['updated']:
  items=[([Tile('?',True) if tok=='?' else Tile(tok) for tok in rack],w) for rack,w in post['particles']]
  return rng.choices([x for x,_ in items],weights=[w for _,w in items],k=count)
 return diagnostic_shared_trial_racks(dict(view.unseen),view.opponent_rack_size,count,seed(state,purpose))

def evaluate_stage(state,moves,racks,stage,deadline,progress):
 result={}
 for arm,worlds in racks.items():
  means=[[] for _ in moves]
  for wi,rack in enumerate(worlds):
   if time.perf_counter()>=deadline: return None
   refill=int.from_bytes(hashlib.sha256(f"M484:{state['seed']}:{state['game_index']}:{state['turn_index']}:{stage}:{wi}:refill".encode()).digest()[:8],'little')
   for mi,move in enumerate(moves):
    if time.perf_counter()>=deadline: return None
    v=native_diagnostic_depth2_trial_value(state['current_view'],move,rack,seed=refill,transition='legacy')
    if not math.isfinite(v): raise ValueError('non-finite depth-2 utility')
    means[mi].append(v)
  result[arm]=[statistics.mean(vs) for vs in means]
 return result

def summarize_state(state,moves,ids,post,pilot,reference,runtime):
 pvals=pilot['posterior'];uvals=pilot['uniform'];pr=reference['posterior'];ur=reference['uniform']
 pchoice=max(range(len(moves)),key=lambda i:pvals[i]);uchoice=max(range(len(moves)),key=lambda i:uvals[i])
 pbest=max(pr);ubest=max(ur)
 return {'seed':state['seed'],'game_index':state['game_index'],'turn_index':state['turn_index'],
  'bag_bin':state['bag_bin'],'bag_count':state['bag_count'],'candidate_ids':ids,'candidate_count':len(ids),
  'posterior_updated':post['updated'],'posterior_fallback_reason':post['fallback_reason'],'posterior_particles':post['count'],
  'posterior_ess':post['ess'],'posterior_wall_ms':post['wall_ms'],'pilot_posterior_choice_id':ids[pchoice],
  'pilot_uniform_choice_id':ids[uchoice],'pilot_choice_changed':pchoice!=uchoice,
  'reference_posterior_best_id':ids[max(range(len(moves)),key=lambda i:pr[i])],
  'reference_uniform_best_id':ids[max(range(len(moves)),key=lambda i:ur[i])],
  'reference_choice_changed':max(range(len(moves)),key=lambda i:pr[i])!=max(range(len(moves)),key=lambda i:ur[i]),
  'posterior_selected_reference_value':pr[pchoice],'uniform_selected_posterior_reference_value':pr[uchoice],
  'primary_regret_improvement':pr[pchoice]-pr[uchoice],
  'posterior_action_regret':pbest-pr[pchoice],'uniform_action_posterior_regret':pbest-pr[uchoice],
  'uniform_reference_regret':ubest-ur[uchoice],'posterior_action_uniform_reference_regret':ubest-ur[pchoice],
  'pilot_values':pilot,'reference_values':reference,'evaluation_wall_seconds':runtime}

def bootstrap(values,seedv=48401):
 rng=random.Random(seedv); n=len(values); xs=sorted(sum(rng.choice(values) for _ in range(n))/n for _ in range(10000))
 return [xs[249],xs[9749]]

def run(outpath:Path,progress_path:Path):
 if outpath.exists() or progress_path.exists(): raise FileExistsError('refusing to overwrite M484 outputs')
 started=time.perf_counter();deadline=started+ANALYSIS_CAP
 selected_states=read_states(get_cached_lexicon(default_lexicon_path()))
 if len(selected_states)!=GAMES*4: raise ValueError('selected state count mismatch')
 rawstates=[s for s in selected_states if s['previous_view'] is not None and s['previous_move'] is not None]
 rows=[]
 for si,state in enumerate(rawstates):
  if time.perf_counter()>=deadline: break
  moves=native_rank_search_candidates(state['current_view'],candidates=CANDIDATES,candidate_pool='equity_score_union')[:CANDIDATES]
  ids=[stable_candidate_id(m) for m in moves]
  audit=json.loads(AUDIT.read_text(encoding='utf-8'))
  ar=next(x for x in audit['positions'] if (int(x['seed']),int(x['game_index']),int(x['turn_index']))==(state['seed'],state['game_index'],state['turn_index']))
  if len(moves)!=int(ar['candidate_count']): raise ValueError('candidate count mismatch')
  python_moves=_rank_search_candidates(generate_plays(state['current_view'].board,state['current_view'].rack,state['current_view'].lexicon),state['current_view'],candidates=CANDIDATES,candidate_pool='equity_score_union')[:CANDIDATES]
  if [stable_candidate_id(m) for m in moves]!=[stable_candidate_id(m) for m in python_moves]: raise ValueError('M310 Rust/Python candidate identity/order mismatch')
  state['candidates']=moves;post=posterior_for(state)
  if not post['updated']:
   state['posterior_effective_uniform']=True
  pilot_uniform=racks_for(state,'pilot_uniform',PILOT,False,post)
  ref_uniform=racks_for(state,'reference_uniform',REFERENCE,False,post)
  pilot_racks={'posterior':racks_for(state,'pilot_post',PILOT,True,post) if post['updated'] else pilot_uniform,'uniform':pilot_uniform}
  ref_racks={'posterior':racks_for(state,'reference_post',REFERENCE,True,post) if post['updated'] else ref_uniform,'uniform':ref_uniform}
  t=time.perf_counter();pilot=evaluate_stage(state,moves,pilot_racks,'pilot',deadline,progress_path)
  if pilot is None: break
  reference=evaluate_stage(state,moves,ref_racks,'reference',deadline,progress_path)
  if reference is None: break
  row=summarize_state(state,moves,ids,post,pilot,reference,time.perf_counter()-t);rows.append(row)
  with progress_path.open('a',encoding='utf-8') as f:f.write(json.dumps(row)+'\n')
  print(json.dumps({'state':si+1,'states_total':len(rawstates),'completed':len(rows),'elapsed_s':round(time.perf_counter()-started,2)}),flush=True)
 complete=len(rows)==len(rawstates) and time.perf_counter()<deadline
 groups=defaultdict(list)
 for row in rows:
  if row['posterior_updated']:groups[(row['seed'],row['game_index'])].append(row['primary_regret_improvement'])
 if complete:
  game_means=[statistics.mean(v) for v in groups.values() if v]
  mean=statistics.mean(game_means) if game_means else None
  ci=bootstrap(game_means) if len(game_means)==GAMES else None
  positives=sum(v>0 for v in game_means)
 else:
  game_means=None;mean=None;ci=None;positives=None
 signal=bool(complete and len(rows)>=12 and len(groups)>=4 and mean is not None and mean>=0.5 and positives>=4 and ci is not None and ci[0]>0)
 result={'experiment_id':'M-484','status':'COMPLETE_SCREEN_SIGNAL' if signal else 'COMPLETE_NO_SCREEN_SIGNAL' if complete else 'INCOMPLETE_ANALYSIS_CAP',
  'interpretation_limit':'Fresh five-game public-state diagnostic; full-depth-2 model-conditional regret only; no strength claim.',
  'trace_sha256':sha(TRACE),'audit_sha256':sha(AUDIT),'selected_positions':len(selected_states),'eligible_states':len(rawstates),'completed_states':len(rows),
  'posterior_updated_states':sum(r['posterior_updated'] for r in rows),'game_groups':len(groups),
  'pilot_worlds_per_arm':PILOT,'reference_worlds_per_arm':REFERENCE,'total_elapsed_seconds':time.perf_counter()-started,
  'analysis_cap_seconds':ANALYSIS_CAP,'game_cluster_primary_means':game_means,'primary_mean':mean,
  'primary_game_cluster_bootstrap_ci95':ci,'positive_game_groups':positives,
  'data_gate_pass':len(rows)==len(rawstates) and len(rows)>=12 and sum(r['posterior_updated'] for r in rows)>=12 and len(groups)>=4,
  'screen_gate_pass':signal,'rows':rows}
 outpath.parent.mkdir(parents=True,exist_ok=True);outpath.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({k:v for k,v in result.items() if k!='rows'},indent=2))
 return result

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--progress',type=Path,required=True);a=p.parse_args();run(a.output,a.progress)
