"""M-423 bounded exact-endgame replay; M-417 train/validation only."""
from __future__ import annotations
import json, os, statistics, sys, time
from pathlib import Path
from scrabble_engine.agents import SearchAgent
from scrabble_engine.endgame import game_from_public_view
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.board import Board
from scrabble_engine.tiles import Tile
from scrabble_engine.native_bridge import native_solve_exact

ROOT=Path(__file__).resolve().parents[2]
TRACE=ROOT/'ai-vault-scrabble'/'AI_Vault'/'experiments'/'traces'
os.environ['SCRABBLE_ENGINE']='rust'
STATES={(20267171,10),(20267202,13),(20267238,12)}

def to_view(row,lex):
 s=row['public_state']; board=Board()
 for r,line in enumerate(s['board']):
  for c,token in enumerate(line):
   if token!='.': board.place(r,c,Tile(token.upper(),token.islower()))
 rack=tuple(Tile('?',True) if t=='?' else Tile(t.upper(),t.islower()) for t in s['own_rack'])
 unseen={k:int(v) for k,v in s['unseen_counts'].items() if v}
 if sum(unseen.values())!=s['bag_count']+s['opponent_rack_size']: raise ValueError('public unseen/rack count mismatch')
 if s['bag_count']+s['opponent_rack_size']>6: raise ValueError('state not exact-endgame eligible')
 return PublicView(board,rack,unseen,s['opponent_rack_size'],s['bag_count'],tuple(s['scores']),s['player'],lex,'wespa_double',s['consecutive_zeros'])

def key(move):
 return (move.kind,tuple(sorted((p.row,p.col,p.letter,bool(p.is_blank)) for p in move.placements)),move.score)

def main():
 overall_started=time.perf_counter()
 rows=[]
 batches=[f'training-{i:02d}' for i in range(1,13)]+[f'validation-{i:02d}' for i in range(1,4)]
 for batch in batches:
  path=TRACE/f'M-417_{batch}.jsonl'
  for line in path.open(encoding='utf-8'):
   row=json.loads(line)
   if row.get('collection_id')!='M-417' or row.get('data_split') not in ('training','validation'): raise ValueError('split policy violation')
   if (row['seed'],row['turn_index']) in STATES: rows.append(row)
 if {(r['seed'],r['turn_index']) for r in rows}!=STATES: raise ValueError('M420 state set mismatch')
 lex=get_cached_lexicon(default_lexicon_path()); result=[]
 for row in sorted(rows,key=lambda x:(x['seed'],x['turn_index'])):
  view=to_view(row,lex); original=game_from_public_view(view)
  oracle_started=time.perf_counter(); oracle=native_solve_exact(original,root_player=view.player,max_rack_tiles=6)
  oracle_elapsed=(time.perf_counter()-oracle_started)*1000; samples=[]
  for rep in range(3):
   agent=SearchAgent(seed=int(row['seed'])+int(row['turn_index']),candidates=12,trials=8,rollout_depth=2,rollout_depth_ms_cap=5750,total_decision_deadline_ms=6000,search_cooperative_movegen_deadline=True,search_decision_deadline_reserve_ms=250,exact_endgame_tile_threshold=6,opponent_rack_model='uniform',reply_eval='max_score',rollout_utility='legacy',candidate_pool='equity_score_union',depth2_inner_eval='score',depth2_objective='spread',depth2_transition='legacy')
   t=time.perf_counter(); move=agent.choose(view); wall=(time.perf_counter()-t)*1000; stats=agent.last_stats
   if move is None: raise ValueError('bounded exact search returned no legal move')
   if wall>6250: raise ValueError(f'decision exceeded registered wall gate: {wall:.1f}ms')
   if stats.exact_endgame_fallback == (stats.exact_solves == 1): raise ValueError('exact completion/fallback flags conflict')
   advanced=game_from_public_view(view); advanced.apply(move)
   if advanced.over: utility=advanced.scores[view.player]-advanced.scores[1-view.player]; continuation_nodes=0
   else:
    continuation=native_solve_exact(advanced,root_player=view.player,max_rack_tiles=6); utility=continuation.score_diff; continuation_nodes=continuation.nodes
   if stats.exact_solves==1 and utility!=oracle.score_diff: raise ValueError('completed bounded solve disagrees with exact oracle')
   samples.append({'repeat':rep,'move':key(move),'full_decision_ms':wall,'exact_seconds':stats.exact_seconds,'exact_nodes':stats.exact_nodes,'exact_completed':stats.exact_solves==1,'exact_fallback':stats.exact_endgame_fallback,'depth2_trials':stats.depth2_trials_full,'cap_hit':stats.depth2_cap_hit,'root_generations':stats.root_generations,'root_legal_moves':stats.root_legal_moves,'decision_overrun_ms':stats.decision_deadline_overrun_ms,'fallback_exact_utility':utility,'fallback_continuation_nodes':continuation_nodes,'utility_regret_vs_oracle':oracle.score_diff-utility})
  entry={'split':row['data_split'],'seed':row['seed'],'turn_index':row['turn_index'],'collected_wall_ms':row['decision_elapsed_ms'],'oracle_score_diff':oracle.score_diff,'oracle_move':key(oracle.move) if oracle.move else ('pass',(),0),'oracle_nodes':oracle.nodes,'oracle_wall_ms':oracle_elapsed,'samples':samples}
  result.append(entry)
  print(f"{row['seed']}:{row['turn_index']} full={statistics.median(x['full_decision_ms'] for x in samples):.1f}ms exact={statistics.median(x['exact_seconds'] for x in samples):.2f}s complete={sum(x['exact_completed'] for x in samples)}/3 regret={statistics.median(x['utility_regret_vs_oracle'] for x in samples):.1f}",flush=True)
 output={'experiment_id':'M-423','status':'complete','test_split_opened':False,'budget_ms':5750,'total_deadline_ms':6000,'states':result,'total_wall_seconds':None}
 output['total_wall_seconds']=time.perf_counter()-overall_started
 target=ROOT/'ai-vault-scrabble'/'AI_Vault'/'experiments'/'M-423_deadline_aware_exact_endgame_results.json'; target.write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({'status':'complete','states':len(result),'calls':sum(len(e['samples']) for e in result),'test_split_opened':False,'total_wall_seconds':output['total_wall_seconds']},indent=2))
if __name__=='__main__':main()
