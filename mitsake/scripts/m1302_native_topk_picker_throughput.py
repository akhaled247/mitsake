from __future__ import annotations
import concurrent.futures,hashlib,importlib,json,math,os,platform,random,statistics,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent;EXP=REPO/'ai-vault-scrabble'/'AI_Vault'/'experiments';sys.path.insert(0,str(ROOT))
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon,default_lexicon_path
from scrabble_engine.moves import generate_exchanges,pass_move,notation
from scrabble_engine.native_bridge import native_topk_static_equity,native_select_topk_static_equity
LEX=None

def init_worker(path):
 global LEX
 LEX=Lexicon(Path(path).read_text(encoding='utf-8').splitlines(),name='NWL23',path=path)
def cums(count,exponent):
 total=0.0;out=[]
 for i in range(count):total+=1.0/(i+1)**exponent;out.append(total)
 return out
def run_game(arg):
 seed,style,arm=arg;rng=random.Random(seed^0x4D31313835);game=Game.new(LEX,seed=seed);trace=[];pick_ns=0;plies=0
 while not game.over and plies<180:
  view=game.public_view();exchanges=generate_exchanges(view.rack,view.bag_count)
  started=time.perf_counter_ns()
  count=(2,4,8)[style]
  if arm=='reference':
   ranked=native_topk_static_equity(view.board,view.rack,LEX,k=8);pool=ranked[:min(count,len(ranked))]
   if pool:
    if style==0:move=pool[0][1]
    else:
     exponent=.65+.25*style;move=rng.choices([m for _,m in pool],weights=[1/(i+1)**exponent for i in range(len(pool))],k=1)[0]
   else:move=None
  else:
   exponent=0.0 if style==0 else .65+.25*style
   uniform=0.0 if style==0 else rng.random()
   move=native_select_topk_static_equity(view.board,view.rack,LEX,cumulative_weights=cums(count,exponent),uniform=uniform)
  pick_ns+=time.perf_counter_ns()-started
  if move is None:move=exchanges[rng.randrange(len(exchanges))] if exchanges else pass_move()
  n=notation(game.board,move);score=int(move.score) if move.kind=='play' else 0
  game.apply(move);trace.append((n,score));plies+=1
 if not game.over:raise RuntimeError(f'{arm} seed {seed} hit 180-ply cap')
 game.assert_tile_invariant()
 return {'seed':seed,'style':style,'arm':arm,'plies':plies,'scores':list(game.scores),'end_reason':game.end_reason,'trace':trace,'trace_sha256':hashlib.sha256(json.dumps(trace,separators=(',',':')).encode()).hexdigest(),'pick_wall_ns':pick_ns}
def run_batch(seeds,arm,round_id):
 lex=default_lexicon_path();jobs=[(s,(s-13000025)%3,arm) for s in seeds];t=time.perf_counter()
 with concurrent.futures.ProcessPoolExecutor(max_workers=4,initializer=init_worker,initargs=(str(lex),)) as pool:games=list(pool.map(run_game,jobs,chunksize=1))
 wall=time.perf_counter()-t
 return {'round':round_id,'arm':arm,'games':games,'wall_seconds':wall,'games_per_hour':len(games)*3600/wall,'selection_cpu_seconds':sum(g['pick_wall_ns'] for g in games)/1e9}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 out=EXP/'M1302_native_topk_picker_throughput.json'
 if out.exists():raise SystemExit('M1302 output collision')
 batches=[];matched=True;round_ratios=[]
 for i in range(4):
  seeds=list(range(13000025+24*i,13000049+24*i));order=('reference','candidate') if i%2==0 else ('candidate','reference');pair={}
  for arm in order:pair[arm]=run_batch(seeds,arm,i)
  a={g['seed']:g for g in pair['reference']['games']};b={g['seed']:g for g in pair['candidate']['games']}
  for seed in seeds:
   matched &= a[seed]['trace']==b[seed]['trace'] and a[seed]['scores']==b[seed]['scores'] and a[seed]['end_reason']==b[seed]['end_reason'] and a[seed]['plies']==b[seed]['plies']
  ratio=pair['reference']['wall_seconds']/pair['candidate']['wall_seconds'];round_ratios.append(ratio)
  batches.extend(pair[arm] for arm in ('reference','candidate'))
 geo=math.exp(statistics.fmean(math.log(x) for x in round_ratios));
 if not matched:raise RuntimeError('M1302 action/score/terminal parity failed')
 ext=importlib.import_module('scrabble_native.scrabble_native')
 compact=[{'round':b['round'],'arm':b['arm'],'games':len(b['games']),'wall_seconds':b['wall_seconds'],'games_per_hour':b['games_per_hour'],'selection_cpu_seconds':b['selection_cpu_seconds']} for b in batches]
 result={'experiment':'M1302','status':'COMPLETE','matched_games_per_arm':96,'workers':4,'per_round_candidate_speedup':round_ratios,'geometric_mean_throughput_speedup':geo,'candidate_improvement_fraction':geo-1,
  'all_game_traces_scores_terminal_reasons_identical':matched,'every_round_candidate_not_over_5pct_slower':all(x>=1/0.95 for x in round_ratios),
  'registered_keep_gate':matched and geo>=1.10 and all(x>=1/0.95 for x in round_ratios),
  'native_extension_sha256':sha(ext.__file__),'runner_sha256':sha(Path(__file__)),'lexicon_sha256':sha(default_lexicon_path()),'python':sys.version,'platform':platform.platform(),'cpu_count':os.cpu_count(),'batches':compact,
  'limitations':'local self-play throughput only; no strength inference'}
 with out.open('x',encoding='utf-8',newline='\n') as f:json.dump(result,f,indent=2);f.write('\n')
 print(json.dumps(result,indent=2),flush=True)
if __name__=='__main__':main()
