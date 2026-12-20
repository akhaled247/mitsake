from __future__ import annotations
import copy, hashlib, json, time
from pathlib import Path
from collections import Counter
from scrabble_engine.game import Game
from scrabble_engine.lexicon import get_cached_lexicon, default_lexicon_path
from scrabble_engine.board import Board
from scrabble_engine.moves import Move, Placement
from scrabble_engine.native_bridge import native_solve_endgame_outcome_bounded,native_prove_endgame_outcome_bounded
from scrabble_engine.tiles import Tile
ROOT=Path(__file__).resolve().parents[2];EXP=ROOT/'ai-vault-scrabble'/'AI_Vault'/'experiments';OUT=EXP/'M1221_endgame_outcome_action_value_results.json';PROGRESS=EXP/'M1221_endgame_outcome_action_value_progress.jsonl';LEX=get_cached_lexicon(str(default_lexicon_path()))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def tile(t):return Tile('?',True) if t=='?' else Tile(t.upper(),t.islower())
def reconstruct(row):
 v=row['view'];g=Game(LEX,seed=1);g.board=Board()
 for r,line in enumerate(v['board']):
  for c,ch in enumerate(line):
   if ch!='.':g.board.place(r,c,tile(ch))
 own=tuple(tile(x) for x in v['rack']);unseen=Counter(v['unseen']);opp=tuple(tile(x) for x,n in unseen.items() for _ in range(n))
 if v['bag_count']!=0 or len(opp)!=v['opponent_rack_size']:raise ValueError('empty bag inventory mismatch')
 g.racks=[[],[]];g.racks[v['actor_seat']]=list(own);g.racks[1-v['actor_seat']]=list(opp);g.bag=[];g.scores=list(v['scores']);g.turn=v['actor_seat'];g.consecutive_zeros=v['consecutive_zeros'];g.over=False;g.end_reason=None;g.board.sync_placed_count();g.assert_tile_invariant();return g
def from_action(a):
 if a['kind']=='play':return Move(kind='play',placements=tuple(Placement(p['row'],p['col'],p['letter'],bool(p.get('is_blank',False))) for p in a['placements']))
 if a['kind']=='exchange':return Move(kind='exchange',exchange=tuple(a.get('exchange',())))
 return Move(kind='pass')
def category_after(state,root):
 if state.over:return (1 if state.scores[root]>state.scores[1-root] else 0 if state.scores[root]==state.scores[1-root] else -1,True,0,0.0)
 category,nodes,complete,ms=native_prove_endgame_outcome_bounded(state,root_player=root,time_budget_ms=250,max_rack_tiles=10)
 return (category if complete else None,bool(complete),int(nodes),float(ms))
def main():
 chosen=[]
 for cluster in range(13,25):
  found=None
  for gi in (0,1):
   p=EXP/f'M1126_depth2_cluster{cluster:02d}_game{gi}.trace.jsonl';events=[json.loads(x) for x in p.read_text(encoding='utf-8-sig').splitlines() if x]
   for i,e in enumerate(events):
    if e.get('event')!='decision_start' or e.get('engine')!='Mitsake':continue
    v=e['view'];n=len(v['rack'])+int(v['opponent_rack_size'])
    if v['bag_count']!=0 or not 7<=n<=10:continue
    done=next((x for x in events[i+1:] if x.get('event')=='decision_complete' and x.get('actor_seat')==e['actor_seat']),None)
    if done and done.get('valid') is True:found=(cluster,gi,e,done,p);break
   if found:break
  if found:chosen.append(found)
 rows=[]
 for cluster,gi,start,done,path in chosen:
  root=start['actor_seat'];g=reconstruct(start);actual=from_action(done['action']);base=copy.deepcopy(g);base.apply(actual);base.assert_tile_invariant()
  started=time.perf_counter();claimed,cand,root_complete,root_nodes,root_ms=native_solve_endgame_outcome_bounded(g,time_budget_ms=250,root_player=root,max_rack_tiles=10);root_wall=(time.perf_counter()-started)*1000
  trial=copy.deepcopy(g);trial.apply(cand);trial.assert_tile_invariant();cand_cat,cand_ok,cand_nodes,cand_ms=category_after(trial,root)
  base_cat,base_ok,base_nodes,base_ms=category_after(base,root)
  key=lambda m:(m.kind,tuple((p.row,p.col,p.letter,bool(p.is_blank)) for p in m.placements),tuple(m.exchange))
  row={'cluster':cluster,'game_index':gi,'rack_total':len(g.racks[0])+len(g.racks[1]),'candidate_action_changed':key(cand)!=key(actual),'root_proof_complete':bool(root_complete),'root_proof_claim_matches_action':bool(root_complete and cand_ok and claimed==cand_cat),'candidate_action_category':cand_cat,'candidate_action_proof_complete':cand_ok,'recorded_action_category':base_cat,'recorded_action_proof_complete':base_ok,'paired_category_delta':(cand_cat-base_cat) if cand_cat is not None and base_cat is not None else None,'root_nodes':int(root_nodes),'candidate_proof_nodes':cand_nodes,'recorded_proof_nodes':base_nodes,'root_wall_ms':root_wall,'candidate_proof_ms':cand_ms,'recorded_proof_ms':base_ms}
  rows.append(row)
  with PROGRESS.open('a',encoding='utf-8') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
  print(json.dumps({'cluster':cluster,'changed':row['candidate_action_changed'],'candidate':cand_cat,'recorded':base_cat,'paired':row['paired_category_delta'],'complete':[cand_ok,base_ok]}))
 import scrabble_native
 ext=next((p for p in Path(scrabble_native.__file__).parent.glob('*.pyd')),None)
 paired=[r['paired_category_delta'] for r in rows if r['paired_category_delta'] is not None]
 result={'experiment_id':'M1221','status':'ACTION_CATEGORY_DIAGNOSTIC_COMPLETE','positions':len(rows),'candidate_action_proofs':sum(r['candidate_action_proof_complete'] for r in rows),'recorded_action_proofs':sum(r['recorded_action_proof_complete'] for r in rows),'paired_complete_positions':len(paired),'paired_category_delta_mean':sum(paired)/len(paired) if paired else None,'candidate_wins_or_draws_proven':sum(r['candidate_action_category'] is not None and r['candidate_action_category']>=0 for r in rows),'recorded_wins_or_draws_proven':sum(r['recorded_action_category'] is not None and r['recorded_action_category']>=0 for r in rows),'source_hashes':{'endgame.rs':sha(ROOT/'mitsake/scrabble_native/src/endgame.rs'),'lib.rs':sha(ROOT/'mitsake/scrabble_native/src/lib.rs'),'extension':sha(ext) if ext else None,'traces':{p.name:sha(p) for _,_,_,_,p in chosen}},'positions_detail':rows,'game_outcomes_read':False,'strength_inference':'none'}
 OUT.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k!='positions_detail'},indent=2))
if __name__=='__main__':main()
