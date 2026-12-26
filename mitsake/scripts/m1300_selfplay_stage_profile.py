from __future__ import annotations
import concurrent.futures,hashlib,json,os,platform,random,statistics,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; REPO=ROOT.parent; EXP=REPO/'ai-vault-scrabble'/'AI_Vault'/'experiments'
sys.path.insert(0,str(ROOT))
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon,default_lexicon_path
from scrabble_engine.moves import generate_exchanges,pass_move
from scrabble_engine.native_bridge import native_topk_static_equity
LEX=None

def init_worker(path):
 global LEX
 LEX=Lexicon(Path(path).read_text(encoding='utf-8').splitlines(),name='NWL23',path=path)

def run_game(arg):
 seed,style=arg; rng=random.Random(seed^0x4D31313835); stages={k:0 for k in ('game_init','public_view','native_topk_boundary','policy_selection','python_transition','row_build')};rows=[]; ply=0
 t=time.perf_counter_ns(); game=Game.new(LEX,seed=seed); stages['game_init']+=time.perf_counter_ns()-t
 while not game.over and ply<180:
  t=time.perf_counter_ns(); view=game.public_view(); stages['public_view']+=time.perf_counter_ns()-t
  t=time.perf_counter_ns(); ranked=native_topk_static_equity(view.board,view.rack,LEX,k=8); stages['native_topk_boundary']+=time.perf_counter_ns()-t
  t=time.perf_counter_ns(); exchanges=generate_exchanges(view.rack,view.bag_count)
  if ranked:
   count=(2,4,8)[style];pool=ranked[:min(count,len(ranked))]
   if style==0: move=pool[0][1]
   else:
    exponent=.65+.25*style;move=rng.choices([m for _,m in pool],weights=[1/(i+1)**exponent for i in range(len(pool))],k=1)[0]
  elif exchanges: move=exchanges[rng.randrange(len(exchanges))]
  else: move=pass_move()
  stages['policy_selection']+=time.perf_counter_ns()-t
  actor=view.player;t=time.perf_counter_ns();game.apply(move);stages['python_transition']+=time.perf_counter_ns()-t
  t=time.perf_counter_ns();
  if not game.over:
   rows.append({'game_seed':seed,'ply':ply,'actor':actor,'kind':move.kind,'score':int(getattr(move,'score',0)),
                'bag':len(game.bag),'scores':list(game.scores),'board':''.join('.' if c is None else c.token() for r in game.board.grid for c in r)})
  stages['row_build']+=time.perf_counter_ns()-t;ply+=1
 if not game.over: raise RuntimeError(f'{seed}: nonterminal at ply cap')
 game.assert_tile_invariant()
 return {'seed':seed,'style':style,'plies':ply,'terminal':game.end_reason,'stages_ns':stages,'rows':rows}

def main():
 out=EXP/'M1300_selfplay_stage_profile.json'
 if out.exists(): raise SystemExit('M1300 output collision')
 lexpath=default_lexicon_path(); seeds=list(range(13000001,13000025));jobs=[(s,i%3) for i,s in enumerate(seeds)]
 wall0=time.perf_counter();pool0=time.perf_counter()
 with concurrent.futures.ProcessPoolExecutor(max_workers=4,initializer=init_worker,initargs=(str(lexpath),)) as pool:
  startup=time.perf_counter()-pool0; results=list(pool.map(run_game,jobs,chunksize=1))
 compute_wall=time.perf_counter()-wall0
 write0=time.perf_counter_ns(); payload={'experiment':'M1300','kind':'exploratory_stage_profile','seeds':seeds,'games':len(results),'workers':4,
  'wall_seconds_including_pool_startup':compute_wall,'pool_ready_seconds':startup,'games_per_hour':len(results)*3600/compute_wall,
  'positions':sum(x['plies'] for x in results),'stage_wall_seconds':{k:sum(x['stages_ns'][k] for x in results)/1e9 for k in results[0]['stages_ns']},
  'per_game_stage_median_ms':{k:statistics.median(x['stages_ns'][k] for x in results)/1e6 for k in results[0]['stages_ns']},
  'per_game_stage_p95_ms':{k:sorted(x['stages_ns'][k]/1e6 for x in results)[int(.95*(len(results)-1))] for k in results[0]['stages_ns']},
  'per_game_wall_median_ms':statistics.median(x['stages_ns'] and sum(x['stages_ns'].values())/1e6 for x in results),
  'stage_shares_of_instrumented_worker_cpu':{k:sum(x['stages_ns'][k] for x in results)/sum(sum(x['stages_ns'].values()) for x in results) for k in results[0]['stages_ns']},
  'native_topk_includes_python_rust_boundary':True,'total_rows':sum(len(x['rows']) for x in results),
  'lexicon_sha256':hashlib.sha256(lexpath.read_bytes()).hexdigest(),'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
  'native_binary_sha256':hashlib.sha256(Path(__import__('scrabble_native').__file__).read_bytes()).hexdigest(),
  'python':sys.version,'platform':platform.platform(),'cpu_count':os.cpu_count(),'game_summaries':[{k:v for k,v in x.items() if k!='rows'} for x in results]}
 with out.open('x',encoding='utf-8',newline='\n') as f:json.dump(payload,f,indent=2);f.write('\n')
 payload['artifact_write_seconds']=(time.perf_counter_ns()-write0)/1e9
 print(json.dumps({k:v for k,v in payload.items() if k!='game_summaries'},indent=2),flush=True)
if __name__=='__main__':main()
