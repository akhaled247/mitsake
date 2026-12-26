"""M1357 bag-empty action comparison and isolated Macondo smoke."""
from __future__ import annotations
import argparse,hashlib,json,platform,statistics,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent;EXP=REPO/'ai-vault-scrabble/AI_Vault/experiments'
PR=EXP/'M1357_bag_empty_budget_safety_preregistration.md';FREEZE=EXP/'M1357_source_freeze.json';SMOKE=EXP/'M1357_smoke.json';SCREEN=EXP/'M1357_action_screen.json'
sys.path.insert(0,str(ROOT))
from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scrabble_engine.moves import pass_move,notation
from scrabble_engine.native_bridge import native_best_play

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def action_key(mv):return {'kind':str(mv.kind),'placements':[[int(p.row),int(p.col),str(p.letter),bool(p.is_blank)] for p in mv.placements],'exchange':[t.token() for t in getattr(mv,'exchange',())]}
def view_data(v):return {'board':[[None if t is None else t.token() for t in row] for row in v.board.grid],'rack':sorted(t.token() for t in v.rack),'unseen':dict(v.unseen),'opponent_rack_size':int(v.opponent_rack_size),'bag_count':int(v.bag_count),'scores':[int(x) for x in v.scores],'player':int(v.player),'endgame_mode':v.endgame_mode,'consecutive_zeros':int(v.consecutive_zeros)}
def eligible(seed,lex):
 game=Game.new(lex,seed=seed,endgame_mode='wespa_double')
 for ply in range(140):
  if game.over:return None
  view=game.public_view()
  if view.player==0 and view.bag_count==0 and len(view.rack)+view.opponent_rack_size>6:
   return {'seed':seed,'ply':ply,'view':view}
  move=native_best_play(game.board,game.racks[game.turn],lex).best;game.apply(move if move is not None else pass_move())
 return None
def settings(seed,cheap):
 return SearchAgent(seed=seed,candidates=6 if cheap else 12,trials=4 if cheap else 8,
  rollout_depth=1 if cheap else 2,rollout_depth_ms_cap=1200.0,
  candidate_pool='equity' if cheap else 'equity4_score8_capfill',reply_eval='max_score',
  rollout_utility='legacy',exact_endgame=True,exact_endgame_tile_threshold=6,
  reject_score_sacrifice_override=True,total_decision_deadline_ms=2000.0,
  search_cooperative_movegen_deadline=True,search_decision_deadline_reserve_ms=20.0,
  decision_trace=True)
def call(root,cheap):
 arm='cheap6x4' if cheap else 'depth2_capfill';seed=int(hashlib.sha256(f'M1357:rng:{root["seed"]}:{root["ply"]}'.encode()).hexdigest()[:16],16)
 a=settings(seed,cheap);cpu=time.process_time();wall=time.perf_counter();move=a.choose(root['view']);elapsed=(time.perf_counter()-wall)*1000;cpu_ms=(time.process_time()-cpu)*1000
 if move is None or elapsed>2050:raise RuntimeError('M1357 decision missing or over 2050ms')
 s=a.last_stats
 return {'action':action_key(move),'notation':notation(root['view'].board,move),'elapsed_ms':elapsed,'process_cpu_ms':cpu_ms,'full':int(getattr(s,'depth2_trials_full',0)),'fallback':int(getattr(s,'depth2_trials_fallback_depth1',0)),'simulations':int(getattr(s,'simulations',0)),'visits':[int(x) for x in getattr(s,'depth2_candidate_visits',[])],'cap_hit':bool(getattr(s,'depth2_cap_hit',False))}
def freeze():
 import scrabble_native
 mac=REPO/'.tools/macondo-v1.0.8/unpacked/macondo-zig.exe';model=REPO/'.tools/macondo-v1.0.8/unpacked/data/strategy/default/models/macondo-tf/1/model.onnx'
 paths=[Path(__file__).resolve(),ROOT/'scripts/m1357_bag_empty_terminal.py',PR,ROOT/'scripts/m1328_disagreement_macondo_terminal_pilot.py',ROOT/'scrabble_engine/agents.py',ROOT/'scrabble_engine/game.py',ROOT/'scrabble_engine/endgame.py',ROOT/'scrabble_engine/evaluate.py',ROOT/'scrabble_engine/native_bridge.py',ROOT/'scrabble_engine/macondo_cgp.py',ROOT/'scrabble_engine/macondo_move.py',ROOT/'scrabble_engine/macondo_siu.py',ROOT/'scrabble_native/src/search.rs',ROOT/'scrabble_native/src/lib.rs',default_lexicon_path(),Path(scrabble_native.__file__).resolve(),next(Path(scrabble_native.__file__).resolve().parent.glob('scrabble_native*.pyd')),mac,model]
 klv=ROOT/'assets/klv2/nwl23.klv2'
 if klv.is_file():paths.append(klv)
 if any(not p.is_file() for p in paths):raise RuntimeError('missing M1357 freeze dependency')
 return {'experiment':'M1357','stage':'FROZEN_BEFORE_SMOKE','git_head':subprocess.run(['git','rev-parse','HEAD'],cwd=REPO,check=True,capture_output=True,text=True).stdout.strip(),'python':sys.version,'platform':platform.platform(),'sha256':{str(p.relative_to(REPO)).replace('\\','/'):sha(p) for p in paths},'macondo_revision':'v1.0.8+NWL23','smoke_seeds':[13570001,13570008],'holdout_seeds':[13570101,13570148]}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--smoke',action='store_true');args=ap.parse_args()
 if not FREEZE.exists():
  if SMOKE.exists() or SCREEN.exists():raise RuntimeError('M1357 outputs exist before source freeze')
  FREEZE.write_text(json.dumps(freeze(),indent=2)+'\n',encoding='utf-8')
 lex=get_cached_lexicon(default_lexicon_path())
 if args.smoke:
  if SMOKE.exists():raise SystemExit('refusing M1357 smoke overwrite')
  root=None
  for seed in range(13570001,13570009):
   root=eligible(seed,lex)
   if root:break
  if root is None:raise RuntimeError('no bag-empty non-exact smoke root')
  calls={}
  for label,cheap in [('depth2_capfill',False),('cheap6x4',True)]:calls[label]=call(root,cheap)
  from scripts import m1328_disagreement_macondo_terminal_pilot as m
  from scrabble_engine.m683_rollout import physical_assignment
  from scrabble_engine.moves import generate_plays
  legal=generate_plays(root['view'].board,root['view'].rack,lex)
  if any((result['action']['kind']=='play' and not any(x.placement_key()==tuple(sorted((int(v[0]),int(v[1]),str(v[2]),bool(v[3])) for v in result['action']['placements'])) for x in legal)) or result['action']['kind'] not in ('play','pass') for result in calls.values()):raise RuntimeError('smoke action not legal')
  world_seed=13570009;hidden,bag=physical_assignment(root['view'].unseen,root['view'].opponent_rack_size,world_seed)
  if bag:raise RuntimeError('bag-empty smoke produced a nonempty bag')
  world_id=f'M1357:smoke:{root["seed"]}:{root["ply"]}';passes=[]
  with m.MacondoSiuClient(m.MACONDO,data_path=m.MACONDO_DATA,lexicon='NWL23',letter_distribution='english',threads=4,model='macondo-tf',onnx_threads=4,startup_timeout=60.0) as client:
   for name in ('depth2_capfill','cheap6x4'):
    from scrabble_engine.native_bridge import native_list_plays
    key=calls[name]['action'];target=tuple(sorted((int(x[0]),int(x[1]),str(x[2]),bool(x[3])) for x in key['placements']));move=next((x for x in native_list_plays(root['view'].board,root['view'].rack,lex) if x.placement_key()==target),None) if key['kind']=='play' else pass_move()
    result=m.play_terminal(root['view'],hidden,bag,move,world_id,client);replay_seed=int.from_bytes(hashlib.sha256(f'M1328:game:{world_id}'.encode()).digest()[:8],'big');m.replay_check(root['view'],hidden,bag,replay_seed,move,result);passes.append(bool(result['terminal']))
  if not all(passes):raise RuntimeError('M1357 terminal smoke incomplete')
  payload={'experiment':'M1357','stage':'SMOKE_PASS','root_seed':root['seed'],'ply':root['ply'],'bag_count':0,'rack_total':len(root['view'].rack)+root['view'].opponent_rack_size,'calls':calls,'paired_terminal_replays_passed':passes,'outcomes_read':False,'smoke_excluded_from_holdout':True}
  SMOKE.write_text(json.dumps(payload,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in payload.items() if k!='calls'},indent=2),flush=True);return
 if not SMOKE.exists() or json.loads(SMOKE.read_text(encoding='utf-8-sig')).get('stage')!='SMOKE_PASS':raise RuntimeError('M1357 terminal smoke must pass')
 if SCREEN.exists():raise SystemExit('refusing M1357 screen overwrite')
 roots=[]
 for seed in range(13570101,13570149):
  r=eligible(seed,lex)
  if r:roots.append(r)
  if len(roots)==16:break
 if len(roots)<12:raise RuntimeError(f'only {len(roots)} bag-empty non-exact roots')
 rows=[];started=time.perf_counter()
 for r in roots:
  h=hashlib.sha256(f'M1357:{r["seed"]}:{r["ply"]}'.encode()).hexdigest();order=[False,True] if int(h[:2],16)%2==0 else [True,False];calls={}
  for cheap in order:calls['cheap6x4' if cheap else 'depth2_capfill']=call(r,cheap)
  rows.append({'seed':r['seed'],'ply':r['ply'],'root_hash':h,'view':view_data(r['view']),'score_margin':int(r['view'].scores[0]-r['view'].scores[1]),'own_rack_size':len(r['view'].rack),'opponent_rack_size':r['view'].opponent_rack_size,'calls':calls,'changed':calls['depth2_capfill']['action']!=calls['cheap6x4']['action'],'saved_ms':calls['depth2_capfill']['elapsed_ms']-calls['cheap6x4']['elapsed_ms']})
 savings=[r['saved_ms'] for r in rows];median=statistics.median(savings);changed=sum(r['changed'] for r in rows);gate=changed>=4 and median>=100.0
 payload={'experiment':'M1357','stage':'ADVANCE_TO_TERMINAL' if gate else 'CLOSE_NO_TERMINAL_GATE','source_freeze_sha256':sha(FREEZE),'smoke_sha256':sha(SMOKE),'prereg_sha256':sha(PR),'roots':len(rows),'changed_actions':changed,'median_saved_ms':median,'mean_saved_ms':statistics.fmean(savings),'terminal_gate':gate,'max_decision_ms':max(c['elapsed_ms'] for r in rows for c in r['calls'].values()),'roots_data':rows,'outcomes_read':False,'official_seeds_used':False,'elapsed_seconds':time.perf_counter()-started}
 SCREEN.write_text(json.dumps(payload,indent=2,allow_nan=False)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in payload.items() if k!='roots_data'},indent=2),flush=True)
if __name__=='__main__':main()

