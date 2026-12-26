"""M1377 fresh paired terminal test for uniform-union round checkpointing."""
from __future__ import annotations
import argparse, copy, hashlib, json, os, random, statistics, sys, time
from pathlib import Path
import numpy as np
os.environ['SCRABBLE_ENGINE']='rust'
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'mitsake'))
from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon, default_lexicon_path
from scrabble_engine.moves import generate_exchanges, pass_move
from scrabble_engine.native_bridge import native_topk_static_equity

OUT=ROOT/'ai-vault-scrabble'/'AI_Vault'/'experiments'
SEED_START=137710000
GAMES=96
CAP_MS=1200.0
CANDIDATES=12
TRIALS=8
RNG_XOR=0x4D31313231
CONT_XOR=0x4D31333737

def key(move): return hashlib.sha256(repr(move.placement_key()).encode()).hexdigest()[:16]

def baseline_pick(ranked,style,rng):
    pool=[move for _,move in ranked[:min((2,4,8)[style],len(ranked))]]
    if len(pool)==1: return pool[0]
    weights=[1.0/(i+1)**(0.65+0.25*style) for i in range(len(pool))]
    return rng.choices(pool,weights=weights,k=1)[0]

def static_move(game,lex,style,rng):
    view=game.public_view()
    ranked=native_topk_static_equity(view.board,view.rack,lex,k=8)
    if ranked: return baseline_pick(ranked,style,rng)
    exchanges=generate_exchanges(view.rack,view.bag_count)
    return exchanges[rng.randrange(len(exchanges))] if exchanges else pass_move()

def root_state(seed,lex,style):
    game=Game.new(lex,seed=seed)
    rng=random.Random(seed^RNG_XOR)
    for _ in range(12): game.apply(static_move(game,lex,style,rng))
    return game

def choose_root(game,seed,pool):
    agent=SearchAgent(seed=seed^RNG_XOR,candidates=CANDIDATES,trials=TRIALS,
      rollout_depth=2,exact_endgame=False,reply_eval='max_score',candidate_pool=pool,
      rollout_depth_ms_cap=CAP_MS,decision_trace=True)
    started=time.perf_counter()
    move=agent.choose(game.public_view())
    wall=(time.perf_counter()-started)*1000.0
    s=agent.last_stats
    return move,{'decision_ms':wall,'full':s.depth2_trials_full,
      'fallback':s.depth2_trials_fallback_depth1,'cap_hit':s.depth2_cap_hit,
      'visits':s.depth2_candidate_visits,'mean_values':s.depth2_candidate_mean_values}

def terminal(game,seed,style,lex):
    rng=random.Random(seed^CONT_XOR)
    ply=12
    while not game.over and ply<180:
        game.apply(static_move(game,lex,style,rng)); ply+=1
    if not game.over: raise RuntimeError('continuation exceeded 180 plies')
    return [int(x) for x in game.scores]

def mp(diff): return 1.0 if diff>0 else (0.5 if diff==0 else 0.0)

def bootstrap_ci(values,seed):
    if not values: return None
    rng=np.random.default_rng(seed); samples=np.empty(20000,dtype=np.float64)
    for i in range(len(samples)):
        samples[i]=np.mean(rng.choice(values,size=len(values),replace=True))
    return np.percentile(samples,[2.5,97.5]).tolist()

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--seed-start',type=int,default=SEED_START)
    parser.add_argument('--games',type=int,default=GAMES); parser.add_argument('--output',type=Path,default=OUT/'M1377_results.json')
    args=parser.parse_args(); progress=OUT/f'M1377_progress_{args.seed_start}.jsonl'
    if args.output.exists() or progress.exists(): raise FileExistsError('M1377 result/progress exists')
    path=default_lexicon_path(); lex=Lexicon(path.read_text(encoding='utf-8').splitlines(),name='NWL23',path=path)
    mpd=[]; spread=[]; root_ms=[]; rows=[]
    with progress.open('x',encoding='utf-8',newline='\n') as log:
      for i in range(args.games):
        seed=args.seed_start+i; style=i%3; row={'seed':seed,'style':style,'error':None}
        try:
          prefix_started=time.perf_counter()
          game=root_state(seed,lex,style)
          prefix_ms=(time.perf_counter()-prefix_started)*1000.0
          order=('equity_score_union','equity_score_union_checkpoint') if i%2==0 else ('equity_score_union_checkpoint','equity_score_union')
          arm={}
          for pool in order:
            arm[pool]=choose_root(game,seed,pool)
          control,cs=arm['equity_score_union']; candidate,ts=arm['equity_score_union_checkpoint']
          root_ms.extend([cs['decision_ms'],ts['decision_ms']])
          action_diff=key(control)!=key(candidate)
          scores=[]
          # Choices are now locked. Each branch starts from the same exact simulator state.
          for idx,move in enumerate((control,candidate)):
            branch_started=time.perf_counter()
            branch=copy.deepcopy(game,{id(game.lexicon):game.lexicon})
            branch.apply(move)
            scores.append(terminal(branch,seed,style,lex))
            terminal_ms=(time.perf_counter()-branch_started)*1000.0
            decision_ms=cs['decision_ms'] if idx==0 else ts['decision_ms']
            if idx==0: control_game_ms=prefix_ms+decision_ms+terminal_ms
            else: checkpoint_game_ms=prefix_ms+decision_ms+terminal_ms
          if action_diff:
            actor=game.turn
            dc=scores[0][actor]-scores[0][1-actor]
            dt=scores[1][actor]-scores[1][1-actor]
            mpc,mpt=mp(dc),mp(dt)
            paired_mp=mpt-mpc; paired_spread=dt-dc
            mp_pair=[mpc,mpt]; spread_pair=[dc,dt]
          else:
            paired_mp=0.0; paired_spread=0.0
            mp_pair=None; spread_pair=None
          mpd.append(paired_mp); spread.append(paired_spread)
          row.update({'action_changed':action_diff,'control_action':key(control),'checkpoint_action':key(candidate),
            'control_root':cs,'checkpoint_root':ts,'terminal_mp_actor':mp_pair,
            'terminal_spread_actor':spread_pair,'paired_mp_delta':paired_mp,
            'paired_spread_delta':paired_spread,
            'game_total_ms_control':control_game_ms,'game_total_ms_checkpoint':checkpoint_game_ms})
        except Exception as exc:
          row['error']=f'{type(exc).__name__}: {exc}'
        rows.append(row); log.write(json.dumps(row,allow_nan=False)+'\n'); log.flush()
    complete=[r for r in rows if r.get('error') is None]
    changed=sum(r['action_changed'] for r in complete)
    result={'experiment':'M1377','stage':'paired_terminal_complete' if len(complete)==args.games else 'paired_terminal_incomplete',
      'seed_start':args.seed_start,'games_requested':args.games,'games_complete':len(complete),'changed_actions':changed,
      'mean_paired_match_point_delta':float(np.mean(mpd)) if mpd else None,
      'paired_match_point_delta_ci95':bootstrap_ci(mpd,137730001),
      'mean_paired_spread_delta':float(np.mean(spread)) if spread else None,
      'paired_spread_delta_ci95':bootstrap_ci(spread,137730001),
      'bootstrap_seed':137730001,'bootstrap_replicates':20000,
      'root_decision_latency_ms':{'p50':float(np.percentile(root_ms,50)) if root_ms else None,
        'p95':float(np.percentile(root_ms,95)) if root_ms else None,'max':max(root_ms) if root_ms else None},
      'game_total_thinking_time_ms':{'control_mean':float(np.mean([r['game_total_ms_control'] for r in complete])) if complete else None,
        'checkpoint_mean':float(np.mean([r['game_total_ms_checkpoint'] for r in complete])) if complete else None,
        'control_p95':float(np.percentile([r['game_total_ms_control'] for r in complete],95)) if complete else None,
        'checkpoint_p95':float(np.percentile([r['game_total_ms_checkpoint'] for r in complete],95)) if complete else None},
      'advance_to_external_test':bool(len(complete)==args.games and changed>=8 and root_ms and np.percentile(root_ms,95)<=2000 and max(root_ms)<=2050 and np.mean(mpd)>=0.05 and bootstrap_ci(mpd,137730001)[0]>0),
      'roots':rows}
    args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='roots'},indent=2,allow_nan=False))
if __name__=='__main__': main()
