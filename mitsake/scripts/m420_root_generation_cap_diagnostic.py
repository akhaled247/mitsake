# M-420 preregistered diagnostic runner: M-417 train/validation only.
from __future__ import annotations
import json, os, statistics, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
MITS=ROOT/'mitsake'; os.environ['SCRABBLE_ENGINE']='rust'; sys.path.insert(0,str(MITS))
from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scrabble_engine.tiles import Tile
from scrabble_engine.board import Board

TRACES=ROOT/'ai-vault-scrabble'/'AI_Vault'/'experiments'/'traces'
BATCHES=[f'training-{i:02d}' for i in range(1,13)]+[f'validation-{i:02d}' for i in range(1,4)]
def view(row,lex):
 s=row['public_state']; b=Board()
 for r,line in enumerate(s['board']):
  for c,t in enumerate(line):
   if t!='.': b.place(r,c,Tile(t.upper(),t.islower()))
 rack=tuple(Tile('?',True) if t=='?' else Tile(t.upper(),t.islower()) for t in s['own_rack'])
 unseen={k:int(v) for k,v in s['unseen_counts'].items() if v}
 if sum(unseen.values())!=int(s['bag_count'])+int(s['opponent_rack_size']): raise ValueError('public unseen count mismatch')
 return PublicView(b,rack,unseen,int(s['opponent_rack_size']),int(s['bag_count']),tuple(s['scores']),int(s['player']),lex,'wespa_double',int(s['consecutive_zeros']))
def main():
 rows=[]
 for batch in BATCHES:
  path=TRACES/f'M-417_{batch}.jsonl'
  for line in path.open(encoding='utf-8'):
   row=json.loads(line)
   if row.get('collection_id')!='M-417' or row.get('data_split') not in ('training','validation'): raise ValueError('split guard')
   if row['decision_elapsed_ms']>6000: rows.append(row)
 if len(rows)!=3: raise ValueError(f'expected 3 audited outliers, got {len(rows)}')
 lex=get_cached_lexicon(default_lexicon_path()); out=[]
 for i,row in enumerate(rows):
  agent=SearchAgent(seed=int(row['seed'])+int(row['turn_index']),candidates=12,trials=8,rollout_depth=2,rollout_depth_ms_cap=5750,total_decision_deadline_ms=6000,search_cooperative_movegen_deadline=True,search_decision_deadline_reserve_ms=250,exact_endgame_tile_threshold=6,opponent_rack_model='uniform',reply_eval='max_score',rollout_utility='legacy',candidate_pool='equity_score_union',depth2_inner_eval='score',depth2_objective='spread',depth2_transition='legacy')
  v=view(row,lex); samples=[]
  for rep in range(3):
   t=time.perf_counter(); move=agent.choose(v); wall=(time.perf_counter()-t)*1000; st=agent.last_stats
   if st.exact_solves <= 0 or st.exact_seconds <= 0: raise RuntimeError('exact solver telemetry missing; stop before counting this replay')
   samples.append({'repeat':rep,'full_wall_ms':wall,'stats_full_wall_ms':st.full_decision_wall_ms,'exact_seconds':st.exact_seconds,'exact_solves':st.exact_solves,'post_exact_root_movegen_ms':st.root_gen_seconds*1000.0,'native_call_ms':st.native_search_call_ms,'root_movegen_ms':st.root_movegen_ms,'rollout_elapsed_ms':st.rollout_elapsed_ms,'depth2_cap_hit':st.depth2_cap_hit,'movegen_deadline_interrupted':st.movegen_deadline_interrupted,'depth2_trials_full':st.depth2_trials_full,'depth2_trials_fallback':st.depth2_trials_fallback_depth1,'legal_return':move is not None})
  out.append({'split':row['data_split'],'batch_id':row['batch_id'],'seed':row['seed'],'game_index':row['game_index'],'turn_index':row['turn_index'],'collected_elapsed_ms':row['decision_elapsed_ms'],'samples':samples})
  print(f'outlier {i+1}/3 {row["data_split"]} {row["seed"]}:{row["turn_index"]} full={statistics.median(x["full_wall_ms"] for x in samples):.1f} exact={statistics.median(x["exact_seconds"] for x in samples):.2f}s native={statistics.median(x["native_call_ms"] for x in samples):.1f}ms',flush=True)
 result={'experiment_id':'M-420','status':'complete','purpose':'compute-stage diagnostic only; no strength inference','test_split_opened':False,'states':out,'run_seconds':None}
 result['run_seconds']=sum(x['full_wall_ms'] for r in out for x in r['samples'])/1000
 target=ROOT/'ai-vault-scrabble'/'AI_Vault'/'experiments'/'M-420_root_generation_cap_diagnostic_results.json'; target.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({'status':result['status'],'states':len(out),'samples':sum(len(x['samples']) for x in out),'run_seconds':result['run_seconds'],'test_split_opened':False},indent=2))
if __name__=='__main__': main()
