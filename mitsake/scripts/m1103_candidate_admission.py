from __future__ import annotations
import hashlib,json,random,statistics,sys,time
from pathlib import Path
import scrabble_native
ROOT=Path(__file__).resolve().parents[1]; REPO=ROOT.parent; EXP=REPO/'ai-vault-scrabble'/'AI_Vault'/'experiments'; SAMPLE=EXP/'M1103_frozen_early_views.json'; OUTPUT=EXP/'M1103_candidate_admission_results.json'; PROGRESS=EXP/'M1103_candidate_admission_progress.jsonl'
sys.path.insert(0,str(ROOT))
from scrabble_engine.agents import _rank_search_candidates
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scrabble_engine.moves import generate_plays,notation
from scrabble_engine.native_bridge import _ensure_trie,_rack_counts,pack_board_cells
from scrabble_engine.search_sampling import sample_opponent_rack
from scrabble_engine.tiles import LETTERS
from m1095_m1094_loss_reference import as_public_view,move_key,points
import numpy as np
DISCOVERY=32; HOLDOUT=64; ROOTS=6; SEED=1103000
def ci(values):return [float(x) for x in np.quantile(np.asarray(values,dtype=float),[.025,.975])]
def main():
 if OUTPUT.exists() or PROGRESS.exists():raise SystemExit('refusing overwrite')
 frozen=json.loads(SAMPLE.read_text(encoding='utf-8')); lex=get_cached_lexicon(default_lexicon_path()); results=[]
 with PROGRESS.open('x',encoding='utf-8') as pf:
  for pi,row in enumerate(frozen['selected']):
   view=as_public_view(row['view'],lex); legal=generate_plays(view.board,view.rack,view.lexicon)
   equity_rank=_rank_search_candidates(legal,view,candidates=len(legal),candidate_pool='equity')
   score_rank=sorted(legal,key=lambda m:(m.score,m.placement_key()),reverse=True)
   base=equity_rank[:ROOTS]; diverse=list(equity_rank[:3]); seen={move_key(m) for m in diverse}
   for m in score_rank+equity_rank:
    if move_key(m) not in seen:diverse.append(m);seen.add(move_key(m))
    if len(diverse)==ROOTS:break
   if len(base)!=ROOTS or len(diverse)!=ROOTS:raise RuntimeError('insufficient root set')
   legal_rank=[]; score_pos={move_key(m):i+1 for i,m in enumerate(score_rank)}; basekeys={move_key(m) for m in base}; divkeys={move_key(m) for m in diverse}
   for er,m in enumerate(equity_rank,1):legal_rank.append({'notation':notation(view.board,m),'score':m.score,'equity_rank':er,'score_rank':score_pos[move_key(m)],'base_equity6':move_key(m) in basekeys,'diversified6':move_key(m) in divkeys})
   rng=random.Random(SEED+pi); worlds=[{'rack':sample_opponent_rack(view.unseen,view.opponent_rack_size,rng),'eval_seed':SEED+pi*10000+500000+wi} for wi in range(DISCOVERY+HOLDOUT)]
   roots=[[(p.row,p.col,LETTERS.index(p.letter),bool(p.is_blank)) for p in m.placements] for m in base+diverse]
   _ensure_trie(view.lexicon); unseen=sorted((str(t),int(n)) for t,n in view.unseen.items() if n); start=time.perf_counter()
   matrix=scrabble_native.diagnostic_legacy_depth2_trial_values(pack_board_cells(view.board),_rack_counts(view.rack),unseen,[[t.token() for t in w['rack']] for w in worlds],roots,[random.Random(w['eval_seed']).getstate() for w in worlds],True); elapsed=(time.perf_counter()-start)*1000
   lead=float(view.scores[0]-view.scores[1]); margins=[[lead+float(v) for v in arr] for arr in matrix];split=DISCOVERY;sel=[]
   for offset in (0,ROOTS):
    ids=range(offset,offset+ROOTS); chosen=max(ids,key=lambda i:(statistics.fmean(margins[i][:split]),statistics.fmean([points(x) for x in margins[i][:split]]),-i));sel.append(chosen)
   a,b=sel; da=[points(margins[b][j])-points(margins[a][j]) for j in range(split,split+HOLDOUT)]; ds=[margins[b][j]-margins[a][j] for j in range(split,split+HOLDOUT)]
   rec={'source':row['source'],'result':row['result'],'seed':row['seed'],'game_index':row['game_index'],'spread':row['spread'],'public_lead':row['lead'],'bag_count':row['bag_count'],'own_index':row['own_index'],'legal_count':len(legal),'base_roots':[notation(view.board,m) for m in base],'diversified_roots':[notation(view.board,m) for m in diverse],'equity6_choice':notation(view.board,(base+diverse)[a]),'diversified6_choice':notation(view.board,(base+diverse)[b]),'heldout_wdl_point_delta_div_vs_eq':statistics.fmean(da),'heldout_wdl_point_delta_ci95':ci(da),'heldout_spread_delta_div_vs_eq':statistics.fmean(ds),'heldout_spread_delta_ci95':ci(ds),'matrix_wall_ms':elapsed,'same_work':True,'full_legal_ranking':legal_rank,'per_root_heldout':[]}
   for i,m in enumerate(base+diverse):rec['per_root_heldout'].append({'portfolio':'equity6' if i<ROOTS else 'diversified6','notation':notation(view.board,m),'mean_spread':statistics.fmean(margins[i][split:]),'wdl_points':statistics.fmean([points(x) for x in margins[i][split:]])})
   results.append(rec);pf.write(json.dumps(rec,separators=(',',':'))+'\n');pf.flush();print(json.dumps({'position':pi+1,'of':len(frozen['selected']),'source':row['source'],'seed':row['seed'],'wall_ms':round(elapsed,1),'delta':round(rec['heldout_wdl_point_delta_div_vs_eq'],4)}),flush=True)
 out={'experiment':'M1103','status':'COMPLETE_MATCHED_WORLD_FIXED_ROOT_WORK_DIAGNOSTIC','sample_sha256':hashlib.sha256(SAMPLE.read_bytes()).hexdigest(),'worlds_per_root':DISCOVERY+HOLDOUT,'discovery_worlds':DISCOVERY,'heldout_worlds':HOLDOUT,'roots_per_portfolio':ROOTS,'work_per_portfolio_per_position':ROOTS*(DISCOVERY+HOLDOUT),'positions':results,'interpretation_limit':'Paired two-ply depth-2 hidden-rack diagnostic on archived early-game public views. Candidate selection used discovery worlds; heldout worlds are separate and shared across portfolios. Not full-game W/D or strength evidence.'}
 OUTPUT.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print('DONE',OUTPUT)
if __name__=='__main__':main()
