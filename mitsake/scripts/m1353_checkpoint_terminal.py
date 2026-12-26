"""M1353: six-world terminal comparison for preregistered changed roots."""
from __future__ import annotations
import hashlib,json,random,statistics,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; REPO=ROOT.parent; EXP=REPO/'ai-vault-scrabble/AI_Vault/experiments'
SCREEN=EXP/'M1353_screen.json'; OUT=EXP/'M1353_terminal.json'; PROGRESS=EXP/'M1353_terminal_progress.jsonl'
sys.path.insert(0,str(ROOT))
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scrabble_engine.native_bridge import native_list_plays
from scripts import m1328_disagreement_macondo_terminal_pilot as m

def keymove(view,key,lex):
 target=tuple(sorted((int(x[0]),int(x[1]),str(x[2]),bool(x[3])) for x in key))
 for play in native_list_plays(view.board,view.rack,lex):
  if play.placement_key()==target:return play
 raise RuntimeError('screen action no longer legal')
def bootstrap(values,seed):
 rng=random.Random(seed); n=len(values); draws=sorted(statistics.fmean(values[rng.randrange(n)] for _ in range(n)) for _ in range(20000))
 return [draws[499],draws[19499]]
def main():
 if OUT.exists() or PROGRESS.exists():raise SystemExit('refusing overwrite M1353 terminal artifacts')
 s=json.loads(SCREEN.read_text(encoding='utf-8-sig'))
 if s.get('stage')!='OUTCOME_BLIND_SCREEN_COMPLETE':raise RuntimeError('screen is not complete')
 changed={mode:[r for r in v['roots_data'] if r['changed']] for mode,v in s['modes'].items()}
 if max(map(len,changed.values()))<3:raise RuntimeError('registered terminal gate not reached')
 lex=get_cached_lexicon(default_lexicon_path()); all_rows={mode:[] for mode in ('control','treatment')}; started=time.perf_counter()
 with PROGRESS.open('x',encoding='utf-8',newline='\n') as progress:
  with m.MacondoSiuClient(m.MACONDO,data_path=m.MACONDO_DATA,lexicon='NWL23',letter_distribution='english',threads=m.MACONDO_THREADS,model='macondo-tf',onnx_threads=4,startup_timeout=60.0) as client:
   for mode in ('control','treatment'):
    rows=changed[mode]
    for root in rows:
     view=m.collect_root if False else None
     # The recorded view is public-only; normalize it to the actor's seat as M1328 does.
     raw=root['view']; actor=int(raw['player']); scores=raw['scores']
     from scrabble_engine.m692_public_data import deserialize_view
     view=deserialize_view({'board':[[None if x in ('.',None) else x for x in line] for line in raw['board']],
      'rack':list(raw['rack']),'unseen':raw['unseen'],'opponent_rack_size':int(raw['opponent_rack_size']),
      'bag_count':int(raw['bag_count']),'scores':[int(scores[actor]),int(scores[1-actor])],
      'player':0,'endgame_mode':str(raw.get('endgame_mode','wespa_double')),
      'consecutive_zeros':int(raw['consecutive_zeros'])},lex)
     actions={name:keymove(view,root['calls'][name]['action'],lex) for name in ('current','checkpoint')}
     paired=[]
     for wi in range(6):
      world_seed=int.from_bytes(hashlib.sha256(f'M1353:physical:{mode}:{root["cluster_hash"]}:{wi}'.encode()).digest()[:8],'big')
      hidden,bag=m.physical_assignment(view.unseen,view.opponent_rack_size,world_seed)
      world_id=f'M1353:{mode}:{root["cluster_hash"]}:{wi}'; arms={}
      for name in ('current','checkpoint'):
       result=m.play_terminal(view,hidden,bag,actions[name],world_id,client)
       m.replay_check(view,hidden,bag,int.from_bytes(hashlib.sha256(f'M1328:game:{world_id}'.encode()).digest()[:8],'big'),actions[name],result)
       arms[name]={'match_points':m.wdl(result['outcome']),'spread':int(result['spread']),'outcome':result['outcome'],'turns':int(result['turns'])}
      paired.append({'world':wi,'arms':arms,'delta_mp':arms['checkpoint']['match_points']-arms['current']['match_points'],'delta_spread':arms['checkpoint']['spread']-arms['current']['spread']})
      progress.write(json.dumps({'mode':mode,'cluster_hash':root['cluster_hash'],'world':wi,'replay_passed':True},separators=(',',':'))+'\n');progress.flush()
     all_rows[mode].append({'cluster_hash':root['cluster_hash'],'seed':root['seed'],'changed':True,'worlds':paired,'mean_delta_mp':statistics.fmean(x['delta_mp'] for x in paired),'mean_delta_spread':statistics.fmean(x['delta_spread'] for x in paired)})
 summary={'experiment':'M1353','stage':'ALL_CHANGED_ROOTS_TERMINAL_COMPLETE','continuation':'M1328 Macondo Zig v1.0.8 go auto; 2,000ms/decision; 4 threads','worlds_per_changed_root':6,'modes':{},'official_seeds_used':False,'elapsed_seconds':time.perf_counter()-started}
 for mode in ('control','treatment'):
  by_hash={r['cluster_hash']:r for r in all_rows[mode]}; screen_roots=s['modes'][mode]['roots_data']; values_mp=[];values_sp=[]
  for root in screen_roots:
   r=by_hash.get(root['cluster_hash']); values_mp.append(0.0 if r is None else r['mean_delta_mp']);values_sp.append(0.0 if r is None else r['mean_delta_spread'])
  summary['modes'][mode]={'roots':len(screen_roots),'changed_roots':len(by_hash),'terminal_games':12*len(by_hash),'all_root_mean_delta_mp':statistics.fmean(values_mp),'all_root_mp_ci95':bootstrap(values_mp,13530001 if mode=='control' else 13530002),'all_root_mean_delta_spread':statistics.fmean(values_sp),'all_root_spread_ci95':bootstrap(values_sp,13530003 if mode=='control' else 13530004),'changed_root_details':all_rows[mode]}
 OUT.write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n',encoding='utf-8')
 print(json.dumps({k:{x:y for x,y in v.items() if x!='changed_root_details'} for k,v in summary['modes'].items()},indent=2),flush=True)
if __name__=='__main__':main()


