from __future__ import annotations
import copy, hashlib, json, re, time
from pathlib import Path
from collections import Counter
from scrabble_engine.game import Game
from scrabble_engine.lexicon import get_cached_lexicon, default_lexicon_path
from scrabble_engine.board import Board
from scrabble_engine.moves import Move, Placement, generate_plays
from scrabble_engine.native_bridge import native_solve_endgame_outcome_bounded
from scrabble_engine.tiles import Tile

ROOT=Path(__file__).resolve().parents[2]
EXP=ROOT/'ai-vault-scrabble'/'AI_Vault'/'experiments'
OUT=EXP/'M1220_bounded_endgame_outcome_development_results.json'
PROGRESS=EXP/'M1220_bounded_endgame_outcome_development_progress.jsonl'
LEX=get_cached_lexicon(str(default_lexicon_path()))

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def tile(token):return Tile('?',True) if token=='?' else Tile(token.upper(),token.islower())
def move_key(m):
 if m.kind!='play':return (m.kind,tuple(m.exchange))
 return ('play',tuple((p.row,p.col,p.letter,bool(p.is_blank)) for p in m.placements))
def reconstructed(row):
 v=row['view']; g=Game(LEX,seed=1); g.board=Board()
 for r,line in enumerate(v['board']):
  for c,ch in enumerate(line):
   if ch!='.':g.board.place(r,c,tile(ch))
 own=tuple(tile(x) for x in v['rack'])
 unseen=Counter(v['unseen'])
 opp=tuple(tile(x) for x,n in unseen.items() for _ in range(n))
 if len(opp)!=v['opponent_rack_size'] or v['bag_count']!=0:raise ValueError('public empty-bag inventory mismatch')
 g.racks=[[],[]];g.racks[v['actor_seat']]=list(own);g.racks[1-v['actor_seat']]=list(opp);g.bag=[]
 g.scores=list(v['scores']);g.turn=v['actor_seat'];g.consecutive_zeros=v['consecutive_zeros'];g.over=False;g.end_reason=None
 g.board.sync_placed_count();g.assert_tile_invariant();return g

def main():
 chosen=[]
 for cluster in range(1,13):
  found=None
  for game_idx in (0,1):
   path=EXP/f'M1126_depth2_cluster{cluster:02d}_game{game_idx}.trace.jsonl'
   events=[json.loads(line) for line in path.read_text(encoding='utf-8-sig').splitlines() if line]
   for i,event in enumerate(events):
    if event.get('event')!='decision_start' or event.get('engine')!='Mitsake':continue
    v=event['view']; total=len(v['rack'])+int(v['opponent_rack_size'])
    if v['bag_count']!=0 or not 7<=total<=10:continue
    done=next((x for x in events[i+1:] if x.get('event')=='decision_complete' and x.get('actor_seat')==event['actor_seat']),None)
    if done is not None and done.get('valid') is True:
     found=(cluster,game_idx,event,done,path);break
   if found:break
  if found:chosen.append(found)
 if not chosen: print('eligible_positions=0; no solver calls')
 rows=[]
 for cluster,game_idx,start,done,path in chosen:
  state=reconstructed(start); actual=done['action']
  actual_key=('play',tuple((p['row'],p['col'],p['letter'],bool(p.get('is_blank',False))) for p in actual['placements'])) if actual['kind']=='play' else (actual['kind'],tuple(actual.get('exchange',())))
  # Recheck baseline legality using only the actor-visible state.
  legal={move_key(m) for m in generate_plays(state.board,state.racks[state.turn],LEX)}
  if not legal:legal.add(('pass',()))
  if actual_key not in legal and actual['kind']=='play':raise RuntimeError('recorded baseline action absent from legal set')
  started=time.perf_counter(); category,candidate,complete,nodes,reported_ms=native_solve_endgame_outcome_bounded(state,time_budget_ms=250,root_player=state.turn,max_rack_tiles=10); elapsed=(time.perf_counter()-started)*1000
  if move_key(candidate) not in legal:raise RuntimeError('outcome solver returned illegal root action')
  after=copy.deepcopy(state);after.apply(candidate);after.assert_tile_invariant()
  row={'cluster':cluster,'game_index':game_idx,'board_tile_count':state.board.tile_count(),'rack_total':len(state.racks[0])+len(state.racks[1]),'recorded_action_kind':actual['kind'],'action_changed':move_key(candidate)!=actual_key,'proof_completed':bool(complete),'nodes':int(nodes),'elapsed_ms':elapsed,'api_elapsed_ms':reported_ms,'candidate_move_key_sha256':hashlib.sha256(repr(move_key(candidate)).encode()).hexdigest()}
  rows.append(row)
  with PROGRESS.open('a',encoding='utf-8') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
  print(json.dumps({'cluster':cluster,'changed':row['action_changed'],'proof':complete,'ms':round(elapsed,1),'nodes':nodes}))
 import scrabble_native
 ext=next((p for p in Path(scrabble_native.__file__).parent.glob('*.pyd')),None)
 result={'experiment_id':'M1220','status':'DEVELOPMENT_SCREEN_COMPLETE','positions':len(rows),'proofs_completed':sum(x['proof_completed'] for x in rows),'actions_changed':sum(x['action_changed'] for x in rows),'mean_elapsed_ms':sum(x['elapsed_ms'] for x in rows)/len(rows) if rows else None,'max_elapsed_ms':max((x['elapsed_ms'] for x in rows),default=None),'budget_ms':250,'max_rack_tiles':10,'positions_detail':rows,'source_hashes':{'endgame.rs':sha(ROOT/'mitsake/scrabble_native/src/endgame.rs'),'lib.rs':sha(ROOT/'mitsake/scrabble_native/src/lib.rs'),'native_extension':sha(ext) if ext else None,'selected_trace_files':{str(path.name):sha(path) for _,_,_,_,path in chosen}},'proof_category_persisted':False,'game_outcomes_read':False,'strength_inference':'none'}
 OUT.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k!='positions_detail'},indent=2))
if __name__=='__main__':main()
