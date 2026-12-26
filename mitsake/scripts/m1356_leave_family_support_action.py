"""M1356 paired fixed-width leave-family support action screen."""
from __future__ import annotations
import argparse,hashlib,json,platform,subprocess,sys,time
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent;EXP=REPO/'ai-vault-scrabble/AI_Vault/experiments'
PR=EXP/'M1356_leave_family_support_action_preregistration.md';AMEND=EXP/'M1356_protocol_amendment_01.md';FREEZE=EXP/'M1356_source_freeze.json';SMOKE=EXP/'M1356_smoke.json';OUT=EXP/'M1356_action_screen.json'
sys.path.insert(0,str(ROOT))
from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.evaluate import equity,remaining_letters
from scrabble_engine.klv2_reader import configured_klv2_path
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scrabble_engine.moves import pass_move
from scrabble_engine.native_bridge import native_best_play,native_rank_search_candidates

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def ident(m):return tuple((int(p.row),int(p.col),str(p.letter),bool(p.is_blank)) for p in m.placements)
def family(v,m):return tuple(sorted(remaining_letters(v.rack,m.placements)))
def move_key(m):return [[r,c,l,b] for r,c,l,b in ident(m)]
def native_key(m):return [(int(p.row),int(p.col),ord(str(p.letter))-ord('A'),bool(p.is_blank)) for p in m.placements]
def make_support(v):
 base=native_rank_search_candidates(v,candidates=12,candidate_pool='equity4_score8')
 top32=native_rank_search_candidates(v,candidates=32,candidate_pool='equity')
 if not base:return [],[],[]
 fams=[family(v,m) for m in base];counts=Counter(fams);values={ident(m):equity(v.board,v.rack,m,lexicon_name=v.lexicon.name) for m in base}
 top_score=max(base,key=lambda m:(int(m.score),tuple(reversed(ident(m)))))
 protected={ident(base[0]),ident(top_score)}
 family_scores={f:max(int(m.score) for m in base if family(v,m)==f) for f in counts}
 for m in base:
  if abs(int(m.score)-family_scores[family(v,m)])>=10:protected.add(ident(m))
 current=list(base);current_ids={ident(m) for m in current};current_counts=Counter(family(v,m) for m in current)
 replacements=[];equity_cache=dict(values)
 for index in range(len(current)-1,-1,-1):
  old=current[index];old_id=ident(old);old_family=family(v,old)
  if old_id in protected or current_counts[old_family]<2:continue
  replacement=None
  for alt in top32:
   aid=ident(alt);af=family(v,alt)
   if aid in current_ids or current_counts[af]:continue
   ae=equity_cache.get(aid)
   if ae is None:ae=equity(v.board,v.rack,alt,lexicon_name=v.lexicon.name);equity_cache[aid]=ae
   concession=values.get(old_id,equity(v.board,v.rack,old,lexicon_name=v.lexicon.name))-ae
   if concession<=2.0:
    replacement=(alt,concession);break
  if replacement is None:continue
  alt,concession=replacement;af=family(v,alt)
  current[index]=alt;current_ids.remove(old_id);current_ids.add(ident(alt));current_counts[old_family]-=1;current_counts[af]+=1
  replacements.append({'slot':index,'removed':move_key(old),'added':move_key(alt),'removed_family':list(old_family),'added_family':list(af),'static_equity_concession':float(concession)})
 return base,current,replacements
def eligible_root(seed,lex):
 game=Game.new(lex,seed=seed,endgame_mode='wespa_double')
 for ply in range(100):
  if game.over:return None
  view=game.public_view()
  if view.player==0 and 20<=view.bag_count<=45 and view.board.tile_count()>=10:
   base,diverse,reps=make_support(view)
   return {'seed':seed,'ply':ply,'view':view,'base':base,'diverse':diverse,'replacements':reps}
  move=native_best_play(game.board,game.racks[game.turn],lex).best;game.apply(move if move is not None else pass_move())
 return None
def search(view,support,arm,root_hash):
 if len(support)==0:raise RuntimeError('empty support')
 seed=int(hashlib.sha256(f'M1356:rng:{root_hash}:{arm}'.encode()).hexdigest()[:16],16)
 agent=SearchAgent(seed=seed,candidates=12,trials=8,rollout_depth=2,rollout_depth_ms_cap=1200.0,candidate_pool='equity4_score8',reply_eval='max_score',rollout_utility='legacy',exact_endgame=True,exact_endgame_tile_threshold=6,reject_score_sacrifice_override=True,total_decision_deadline_ms=2000.0,search_cooperative_movegen_deadline=True,search_decision_deadline_reserve_ms=20.0,decision_trace=True)
 agent.diagnostic_fixed_root_keys=[native_key(m) for m in support]
 cpu0=time.process_time();wall0=time.perf_counter();chosen=agent.choose(view);wall=(time.perf_counter()-wall0)*1000;cpu=(time.process_time()-cpu0)*1000
 if chosen is None or wall>2050:raise RuntimeError('fixed-root support invalid or decision exceeded 2050ms')
 s=agent.last_stats
 return {'action':move_key(chosen),'action_family':list(family(view,chosen)),'elapsed_ms':wall,'process_cpu_ms':cpu,'full':int(s.depth2_trials_full),'fallback':int(s.depth2_trials_fallback_depth1),'visits':[int(x) for x in s.depth2_candidate_visits],'candidate_ids':[str(x) for x in s.depth2_candidate_root_ids],'cap_hit':bool(s.depth2_cap_hit),'support_width':len(support),'replacement_families':[x['added_family'] for x in []]}
def serialize_view(v):return {'board':[[None if t is None else t.token() for t in row] for row in v.board.grid],'rack':sorted(t.token() for t in v.rack),'unseen':dict(v.unseen),'opponent_rack_size':int(v.opponent_rack_size),'bag_count':int(v.bag_count),'scores':[int(x) for x in v.scores],'player':int(v.player),'endgame_mode':v.endgame_mode,'consecutive_zeros':int(v.consecutive_zeros)}
def freeze():
 import scrabble_native
 mac=m_path=REPO/'.tools/macondo-v1.0.8/unpacked/macondo-zig.exe';model=REPO/'.tools/macondo-v1.0.8/unpacked/data/strategy/default/models/macondo-tf/1/model.onnx'
 paths=[Path(__file__).resolve(),PR,AMEND,ROOT/'scripts/m1328_disagreement_macondo_terminal_pilot.py',ROOT/'scrabble_engine/agents.py',ROOT/'scrabble_engine/evaluate.py',ROOT/'scrabble_engine/native_bridge.py',ROOT/'scrabble_native/src/search.rs',ROOT/'scrabble_native/src/lib.rs',default_lexicon_path(),configured_klv2_path(),Path(scrabble_native.__file__).resolve(),mac,model]
 return {'experiment':'M1356','stage':'FROZEN_BEFORE_SMOKE','git_head':subprocess.run(['git','rev-parse','HEAD'],cwd=REPO,check=True,capture_output=True,text=True).stdout.strip(),'python':sys.version,'platform':platform.platform(),'sha256':{str(p.relative_to(REPO)).replace('\\','/'):sha(p) for p in paths},'outputs_absent':True}
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--smoke',action='store_true');args=parser.parse_args()
 if not PR.is_file() or not AMEND.is_file():raise RuntimeError('M1356 preregistration/amendment missing')
 if not FREEZE.exists():
  if SMOKE.exists() or OUT.exists():raise RuntimeError('output exists before source freeze')
  FREEZE.write_text(json.dumps(freeze(),indent=2)+'\n',encoding='utf-8')
 lex=get_cached_lexicon(default_lexicon_path())
 if args.smoke:
  if SMOKE.exists():raise SystemExit('refusing smoke overwrite')
  root=None
  for seed in range(13560001,13560009):
   candidate=eligible_root(seed,lex)
   if candidate and candidate['replacements']:root=candidate;break
  if root is None:raise RuntimeError('no smoke activation root in frozen seed range')
  h=hashlib.sha256(f'M1356:smoke:{root["seed"]}:{root["ply"]}'.encode()).hexdigest()
  calls={arm:search(root['view'],pool,arm,h) for arm,pool in [('baseline',root['base']),('diverse',root['diverse'])]}
  if calls['baseline']['support_width']!=calls['diverse']['support_width'] or not root['replacements']:raise RuntimeError('support mechanism failed activation smoke')
  payload={'experiment':'M1356','stage':'SMOKE_PASS','seed':root['seed'],'ply':root['ply'],'root_hash':h,'width':len(root['base']),'replacements':root['replacements'],'calls':calls,'smoke_seeds_excluded_from_holdout':True,'outcomes_read':False}
  SMOKE.write_text(json.dumps(payload,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in payload.items() if k!='calls'},indent=2),flush=True);return
 if not SMOKE.exists() or json.loads(SMOKE.read_text(encoding='utf-8-sig')).get('stage')!='SMOKE_PASS':raise RuntimeError('M1356 smoke must pass first')
 if OUT.exists():raise SystemExit('refusing action-screen overwrite')
 roots=[];started=time.perf_counter()
 for seed in range(13560201,13560225):
  root=eligible_root(seed,lex)
  if root is not None:roots.append(root)
  if len(roots)==20:break
 if len(roots)!=20:raise RuntimeError(f'only {len(roots)}/20 holdout roots')
 rows=[]
 for root in roots:
  h=hashlib.sha256(f'M1356:{root["seed"]}:{root["ply"]}'.encode()).hexdigest()
  order=['baseline','diverse'] if int(h[:2],16)%2==0 else ['diverse','baseline'];calls={}
  for arm in order:calls[arm]=search(root['view'],root['base'] if arm=='baseline' else root['diverse'],arm,h)
  added={tuple(x['added_family']) for x in root['replacements']}
  calls['diverse']['replacement_families']=[list(x) for x in sorted(added)]
  changed=calls['baseline']['action']!=calls['diverse']['action']
  selected_added=tuple(calls['diverse']['action_family']) in added
  rows.append({'seed':root['seed'],'ply':root['ply'],'root_hash':h,'view':serialize_view(root['view']),'support_width':len(root['base']),'replacements':root['replacements'],'calls':calls,'changed':changed,'selected_added_family':bool(selected_added)})
 changed_n=sum(r['changed'] for r in rows);added_n=sum(r['changed'] and r['selected_added_family'] for r in rows)
 terminal_gate=changed_n>=4 and added_n>=3
 payload={'experiment':'M1356','stage':'ADVANCE_TO_TERMINAL' if terminal_gate else 'CLOSE_LOW_ACTION_ACTIVATION','source_freeze_sha256':sha(FREEZE),'smoke_sha256':sha(SMOKE),'prereg_sha256':sha(PR),'amendment_sha256':sha(AMEND),'action_changes':changed_n,'changed_actions_from_added_families':added_n,'roots':20,'terminal_gate':terminal_gate,'mean_full_calls':{a:sum(r['calls'][a]['full'] for r in rows)/20 for a in ('baseline','diverse')},'mean_elapsed_ms':{a:sum(r['calls'][a]['elapsed_ms'] for r in rows)/20 for a in ('baseline','diverse')},'elapsed_seconds':time.perf_counter()-started,'outcomes_read':False,'official_seeds_used':False,'roots_data':rows}
 OUT.write_text(json.dumps(payload,indent=2,allow_nan=False)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in payload.items() if k!='roots_data'},indent=2),flush=True)
if __name__=='__main__':main()
