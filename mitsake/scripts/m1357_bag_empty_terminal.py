"""M1357 paired bag-empty fixed-action terminal comparison."""
from __future__ import annotations
import hashlib,json,random,statistics,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent;EXP=REPO/'ai-vault-scrabble/AI_Vault/experiments'
SCREEN=EXP/'M1357_action_screen.json';OUT=EXP/'M1357_terminal.json';PROGRESS=EXP/'M1357_terminal_progress.jsonl'
sys.path.insert(0,str(ROOT))
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.native_bridge import native_list_plays
from scrabble_engine.moves import pass_move
from scripts import m1328_disagreement_macondo_terminal_pilot as m

def action(view,key,lex):
 if key['kind']=='pass':return pass_move()
 if key['kind']!='play':raise RuntimeError('unsupported bag-empty root action')
 target=tuple(sorted((int(x[0]),int(x[1]),str(x[2]),bool(x[3])) for x in key['placements']))
 for move in native_list_plays(view.board,view.rack,lex):
  if move.placement_key()==target:return move
 raise RuntimeError('frozen bag-empty action is not legal')
def bootstrap(values,seed):
 rng=random.Random(seed);n=len(values);draws=sorted(statistics.fmean(values[rng.randrange(n)] for _ in range(n)) for _ in range(20000));return [draws[499],draws[19499]]
def main():
 if not SCREEN.is_file():raise RuntimeError('M1357 action screen missing')
 if OUT.exists() or PROGRESS.exists():raise SystemExit('refusing M1357 terminal overwrite')
 screen=json.loads(SCREEN.read_text(encoding='utf-8-sig'));eligible=bool(screen.get('terminal_gate'))
 if not eligible:
  OUT.write_text(json.dumps({'experiment':'M1357','stage':'CLOSE_NO_TERMINAL_GATE','reason':'fewer than four action changes or median savings below 100ms','terminal_games':0,'outcomes_read':False},indent=2)+'\n',encoding='utf-8');print('CLOSE_NO_TERMINAL_GATE');return
 changed=[r for r in screen['roots_data'] if r['changed']]
 if len(changed)<4:raise RuntimeError('screen gate mismatch')
 lex=get_cached_lexicon(default_lexicon_path());results=[];started=time.perf_counter()
 with PROGRESS.open('x',encoding='utf-8',newline='\n') as progress:
  with m.MacondoSiuClient(m.MACONDO,data_path=m.MACONDO_DATA,lexicon='NWL23',letter_distribution='english',threads=4,model='macondo-tf',onnx_threads=4,startup_timeout=60.0) as client:
   for root in changed:
    raw=root['view'];view=deserialize_view({'board':raw['board'],'rack':raw['rack'],'unseen':raw['unseen'],'opponent_rack_size':raw['opponent_rack_size'],'bag_count':raw['bag_count'],'scores':raw['scores'],'player':0,'endgame_mode':raw['endgame_mode'],'consecutive_zeros':raw['consecutive_zeros']},lex)
    if view.bag_count!=0 or sum(view.unseen.values())!=view.opponent_rack_size:raise RuntimeError('bag-empty public rack invariant failed')
    assignment_seed=int.from_bytes(hashlib.sha256(f'M1357:known-rack:{root["root_hash"]}'.encode()).digest()[:8],'big');hidden,bag=m.physical_assignment(view.unseen,view.opponent_rack_size,assignment_seed)
    if bag or sorted(hidden)!=sorted([token for token,count in view.unseen.items() for _ in range(int(count))]):raise RuntimeError('bag-empty assignment is not the uniquely known opponent rack')
    world_id=f'M1357:{root["root_hash"]}';arms={}
    for arm in ('depth2_capfill','cheap6x4'):
     move=action(view,root['calls'][arm]['action'],lex);result=m.play_terminal(view,hidden,bag,move,world_id,client)
     seed=int.from_bytes(hashlib.sha256(f'M1328:game:{world_id}'.encode()).digest()[:8],'big');m.replay_check(view,hidden,bag,seed,move,result)
     arms[arm]={'match_points':m.wdl(result['outcome']),'spread':int(result['spread']),'outcome':result['outcome'],'turns':int(result['turns']),'replay_passed':True}
    delta=arms['cheap6x4']['match_points']-arms['depth2_capfill']['match_points']
    results.append({'root_hash':root['root_hash'],'seed':root['seed'],'arms':arms,'delta_mp':delta,'delta_spread':arms['cheap6x4']['spread']-arms['depth2_capfill']['spread']})
    progress.write(json.dumps({'root_hash':root['root_hash'],'paired_replay_passed':True},separators=(',',':'))+'\n');progress.flush()
 by_hash={r['root_hash']:r for r in results};mp=[];sp=[]
 for root in screen['roots_data']:
  row=by_hash.get(root['root_hash']);mp.append(0.0 if row is None else row['delta_mp']);sp.append(0.0 if row is None else row['delta_spread'])
 negative=sum(v<0 for v in mp);mean=statistics.fmean(mp);ci=bootstrap(mp,13570011)
 median_saved=float(screen['median_saved_ms']);safe=negative==0 and mean>=0 and ci[0]>=0 and median_saved>=100.0
 payload={'experiment':'M1357','stage':'ADVANCE_TO_BUDGET_TRANSFER_PANEL' if safe else 'CLOSE_CHEAP_BAGLESS_POLICY_UNSAFE_OR_UNPROVEN','continuation':'M1328 Macondo Zig v1.0.8 go auto, 2,000ms/decision; current SearchAgent 6x4 elsewhere','roots':len(screen['roots_data']),'changed_roots':len(changed),'terminal_pairs':len(results),'terminal_games':2*len(results),'negative_root_mp_transitions':negative,'all_root_mean_delta_mp':mean,'all_root_mp_ci95_cluster':ci,'all_root_mean_delta_spread':statistics.fmean(sp),'all_root_spread_ci95_cluster':bootstrap(sp,13570012),'median_decision_saved_ms':median_saved,'safe_transfer_gate':safe,'all_replays_passed':all(a['replay_passed'] for r in results for a in r['arms'].values()),'roots_data':results,'elapsed_seconds':time.perf_counter()-started,'official_seeds_used':False}
 OUT.write_text(json.dumps(payload,indent=2,allow_nan=False)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in payload.items() if k!='roots_data'},indent=2),flush=True)
if __name__=='__main__':main()
