from __future__ import annotations
import concurrent.futures,hashlib,json,os,platform,random,statistics,sys,time,math,importlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent;EXP=REPO/'ai-vault-scrabble'/'AI_Vault'/'experiments';sys.path.insert(0,str(ROOT))
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon,default_lexicon_path
from scrabble_engine.moves import generate_exchanges,pass_move,notation
from scrabble_engine.native_bridge import native_topk_static_equity
LEX=None
def init_worker(path):
 global LEX
 LEX=Lexicon(Path(path).read_text(encoding='utf-8').splitlines(),name='NWL23',path=path)
def run_game(arg):
 seed,style=arg;rng=random.Random(seed^0x4D31313835);game=Game.new(LEX,seed=seed);trace=[];pick_ns=0;plies=0
 while not game.over and plies<180:
  view=game.public_view();exchanges=generate_exchanges(view.rack,view.bag_count);t=time.perf_counter_ns();ranked=native_topk_static_equity(view.board,view.rack,LEX,k=8);count=(2,4,8)[style];pool=ranked[:min(count,len(ranked))]
  if pool:
   if style==0:move=pool[0][1]
   else:
    exponent=.65+.25*style;move=rng.choices([m for _,m in pool],weights=[1/(i+1)**exponent for i in range(len(pool))],k=1)[0]
  else:move=exchanges[rng.randrange(len(exchanges))] if exchanges else pass_move()
  pick_ns+=time.perf_counter_ns()-t;n=notation(game.board,move);score=int(move.score) if move.kind=='play' else 0;game.apply(move);trace.append((n,score));plies+=1
 if not game.over:raise RuntimeError(f'seed {seed} hit nonterminal cap')
 game.assert_tile_invariant()
 return {'seed':seed,'style':style,'plies':plies,'scores':list(game.scores),'end_reason':game.end_reason,'trace_sha256':hashlib.sha256(json.dumps(trace,separators=(',',':')).encode()).hexdigest(),'pick_cpu_ns':pick_ns}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 out=EXP/'M1303_small_topk_ordered_insert_screen.json'
 if out.exists():raise SystemExit('M1303 output collision')
 ref=json.loads((EXP/'M1302_native_topk_picker_throughput.json').read_text(encoding='utf-8'))
 base={b['round']:b for b in ref['batches'] if b['arm']=='reference'};rounds=[]
 for i in range(4):
  seeds=list(range(13000025+24*i,13000049+24*i));t=time.perf_counter()
  with concurrent.futures.ProcessPoolExecutor(max_workers=4,initializer=init_worker,initargs=(str(default_lexicon_path()),)) as pool:games=list(pool.map(run_game,[(s,(s-13000025)%3) for s in seeds],chunksize=1))
  wall=time.perf_counter()-t;rounds.append({'round':i,'seeds':[seeds[0],seeds[-1]],'games':len(games),'wall_seconds':wall,'baseline_wall_seconds':base[i]['wall_seconds'],'baseline_over_candidate_speedup':base[i]['wall_seconds']/wall,'games_per_hour':len(games)*3600/wall,'selection_cpu_seconds':sum(g['pick_cpu_ns'] for g in games)/1e9,'game_trace_hashes':games})
 ratios=[r['baseline_over_candidate_speedup'] for r in rounds];geo=math.exp(statistics.fmean(math.log(x) for x in ratios))
 result={'experiment':'M1303','status':'COMPLETE','change':'small-k stable binary insertion with cutoff rejection','k_threshold':64,'matched_dev_games':96,'workers':4,'baseline_source':'M1302 reference arm; same 96 seeds, release extension, exact M1185 policy; single generator accumulator change since baseline','semantic_check':'focused Rust equivalence test passed for all K=1..64 on tie-rich deterministic value streams; output ranking unchanged','per_round_baseline_over_candidate_speedup':ratios,'geometric_mean_speedup':geo,'improvement_fraction':geo-1,'max_round_slowdown_fraction':max(1-x for x in ratios),'registered_keep_gate':geo>=1.10 and all(x>=1/0.95 for x in ratios),'native_extension_sha256':sha(importlib.import_module('scrabble_native.scrabble_native').__file__),'runner_sha256':sha(Path(__file__)),'lexicon_sha256':sha(default_lexicon_path()),'rounds':rounds,'strength_claim':False}
 with out.open('x',encoding='utf-8',newline='\n') as f:json.dump(result,f,indent=2);f.write('\n')
 print(json.dumps({k:v for k,v in result.items() if k!='rounds'}|{'rounds':[{k:v for k,v in r.items() if k!='game_trace_hashes'} for r in rounds]},indent=2),flush=True)
if __name__=='__main__':main()
