import argparse, json, random, statistics, sys, time
from pathlib import Path
import numpy as np, torch
TEMP=Path(r"C:\Users\abdul\AppData\Local\Temp\opencode")
sys.path.insert(0,str(Path(__file__).resolve().parent))
import premove_leaf_action_probe as P
from scrabble_engine.agents import _rank_search_candidates
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import generate_plays

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--roots',type=int,default=128); ap.add_argument('--worlds',type=int,default=16); ap.add_argument('--proxy-worlds',type=int,default=8)
    ap.add_argument('--seed-start',type=int,default=917800000); ap.add_argument('--world-base',type=int,default=917850000); ap.add_argument('--proxy-base',type=int,default=917900000); ap.add_argument('--agent-seed-base',type=int,default=917950000)
    ap.add_argument('--min-bag',type=int,default=1); ap.add_argument('--max-bag',type=int,default=6)
    ap.add_argument('--out',type=Path,default=TEMP/'premove_afterstate_probe.json')
    args=ap.parse_args()
    lex=Lexicon(P.default_lexicon_path().read_text(encoding='utf-8').splitlines(), name='NWL23', path=P.default_lexicon_path())
    P.m1381.LEXICON=lex; P.m1381.terminal.LEXICON=lex; P.m1381.terminal.native_topk_static_equity=P.native_topk_static_equity
    P._ensure_trie(lex)
    model,predict,meta=P.load_model()
    roots=P.collect_roots(lex,args.roots,args.seed_start,args.min_bag,args.max_bag)
    warm=Game.new(lex,seed=args.seed_start-1000); warm.apply(P.GreedyAgent().choose(warm.public_view()))
    P.make_champion(args.agent_seed_base-1).choose(warm.public_view())
    rows=[]; changed_g=changed_u=0; t0=time.perf_counter()
    for idx,(seed,view) in enumerate(roots):
        actor=int(view.player); opp=1-actor
        agent=P.make_champion(args.agent_seed_base+idx); control=agent.choose(view)
        t_sel=time.perf_counter()
        moves=list(_rank_search_candidates(generate_plays(view.board,view.rack,lex),view,candidates=6,candidate_pool='equity'))
        if all(P.move_key(control)!=P.move_key(m) for m in moves): moves.append(control)
        feats=[]; positions=[]; cand_vals=[[0.0]*args.worlds for _ in moves]
        for ci,mv in enumerate(moves):
            for wi in range(args.worlds):
                wseed=args.world_base+idx*args.worlds+wi
                g=P.m1381.terminal.make_world(view,wseed); g.apply(mv)
                if g.over:
                    cand_vals[ci][wi]=P.wdl_from_diff(int(g.scores[actor]-g.scores[1-actor])); continue
                board=P.board_text(g); rack=['?' if t.is_blank else t.letter for t in g.racks[opp]]
                feats.append(P.features(board,rack,opp,list(g.scores),len(g.bag))); positions.append((ci,wi,len(feats)-1))
        if feats:
            probs=predict(feats)
            for ci,wi,ri in positions:
                # Our expected WDL from opponent's WDL probabilities.
                cand_vals[ci][wi]=float(probs[ri,0] + 0.5*probs[ri,1])
        means=[statistics.fmean(v) for v in cand_vals]
        ctrl_idx=next(i for i,m in enumerate(moves) if P.move_key(m)==P.move_key(control))
        ug=max(range(len(moves)),key=lambda i:(means[i],-i))
        guard=ug if moves[ug].score>=moves[ctrl_idx].score else ctrl_idx
        select_wall=(time.perf_counter()-t_sel)*1000.0
        # proxy paired finish guarded/unguarded vs control
        mp_g=[]; sp_g=[]; mp_u=[]; sp_u=[]
        arms=[('control',control),('guard',moves[guard])]
        if ug!=guard: arms.append(('unguard',moves[ug]))
        for wi in range(args.proxy_worlds):
            pseed=args.proxy_base+idx*args.proxy_worlds+wi; vals={}
            for arm,mv in arms:
                g=P.m1381.terminal.make_world(view,pseed); g.apply(mv)
                scores=P.m1381.terminal.finish(g,random.Random(pseed^0x4D313438)); diff=int(scores[actor]-scores[1-actor])
                vals[arm]=(P.wdl_from_diff(diff),diff)
            mp_g.append(vals['guard'][0]-vals['control'][0]); sp_g.append(vals['guard'][1]-vals['control'][1])
            uv=vals.get('unguard',vals['guard']); mp_u.append(uv[0]-vals['control'][0]); sp_u.append(uv[1]-vals['control'][1])
        cg=P.move_key(moves[guard])!=P.move_key(control); cu=P.move_key(moves[ug])!=P.move_key(control)
        changed_g+=int(cg); changed_u+=int(cu)
        rows.append({'root_index':idx,'seed':seed,'bag':int(view.bag_count),'margin':int(view.scores[actor]-view.scores[1-actor]),
            'n_candidates':len(moves),'model_means':[round(x,5) for x in means],
            'control_score':int(control.score),'guard_score':int(moves[guard].score),'unguard_score':int(moves[ug].score),
            'changed_guard':cg,'changed_unguard':cu,'select_wall_ms':round(select_wall,2),
            'proxy_mp_guard':statistics.fmean(mp_g),'proxy_sp_guard':statistics.fmean(sp_g),
            'proxy_mp_unguard':statistics.fmean(mp_u),'proxy_sp_unguard':statistics.fmean(sp_u)})
        if (idx+1)%16==0:
            print(json.dumps({'progress':idx+1,'elapsed_s':round(time.perf_counter()-t0,1),'changed_g':changed_g}),flush=True)
    def boot(vals,seed=917899999):
        rng=random.Random(seed); n=len(vals); draws=sorted(statistics.fmean(vals[rng.randrange(n)] for _ in range(n)) for _ in range(20000))
        return [draws[499],draws[19499]]
    mg=[r['proxy_mp_guard'] for r in rows]; sg=[r['proxy_sp_guard'] for r in rows]
    mu=[r['proxy_mp_unguard'] for r in rows]; su=[r['proxy_sp_unguard'] for r in rows]
    tw=sorted(r['select_wall_ms'] for r in rows)
    summary={'roots':len(rows),'min_bag':args.min_bag,'max_bag':args.max_bag,'worlds':args.worlds,'proxy_worlds':args.proxy_worlds,
        'elapsed_s':round(time.perf_counter()-t0,1),'changed_guard':changed_g,'changed_unguard':changed_u,
        'proxy_mp_guard_mean':statistics.fmean(mg),'proxy_mp_guard_ci95':boot(mg),'proxy_sp_guard_mean':statistics.fmean(sg),'proxy_sp_guard_ci95':boot(sg),
        'proxy_mp_unguard_mean':statistics.fmean(mu),'proxy_mp_unguard_ci95':boot(mu),'proxy_sp_unguard_mean':statistics.fmean(su),'proxy_sp_unguard_ci95':boot(su),
        'select_wall_ms_mean':statistics.fmean(tw),'select_wall_ms_p95':tw[int(0.95*(len(tw)-1))],'select_wall_ms_max':max(tw),
        'official_seeds_used':False,'strength_inference_permitted':False}
    args.out.write_text(json.dumps({'schema':'mitsake-premove-afterstate-action-probe/v1','config':{'roots':args.roots,'worlds':args.worlds,'proxy_worlds':args.proxy_worlds,'seed_start':args.seed_start,'world_base':args.world_base,'proxy_base':args.proxy_base,'agent_seed_base':args.agent_seed_base,'min_bag':args.min_bag,'max_bag':args.max_bag},'summary':summary,'rows':rows},indent=2),encoding='utf-8')
    print(json.dumps({'written':str(args.out),'summary':summary},indent=2))
if __name__=='__main__': main()
