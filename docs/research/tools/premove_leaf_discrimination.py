import argparse, json, math, random, statistics, sys, time
from pathlib import Path
import numpy as np, torch
TEMP=Path(r"C:\Users\abdul\AppData\Local\Temp\opencode")
sys.path.insert(0,str(Path(__file__).resolve().parent))
import premove_leaf_action_probe as P
from scrabble_engine.agents import GreedyAgent, _rank_search_candidates
from scrabble_engine.game import Game
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import native_best_play

def spearman(x,y):
    def ranks(v):
        order=sorted(range(len(v)), key=lambda i:v[i]); r=[0.0]*len(v); i=0
        while i<len(order):
            j=i
            while j+1<len(order) and v[order[j+1]]==v[order[i]]: j+=1
            avg=(i+j)/2.0+1
            for k in range(i,j+1): r[order[k]]=avg
            i=j+1
        return r
    rx,ry=ranks(x),ranks(y); mx=statistics.fmean(rx); my=statistics.fmean(ry)
    num=sum((a-mx)*(b-my) for a,b in zip(rx,ry)); dx=math.sqrt(sum((a-mx)**2 for a in rx)); dy=math.sqrt(sum((b-my)**2 for b in ry))
    return num/(dx*dy) if dx and dy else 0.0

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--roots',type=int,default=48); ap.add_argument('--leaf-worlds',type=int,default=32); ap.add_argument('--proxy-worlds',type=int,default=12)
    ap.add_argument('--seed-start',type=int,default=917070000); ap.add_argument('--sel-world-base',type=int,default=917370000); ap.add_argument('--proxy-world-base',type=int,default=917470000); ap.add_argument('--agent-seed-base',type=int,default=917270000)
    ap.add_argument('--out',type=Path,default=TEMP/'premove_leaf_discrimination.json')
    args=ap.parse_args()
    lex=P.Lexicon(P.default_lexicon_path().read_text(encoding='utf-8').splitlines(), name='NWL23', path=P.default_lexicon_path())
    P.m1381.LEXICON=lex; P.m1381.terminal.LEXICON=lex; P.m1381.terminal.native_topk_static_equity=P.native_topk_static_equity
    P._ensure_trie(lex)
    model,predict,meta=P.load_model()
    roots=P.collect_roots(lex,args.roots,args.seed_start,1,6)
    arm_control=[]; arm_guard=[]; arm_unguard=[]; corrs=[]; pair_ok=0; pair_total=0; rows=[]
    t0=time.perf_counter()
    for idx,(seed,view) in enumerate(roots):
        actor=int(view.player); agent=P.make_champion(args.agent_seed_base+idx); control=agent.choose(view)
        moves=list(_rank_search_candidates(generate_plays(view.board,view.rack,lex),view,candidates=6,candidate_pool='equity'))
        if all(P.move_key(control)!=P.move_key(m) for m in moves): moves.append(control)
        # leaf model values
        cand_vals=[]; feats=[]; positions=[]
        for ci,mv in enumerate(moves):
            vals=[0.0]*args.leaf_worlds
            for wi in range(args.leaf_worlds):
                wseed=args.sel_world_base+idx*args.leaf_worlds+wi
                g=P.m1381.terminal.make_world(view,wseed); g.apply(mv)
                if g.over:
                    vals[wi]=P.wdl_from_diff(int(g.scores[actor]-g.scores[1-actor])); continue
                ov=g.public_view(); rep=native_best_play(ov.board,ov.rack,lex).best
                if rep is None: rep=P.m1381.terminal.static_pick(g)
                g.apply(rep)
                if g.over:
                    vals[wi]=P.wdl_from_diff(int(g.scores[actor]-g.scores[1-actor])); continue
                board=P.board_text(g); rack=['?' if t.is_blank else t.letter for t in g.racks[actor]]
                feats.append(P.features(board,rack,actor,list(g.scores),len(g.bag))); positions.append((ci,wi,len(feats)-1))
            cand_vals.append(vals)
        if feats:
            probs=predict(feats)
            for ci,wi,ri in positions: cand_vals[ci][wi]=float(probs[ri,2]+0.5*probs[ri,1])
        means=[statistics.fmean(v) for v in cand_vals]
        # proxy values for all candidates on paired worlds
        proxy_vals=[[0.0]*args.proxy_worlds for _ in moves]
        for wi in range(args.proxy_worlds):
            pseed=args.proxy_world_base+idx*args.proxy_worlds+wi
            for ci,mv in enumerate(moves):
                g=P.m1381.terminal.make_world(view,pseed); g.apply(mv)
                scores=P.m1381.terminal.finish(g,random.Random(pseed^0x4D313438))
                diff=int(scores[actor]-scores[1-actor]); proxy_vals[ci][wi]=P.wdl_from_diff(diff)
        proxy_means=[statistics.fmean(v) for v in proxy_vals]
        ctrl_idx=next(i for i,m in enumerate(moves) if P.move_key(m)==P.move_key(control))
        ug_idx=max(range(len(moves)),key=lambda i:(means[i],-i))
        guard_idx=ug_idx if moves[ug_idx].score>=moves[ctrl_idx].score else ctrl_idx
        # correlations across candidates with variance in proxy
        if len(set(proxy_means))>1 and len(set(means))>1:
            corrs.append(spearman(means,proxy_means))
        for i in range(len(moves)):
            for j in range(i+1,len(moves)):
                if abs(proxy_means[i]-proxy_means[j])>=0.125: # at least 1.5/12 world diff? use .125
                    pair_total+=1
                    pair_ok+=int((means[i]>means[j])==(proxy_means[i]>proxy_means[j]))
        arm_control.append(proxy_means[ctrl_idx]); arm_guard.append(proxy_means[guard_idx]); arm_unguard.append(proxy_means[ug_idx])
        row={'root_index':idx,'seed':seed,'bag':int(view.bag_count),'n_candidates':len(moves),
             'model_means':[round(x,4) for x in means],'proxy_means':[round(x,4) for x in proxy_means],
             'control_idx':ctrl_idx,'unguarded_idx':ug_idx,'guarded_idx':guard_idx,
             'changed_guarded':guard_idx!=ctrl_idx,'changed_unguarded':ug_idx!=ctrl_idx,
             'proxy_best_idx':max(range(len(moves)),key=lambda i:proxy_means[i]),
             'model_value_control':means[ctrl_idx],'model_value_guard':means[guard_idx],
             'proxy_delta_guard':proxy_means[guard_idx]-proxy_means[ctrl_idx],
             'proxy_delta_unguard':proxy_means[ug_idx]-proxy_means[ctrl_idx]}
        rows.append(row)
        if (idx+1)%8==0:
            print(json.dumps({'progress':idx+1,'elapsed_s':round(time.perf_counter()-t0,1),'last_delta_g':round(row['proxy_delta_guard'],3)}),flush=True)
    def boot(vals):
        rng=random.Random(917079999); n=len(vals); draws=sorted(statistics.fmean(vals[rng.randrange(n)] for _ in range(n)) for _ in range(20000))
        return [draws[499],draws[19499]]
    deltas_g=[r['proxy_delta_guard'] for r in rows]; deltas_u=[r['proxy_delta_unguard'] for r in rows]
    summary={
        'roots':len(rows),'leaf_worlds':args.leaf_worlds,'proxy_worlds':args.proxy_worlds,'elapsed_s':round(time.perf_counter()-t0,1),
        'changed_guarded':sum(r['changed_guarded'] for r in rows),'changed_unguarded':sum(r['changed_unguarded'] for r in rows),
        'guard_proxy_delta_mean':statistics.fmean(deltas_g),'guard_proxy_delta_ci95':boot(deltas_g),
        'unguard_proxy_delta_mean':statistics.fmean(deltas_u),'unguard_proxy_delta_ci95':boot(deltas_u),
        'control_proxy_mean':statistics.fmean(arm_control),
        'mean_spearman_model_vs_proxy':statistics.fmean(corrs) if corrs else None,
        'pairwise_accuracy_threshold_0.125':pair_ok/pair_total if pair_total else None,
        'pairwise_total':pair_total,
        'model_best_proxy_mean':statistics.fmean(max(r['proxy_means']) for r in rows),
    }
    args.out.write_text(json.dumps({'schema':'mitsake-premove-leaf-discrimination/v1','config':vars(args) if False else {'roots':args.roots,'leaf_worlds':args.leaf_worlds,'proxy_worlds':args.proxy_worlds,'seed_start':args.seed_start,'sel_world_base':args.sel_world_base,'proxy_world_base':args.proxy_world_base,'agent_seed_base':args.agent_seed_base},'summary':summary,'rows':rows},indent=2),encoding='utf-8')
    print(json.dumps({'written':str(args.out),'summary':summary},indent=2))
if __name__=='__main__': main()
