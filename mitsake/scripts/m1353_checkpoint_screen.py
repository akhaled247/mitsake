"""M1353 outcome-blind capped-root selector screen and checkpoint comparison."""
from __future__ import annotations
import hashlib, json, time, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; REPO=ROOT.parent
EXP=REPO/'ai-vault-scrabble/AI_Vault/experiments'; OUT=EXP/'M1353_screen.json'; AMEND=EXP/'M1353_protocol_amendment_01.md'
sys.path.insert(0,str(ROOT))
from scrabble_engine.agents import SearchAgent
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.moves import notation

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def key(move): return [[int(p.row),int(p.col),str(p.letter),bool(p.is_blank)] for p in move.placements]
def make_view(raw,lex):
 p=int(raw['player']); scores=raw['scores']
 d={'board':[[None if x in ('.',None) else x for x in line] for line in raw['board']],'rack':list(raw['rack']),'unseen':raw['unseen'],'opponent_rack_size':int(raw['opponent_rack_size']),'bag_count':int(raw['bag_count']),'scores':[int(scores[p]),int(scores[1-p])],'player':0,'endgame_mode':str(raw.get('endgame_mode','wespa_double')),'consecutive_zeros':int(raw['consecutive_zeros'])}
 return deserialize_view(d,lex)
def root_cohort(mode,path):
 clusters={}
 for line in path.open(encoding='utf-8-sig'):
  d=json.loads(line)
  # Read only identifiers, public view, and fallback provenance; never outcome fields.
  if d.get('agent_id')!='search': continue
  if int((d.get('search_fallback_provenance') or {}).get('depth2_trials_fallback_depth1',0))!=1: continue
  seed=int(d['seed']); gi=int(d['game_index']); ti=int(d['turn_index']); rank=hashlib.sha256(f'{mode}|{seed}|{gi}|{ti}'.encode()).hexdigest()
  item={'seed':seed,'game_index':gi,'turn_index':ti,'rank':rank,'public_view':d['public_view_before']}
  if seed not in clusters or rank<clusters[seed]['rank']: clusters[seed]=item
 return sorted(clusters.values(),key=lambda x:x['rank'])[:16]
def run_call(root,mode,checkpoint,lex):
 view=make_view(root['public_view'],lex); seed=int(root['rank'][:16],16)
 pool='equity_score_union' if mode=='control' else 'equity4_score8_capfill'
 agent=SearchAgent(seed=seed,candidates=12,trials=8,rollout_depth=2,rollout_depth_ms_cap=1200.0,candidate_pool=pool,reply_eval='max_score',rollout_utility='legacy',exact_endgame=True,exact_endgame_tile_threshold=6,reject_score_sacrifice_override=True,total_decision_deadline_ms=2000.0,search_cooperative_movegen_deadline=True,search_decision_deadline_reserve_ms=20.0,depth2_checkpoint_complete_rounds=checkpoint,decision_trace=True)
 start=time.perf_counter(); move=agent.choose(view); elapsed=(time.perf_counter()-start)*1000
 if move is None: raise RuntimeError('native returned no legal root move')
 s=agent.last_stats
 return {'action':key(move),'notation':notation(view.board,move),'elapsed_ms':elapsed,'full':int(s.depth2_trials_full),'fallback':int(s.depth2_trials_fallback_depth1),'visits':[int(x) for x in s.depth2_candidate_visits],'checkpoint_rounds':int(getattr(s,'depth2_selection_checkpoint_rounds',0)),'selected_index':getattr(s,'depth2_selected_candidate_index',None),'means':getattr(s,'depth2_candidate_mean_values',[])}
def main():
 if OUT.exists(): raise SystemExit(f'refusing overwrite {OUT}')
 if not AMEND.is_file(): raise RuntimeError('M1353 telemetry amendment missing')
 src={m:EXP/f'M1350_main_{m}_turns.jsonl' for m in ('control','treatment')}; roots={m:root_cohort(m,p) for m,p in src.items()}
 if any(len(x)<12 for x in roots.values()): raise RuntimeError('fewer than 12 cap-hit clusters in an arm')
 if any(len(x)!=16 for x in roots.values()): raise RuntimeError('expected exactly 16 selected clusters per mode')
 lex=get_cached_lexicon(default_lexicon_path()); started=time.perf_counter(); results={}
 for mode in ('control','treatment'):
  rows=[]
  for r in roots[mode]:
   order=(False,True) if int(r['rank'][:2],16)%2==0 else (True,False); calls={}
   for flag in order: calls['checkpoint' if flag else 'current']=run_call(r,mode,flag,lex)
   rows.append({'seed':r['seed'],'game_index':r['game_index'],'turn_index':r['turn_index'],'cluster_hash':r['rank'],'view':r['public_view'],'calls':calls,'changed':calls['current']['action']!=calls['checkpoint']['action']})
  results[mode]=rows
 payload={'experiment':'M1353','stage':'OUTCOME_BLIND_SCREEN_COMPLETE','inputs_sha256':{m:sha(p) for m,p in src.items()},'amendment_sha256':sha(AMEND),'runner_sha256':sha(Path(__file__)),'modes':{},'elapsed_seconds':time.perf_counter()-started,'outcome_fields_read':False,'official_seeds_used':False}
 for mode,rows in results.items(): payload['modes'][mode]={'roots':len(rows),'changed_roots':sum(r['changed'] for r in rows),'current_full':sum(r['calls']['current']['full'] for r in rows),'checkpoint_full':sum(r['calls']['checkpoint']['full'] for r in rows),'checkpoint_rounds':sum(r['calls']['checkpoint']['checkpoint_rounds'] for r in rows),'roots_data':rows}
 OUT.write_text(json.dumps(payload,indent=2,allow_nan=False)+'\n',encoding='utf-8'); print(json.dumps({k:{x:y for x,y in v.items() if x!='roots_data'} for k,v in payload['modes'].items()},indent=2),flush=True)
if __name__=='__main__': main()
