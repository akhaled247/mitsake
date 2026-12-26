"""M1355 outcome-blind census of retained-rack families in native E4+S8 support."""
from __future__ import annotations
import hashlib,json,platform,subprocess,sys,time
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent;EXP=REPO/'ai-vault-scrabble/AI_Vault/experiments'
PR=EXP/'M1355_leave_family_census_preregistration.md';AMEND=EXP/'M1355_protocol_amendment_01.md';FREEZE=EXP/'M1355_source_freeze_v02.json';OUT=EXP/'M1355_leave_family_census_v02.json'
sys.path.insert(0,str(ROOT))
from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.evaluate import equity,remaining_letters
from scrabble_engine.klv2_reader import configured_klv2_path
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scrabble_engine.moves import pass_move,tie_key
from scrabble_engine.native_bridge import native_best_play,native_rank_search_candidates

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def identity(m):return tuple(sorted((int(p.row),int(p.col),str(p.letter),bool(p.is_blank)) for p in m.placements))
def family(view,m):return tuple(sorted(remaining_letters(view.rack,m.placements)))
def main():
 for p in (FREEZE,OUT):
  if p.exists():raise SystemExit(f'refusing overwrite {p}')
 native=Path(__import__('scrabble_native').__file__).resolve()
 paths=[Path(__file__).resolve(),PR,AMEND,ROOT/'scrabble_engine/agents.py',ROOT/'scrabble_engine/evaluate.py',ROOT/'scrabble_engine/native_bridge.py',ROOT/'scrabble_native/src/search.rs',ROOT/'scrabble_native/src/lib.rs',default_lexicon_path(),configured_klv2_path(),native]
 if any(not p.is_file() for p in paths):raise RuntimeError('missing source or local asset')
 freeze={'experiment':'M1355','stage':'FROZEN_BEFORE_ROOT_COLLECTION','git_head':subprocess.run(['git','rev-parse','HEAD'],cwd=REPO,check=True,capture_output=True,text=True).stdout.strip(),'python':sys.version,'platform':platform.platform(),'sha256':{str(p.relative_to(REPO)).replace('\\','/'):sha(p) for p in paths},'root_seeds':[13550101,13550124],'outputs_absent':True}
 FREEZE.write_text(json.dumps(freeze,indent=2)+'\n',encoding='utf-8')
 lex=get_cached_lexicon(default_lexicon_path());rows=[];started=time.perf_counter()
 for seed in range(13550101,13550125):
  game=Game.new(lex,seed=seed,endgame_mode='wespa_double');view=None;ply_found=None
  for ply in range(100):
   if game.over:break
   v=game.public_view()
   if v.player==0 and 20<=v.bag_count<=45 and v.board.tile_count()>=10:view=v;ply_found=ply;break
   move=native_best_play(game.board,game.racks[game.turn],lex).best;game.apply(move if move is not None else pass_move())
  if view is None:continue
  support=native_rank_search_candidates(view,candidates=12,candidate_pool='equity4_score8')
  top32=native_rank_search_candidates(view,candidates=32,candidate_pool='equity')
  if not support:raise RuntimeError('empty native E4+S8 support')
  fam=[family(view,m) for m in support];counts=Counter(fam);support_ids={identity(m) for m in support};eq={identity(m):equity(view.board,view.rack,m,lexicon_name=lex.name) for m in support}
  best_score=max(support,key=lambda m:(int(m.score),tie_key(m)));best= support[0];protected={identity(best),identity(best_score)}
  omitted=[m for m in top32 if identity(m) not in support_ids]
  best_concession=None;eligible=[]
  for m in support:
   mid=identity(m)
   if mid in protected or counts[family(view,m)]<2:continue
   candidates=[]
   for alt in omitted:
    if family(view,alt) in counts:continue
    alt_eq=equity(view.board,view.rack,alt,lexicon_name=lex.name)
    concession=eq[mid]-alt_eq
    if concession<=2.0:candidates.append((alt_eq,concession,identity(alt)))
   if candidates:
    winner=candidates[0]
    eligible.append({'concession':winner[1]})
    best_concession=winner[1] if best_concession is None else min(best_concession,winner[1])
  rows.append({'seed':seed,'ply':ply_found,'cluster_hash':hashlib.sha256(f'M1355:{seed}:{ply_found}'.encode()).hexdigest(),'support_width':len(support),'distinct_families':len(counts),'duplicate_family_roots':len(support)-len(counts),'max_family_share':max(counts.values())/len(support),'families_with_multiplicity':sum(n>=2 for n in counts.values()),'admissible_replacement_roots':len(eligible),'best_static_equity_concession':best_concession})
 if len(rows)<20:status='INFEASIBLE_LT20_FRESH_ROOTS'
 else:
  rows=rows[:20]
  duplicate_roots=sum(r['duplicate_family_roots']>=2 for r in rows)
  admissible_roots=sum(r['admissible_replacement_roots']>0 for r in rows)
  status='ADVANCE_TO_SEPARATE_ACTION_SCREEN' if duplicate_roots>=10 and admissible_roots>=3 else 'CLOSE_NO_DIVERSITY_SIGNAL'
 payload={'experiment':'M1355','stage':status,'roots':rows,'n':len(rows),'roots_with_at_least_two_duplicate_family_slots':sum(r['duplicate_family_roots']>=2 for r in rows),'roots_with_admissible_replacement':sum(r['admissible_replacement_roots']>0 for r in rows),'advance_thresholds':{'duplicate_family_roots':10,'admissible_replacement_roots':3,'max_static_equity_concession':2.0,'omitted_rank_depth':32},'source_freeze_sha256':sha(FREEZE),'amendment_sha256':sha(AMEND),'runner_sha256':sha(Path(__file__)),'elapsed_seconds':time.perf_counter()-started,'outcomes_read':False,'official_seeds_used':False}
 OUT.write_text(json.dumps(payload,indent=2,allow_nan=False)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in payload.items() if k!='roots'},indent=2),flush=True)
if __name__=='__main__':main()

