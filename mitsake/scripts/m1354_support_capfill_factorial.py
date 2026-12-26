"""M1354 outcome-blind 2x2 support/allocator action screen."""
from __future__ import annotations
import hashlib,json,random,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; REPO=ROOT.parent; EXP=REPO/'ai-vault-scrabble/AI_Vault/experiments'
OUT=EXP/'M1354_support_capfill_factorial.json'; PR=EXP/'M1354_support_capfill_factorial_preregistration.md'
sys.path.insert(0,str(ROOT))
from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scrabble_engine.moves import notation,pass_move
from scrabble_engine.native_bridge import native_best_play
ARMS={'union_uniform':'equity_score_union','union_capfill':'equity_score_union_capfill','score8_uniform':'equity4_score8','score8_capfill':'equity4_score8_capfill'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def key(m):return [[int(p.row),int(p.col),str(p.letter),bool(p.is_blank)] for p in m.placements]
def main():
 if OUT.exists():raise SystemExit(f'refusing overwrite {OUT}')
 lex=get_cached_lexicon(default_lexicon_path()); roots=[]; started=time.perf_counter()
 for seed in range(13540101,13540117):
  g=Game.new(lex,seed=seed,endgame_mode='wespa_double')
  for ply in range(100):
   if g.over:break
   v=g.public_view()
   if v.player==0 and 20<=v.bag_count<=45 and v.board.tile_count()>=10:
    roots.append({'seed':seed,'ply':ply,'view':v});break
   m=native_best_play(g.board,g.racks[g.turn],lex).best
   g.apply(m if m is not None else pass_move())
 if len(roots)!=16:raise RuntimeError(f'only {len(roots)}/16 fresh roots eligible')
 rows=[]
 for r in roots:
  rv=r['view']; raw={'board':[[None if t is None else t.token() for t in row] for row in rv.board.grid],'rack':sorted(t.token() for t in rv.rack),'unseen':dict(rv.unseen),'opponent_rack_size':rv.opponent_rack_size,'bag_count':rv.bag_count,'scores':list(rv.scores),'player':rv.player,'endgame_mode':rv.endgame_mode,'consecutive_zeros':rv.consecutive_zeros}
  digest=hashlib.sha256(f'M1354:{r["seed"]}:{r["ply"]}'.encode()).hexdigest(); seed=int(digest[:16],16)
  order=list(ARMS); random.Random(int(digest[16:32],16)).shuffle(order); calls={}
  for arm in order:
   a=SearchAgent(seed=seed,candidates=12,trials=8,rollout_depth=2,rollout_depth_ms_cap=1200.0,candidate_pool=ARMS[arm],reply_eval='max_score',rollout_utility='legacy',exact_endgame=True,exact_endgame_tile_threshold=6,reject_score_sacrifice_override=True,total_decision_deadline_ms=2000.0,search_cooperative_movegen_deadline=True,search_decision_deadline_reserve_ms=20.0,decision_trace=True)
   t=time.perf_counter();move=a.choose(rv);elapsed=(time.perf_counter()-t)*1000
   if move is None or elapsed>2050:raise RuntimeError('no legal result or total decision cap exceeded')
   s=a.last_stats;calls[arm]={'action':key(move),'notation':notation(rv.board,move),'elapsed_ms':elapsed,'full':int(s.depth2_trials_full),'fallback':int(s.depth2_trials_fallback_depth1),'visits':[int(x) for x in s.depth2_candidate_visits],'candidate_ids':[str(x) for x in s.depth2_candidate_root_ids],'cap_hit':bool(s.depth2_cap_hit)}
  rows.append({'seed':r['seed'],'ply':r['ply'],'cluster_hash':digest,'public_view':raw,'calls':calls})
 contrasts={'allocator_union':('union_uniform','union_capfill'),'allocator_score8':('score8_uniform','score8_capfill'),'support_uniform':('union_uniform','score8_uniform'),'support_capfill':('union_capfill','score8_capfill'),'full_package':('union_uniform','score8_capfill')}
 summary={}
 for name,(left,right) in contrasts.items():summary[name]={'left':left,'right':right,'changed':sum(x['calls'][left]['action']!=x['calls'][right]['action'] for x in rows),'n':len(rows)}
 payload={'experiment':'M1354','stage':'OUTCOME_BLIND_FACTORIAL_SCREEN_COMPLETE','prereg_sha256':sha(PR),'runner_sha256':sha(Path(__file__)),'arms':ARMS,'roots':rows,'contrasts':summary,'elapsed_seconds':time.perf_counter()-started,'outcome_fields_read':False,'official_seeds_used':False}
 OUT.write_text(json.dumps(payload,indent=2,allow_nan=False)+'\n',encoding='utf-8');print(json.dumps({'contrasts':summary,'mean_full_calls':{a:sum(r['calls'][a]['full'] for r in rows)/16 for a in ARMS},'mean_elapsed_ms':{a:round(sum(r['calls'][a]['elapsed_ms'] for r in rows)/16,1) for a in ARMS}},indent=2),flush=True)
if __name__=='__main__':main()
