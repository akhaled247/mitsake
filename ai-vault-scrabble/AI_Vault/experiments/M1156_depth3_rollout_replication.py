"""M1156: matched-world depth-3 response rollout versus depth-2."""
from __future__ import annotations
import argparse,hashlib,json,random,statistics,sys,time
from collections import Counter
from pathlib import Path
EXP=Path(__file__).resolve().parent; ROOT=EXP.parents[2]
sys.path.insert(0,str(ROOT/'mitsake'));sys.path.insert(0,str(EXP))
from scrabble_engine.agents import _board_after,_rank_search_candidates,_subtract_keys,_tile_key,_tiles_after_play
from scrabble_engine.evaluate import leave_value,remaining_letters
from scrabble_engine.klv2_reader import configured_klv2_path,lexicon_uses_klv2
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scrabble_engine.moves import generate_plays,generate_plays_best
from M1127_static_exchange_opportunity_diagnostic import parse_view
from M1144_depth2_eight_trial_screen import action_key
FIX=EXP/'M1156_frozen_fixtures.json';OUT=EXP/'M1156_depth3_rollout_results.json';PROG=EXP/'M1156_progress.jsonl'
DISC=16;HOLD=32

def rid(m):return hashlib.sha256(repr(m.placement_key()).encode()).hexdigest()[:16]
def seed(s):return int.from_bytes(hashlib.sha256(s.encode()).digest()[:8],'big')
def tiles(xs):return [Tile('?',True) if x=='?' else Tile(x,False) for x in xs]
from scrabble_engine.tiles import Tile

def sample_world(v,key):
 q=list(v.unseen.elements());random.Random(seed(key)).shuffle(q);return q[:v.opponent_rack_size],q[v.opponent_rack_size:]
def draw(rack,bag):
 n=min(7-len(rack),len(bag));xs=bag[:n];del bag[:n];rack.extend(tiles(xs))

def root_state(v,m,opp_tokens,bag_tokens):
 bag=list(bag_tokens);op=tiles(opp_tokens);our=_tiles_after_play(list(v.rack),m.placements);board=_board_after(v.board,m);draw(our,bag)
 if len(our)!=7:raise RuntimeError('root refill failed')
 return board,our,op,bag

def apply_best(board,rack,bag,lex):
 move=generate_plays_best(board,rack,lex).best
 if move is None:return board,rack,0,None
 score=move.score;board=_board_after(board,move);rack=_tiles_after_play(rack,move.placements);draw(rack,bag)
 return board,rack,score,move

def final_leave(rack,board,lex):
 m=generate_plays_best(board,rack,lex).best
 if m is None:return 0,leave_value([_tile_key(t) for t in rack],lexicon_name=lex.name)
 return m.score,leave_value(remaining_letters(rack,m.placements),lexicon_name=lex.name)

def rollout(v,m,opp_tokens,bag_tokens,depth):
 t=time.perf_counter();board,our,opp,bag=root_state(v,m,opp_tokens,bag_tokens)
 board,opp,s1,_=apply_best(board,opp,bag,v.lexicon)
 board,our,s2,_=apply_best(board,our,bag,v.lexicon)
 s3=0
 if depth==3:board,opp,s3,_=apply_best(board,opp,bag,v.lexicon)
 c,leave=final_leave(our,board,v.lexicon)
 if board.tile_count()+len(our)+len(opp)+len(bag)!=100:raise RuntimeError('post-rollout tile conservation failed')
 return {'utility':m.score-s1+s2-s3+leave,'seconds':time.perf_counter()-t}

def hierarchical(rows,key):
 rng=random.Random(1155);vals=[]
 for _ in range(10000):
  ss=[rng.choice(rows) for __ in rows];v=[]
  for r in ss:
   xs=r[key];v.extend(rng.choice(xs) for __ in xs)
  vals.append(sum(v)/len(v))
 vals.sort();return [vals[249],vals[9749]]

def select(lex):
 pools={'early':[],'middle':[]}
 for cl in range(25,37):
  path=EXP/f'M1126_depth2_cluster{cl:02d}_game1.trace.jsonl';pending=None;found=set()
  for line in path.read_text(encoding='utf-8').splitlines():
   e=json.loads(line)
   if e.get('event')=='decision_start':pending=e;continue
   if e.get('event')!='decision_complete' or pending is None:continue
   if e.get('engine')=='Mitsake':
    raw=pending['view'];bag=int(raw['bag_count']);phase='early' if bag>=45 else 'middle' if bag>=20 else None;act=e.get('action',{})
    if phase and phase not in found and act.get('kind')=='play' and len(raw['rack'])==7:
     v=parse_view(raw,lex)
     if sum(v.unseen.values())!=v.opponent_rack_size+v.bag_count or v.board.tile_count()+7+v.opponent_rack_size+v.bag_count!=100:raise RuntimeError('preflight inventory failure')
     plays=generate_plays(v.board,v.rack,lex);actual=next((x for x in plays if x.placement_key()==action_key(act)),None);roots=_rank_search_candidates(plays,v,candidates=6,candidate_pool='equity')
     if actual is not None and len(roots)==6:
      payload=json.dumps({'view':raw,'action':act},sort_keys=True,separators=(',',':'))
      pools[phase].append({'cluster':cl,'phase':phase,'view':raw,'action':act,'hash':hashlib.sha256(payload.encode()).hexdigest(),'roots':[rid(x) for x in roots]});found.add(phase)
   pending=None
 used=set();out=[]
 for phase in ('early','middle'):
  n=0
  for x in pools[phase]:
   if x['cluster'] in used:continue
   out.append(x);used.add(x['cluster']);n+=1
   if n==6:break
  if n!=6:raise RuntimeError('could not select six '+phase)
 return out

def execute(lex):
 frozen=json.loads(FIX.read_text(encoding='utf-8'))['fixtures'];results=[];start=time.perf_counter();PROG.write_text('',encoding='utf-8')
 for row in frozen:
  v=parse_view(row['view'],lex);plays=generate_plays(v.board,v.rack,lex);roots=_rank_search_candidates(plays,v,candidates=6,candidate_pool='equity')
  if [rid(x) for x in roots]!=row['roots']:raise RuntimeError('frozen roots changed')
  worlds=[sample_world(v,f'M1156|{row["hash"]}|{i}') for i in range(DISC+HOLD)]
  for op,b in worlds:
   if Counter(op+b)!=v.unseen:raise RuntimeError('world multiset mismatch')
  u2=[[] for _ in roots];u3=[[] for _ in roots];t2=t3=0.0
  for op,b in worlds[:DISC]:
   for j,m in enumerate(roots):
    a=rollout(v,m,op,b,2);z=rollout(v,m,op,b,3);u2[j].append(a['utility']);u3[j].append(z['utility']);t2+=a['seconds'];t3+=z['seconds']
  c=max(range(6),key=lambda j:(statistics.mean(u2[j]),-j));k=max(range(6),key=lambda j:(statistics.mean(u3[j]),-j))
  delta=[]
  for op,b in worlds[DISC:]:delta.append(rollout(v,roots[k],op,b,3)['utility']-rollout(v,roots[c],op,b,3)['utility'])
  results.append({'phase':row['phase'],'cluster':row['cluster'],'view_hash':row['hash'],'control_root':roots[c].placement_key(),'candidate_root':roots[k].placement_key(),
    'changed':c!=k,'control_discovery_depth2':statistics.mean(u2[c]),'control_discovery_depth3':statistics.mean(u3[c]),'candidate_discovery_depth3':statistics.mean(u3[k]),
    'heldout_depth3_utility_deltas':delta,'mean_utility_delta':statistics.mean(delta),'work_ratio':t3/max(1e-9,t2)})
  PROG.open('a',encoding='utf-8').write(json.dumps({'completed':len(results),'total':len(frozen),'cluster':row['cluster'],'elapsed_seconds':time.perf_counter()-start})+'\n')
 mu=statistics.mean(r['mean_utility_delta'] for r in results);ph={p:{'n':sum(r['phase']==p for r in results),'changed':sum(r['phase']==p and r['changed'] for r in results),'mean_delta':statistics.mean(r['mean_utility_delta'] for r in results if r['phase']==p)} for p in ('early','middle')}
 ratios=sorted(r['work_ratio'] for r in results)
 report={'experiment':'M1156','status':'COMPLETE_DEPTH3_ROLLOUT_SCREEN','views':len(results),'changed':sum(r['changed'] for r in results),'mean_heldout_depth3_delta':mu,'hierarchical_95_ci':hierarchical(results,'heldout_depth3_utility_deltas'),'phase_summary':ph,'p90_depth3_to_depth2_work_ratio':ratios[10],'runtime_seconds':time.perf_counter()-start,'results':results,
 'limitations':['development proxy, not game outcomes','uniform hidden opponent rack model','finite six-root pool','historical M1126 game1 views, fresh positions but not fresh match seeds'],
 'sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (Path(__file__),Path(default_lexicon_path()),Path(configured_klv2_path()),ROOT/'mitsake/scrabble_engine/agents.py',ROOT/'mitsake/scrabble_native/src/lib.rs')}}
 OUT.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in report.items() if k!='results'},indent=2))

def main():
 ap=argparse.ArgumentParser();ap.add_argument('mode',choices=('preflight','execute'));a=ap.parse_args();lex=get_cached_lexicon(str(default_lexicon_path()))
 if not lexicon_uses_klv2(lex.name):raise RuntimeError('KLV2 unavailable')
 if a.mode=='preflight':
  if any(p.exists() for p in (FIX,OUT,PROG)):raise RuntimeError('refusing overwrite')
  rows=select(lex);FIX.write_text(json.dumps({'experiment':'M1156','status':'PREFLIGHT_PASS_BEFORE_SAMPLING','fixtures':rows},indent=2)+'\n',encoding='utf-8')
  print(json.dumps({'status':'PREFLIGHT_PASS','views':len(rows),'clusters':[r['cluster'] for r in rows],'phases':dict(Counter(r['phase'] for r in rows))},indent=2));return
 if not FIX.exists() or OUT.exists():raise RuntimeError('missing frozen fixtures or existing output')
 execute(lex)
if __name__=='__main__':main()
