"""Outcome-blind M1376 fixed-cap root checkpoint activation screen."""
from __future__ import annotations
import argparse, hashlib, json, os, random, statistics, sys, time
from pathlib import Path
os.environ["SCRABBLE_ENGINE"] = "rust"
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'mitsake'))
from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon, default_lexicon_path
from scrabble_engine.moves import generate_exchanges, pass_move
from scrabble_engine.native_bridge import native_topk_static_equity

OUT=ROOT/'ai-vault-scrabble'/'AI_Vault'/'experiments'
SEED_START=137610000
GAMES=16
CAP_MS=1200.0
CANDIDATES=12
TRIALS=8

def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()[:16]

def public_root(seed, lex):
    game=Game.new(lex,seed=seed)
    rng=random.Random(seed ^ 0x4D31333736)
    for _ in range(12):
        view=game.public_view()
        ranked=native_topk_static_equity(view.board,view.rack,lex,k=8)
        if ranked:
            move=ranked[0][1]
        else:
            exchanges=generate_exchanges(view.rack,view.bag_count)
            move=exchanges[rng.randrange(len(exchanges))] if exchanges else pass_move()
        game.apply(move)
    return game.public_view()

def arm(view, seed, pool):
    a=SearchAgent(seed=seed ^ 0xC0FFEE,candidates=CANDIDATES,trials=TRIALS,
      rollout_depth=2,exact_endgame=False,reply_eval='max_score',candidate_pool=pool,
      rollout_depth_ms_cap=CAP_MS,decision_trace=True)
    started=time.perf_counter()
    move=a.choose(view)
    elapsed=(time.perf_counter()-started)*1000.0
    st=a.last_stats
    n=max(1,len(st.depth2_candidate_root_ids) or len(st.depth2_candidate_visits))
    complete=st.depth2_trials_full//n
    visits=st.depth2_candidate_visits
    return {'action':digest(repr(move.placement_key())), 'ms':elapsed,
      'full':st.depth2_trials_full,'fallback':st.depth2_trials_fallback_depth1,
      'cap_hit':st.depth2_cap_hit,'visits':visits,'complete_rounds':complete,
      'partial_work':(st.depth2_trials_full+st.depth2_trials_fallback_depth1)>complete*n,
      'candidate_means':st.depth2_candidate_mean_values}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--seed-start',type=int,default=SEED_START)
    parser.add_argument('--games',type=int,default=GAMES)
    parser.add_argument('--output',type=Path,default=OUT/'M1376_pilot.json')
    args=parser.parse_args()
    output=args.output
    if output.exists(): raise FileExistsError(output)
    p=default_lexicon_path(); lex=Lexicon(p.read_text(encoding='utf-8').splitlines(),name='NWL23',path=p)
    rows=[]
    for i in range(args.games):
        seed=args.seed_start+i
        view=public_root(seed,lex)
        for base in ('equity_score_union','equity_score_union_capfill'):
            control=arm(view,seed,base)
            candidate=arm(view,seed,base+'_checkpoint')
            rows.append({'seed':seed,'family':base,'control':control,'checkpoint':candidate,
              'changed':control['action']!=candidate['action'],
              'activated':candidate['complete_rounds']>=1 and candidate['partial_work']})
    summary={}
    for family in ('equity_score_union','equity_score_union_capfill'):
        part=[r for r in rows if r['family']==family]
        active=[r for r in part if r['activated']]
        summary[family]={'roots':len(part),'activated':len(active),
          'changed_activated':sum(r['changed'] for r in active),
          'control_p95_ms':(statistics.quantiles([r['control']['ms'] for r in part],n=20)[18]
                            if len(part)>1 else part[0]['control']['ms']),
          'checkpoint_p95_ms':(statistics.quantiles([r['checkpoint']['ms'] for r in part],n=20)[18]
                               if len(part)>1 else part[0]['checkpoint']['ms']),
          'control_mean_full':statistics.mean(r['control']['full'] for r in part),
          'checkpoint_mean_full':statistics.mean(r['checkpoint']['full'] for r in part)}
    result={'experiment':'M1376','stage':'outcome_blind_complete','seed_start':args.seed_start,
      'games':args.games,'cap_ms':CAP_MS,'candidates':CANDIDATES,'trials':TRIALS,
      'activation':summary,'roots':rows,'terminal_outcomes_opened':False}
    output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='roots'},indent=2))
if __name__=='__main__': main()
