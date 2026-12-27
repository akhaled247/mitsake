import argparse, json, math, random, statistics, sys, time
from pathlib import Path
import numpy as np, torch
TEMP=Path(r"C:\Users\abdul\AppData\Local\Temp\opencode")
sys.path.insert(0,str(Path(__file__).resolve().parent))
import premove_leaf_action_probe as P
import premove_both_value_probe as B
from scrabble_engine.agents import _rank_search_candidates
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import generate_plays

MODEL_PATH=Path(r"C:\GitHub\scrabble\docs\research\discovery\premove_model\premove_both_mlp32.pt")

def load_both():
    obj=torch.load(MODEL_PATH,map_location='cpu',weights_only=True)
    model=B.ResidNet(30,32); model.load_state_dict(obj['state_dict']); model.eval()
    mu=np.asarray(obj['mu'],dtype=np.float32); sd=np.asarray(obj['sd'],dtype=np.float32)
    def pred(feats):
        x=np.asarray(feats,dtype=np.float32); z=np.clip((x-mu)/sd,-6,6)
        with torch.no_grad(): return torch.softmax(torch.tensor(z),dim=-1).numpy()
    return pred,obj

def spearman(x,y):
    def ranks(v):
        order=sorted(range(len(v)),key=lambda i:v[i]); r=[0.0]*len(v); i=0
        while i<len(order):
            j=i
            while j+1<len(order) and v[order[j+1]]==v[order[i]]: j+=1
            avg=(i+j)/2+1
            for k in range(i,j+1): r[order[k]]=avg
            i=j+1
        return r
    rx,ry=ranks(x),ranks(y); mx=statistics.fmean(rx); my=statistics.fmean(ry)
    num=sum((a-mx)*(b-my) for a,b in zip(rx,ry)); dx=math.sqrt(sum((a-mx)**2 for a in rx)); dy=math.sqrt(sum((b-my)**2 for b in ry))
    return num/(dx*dy) if dx and dy else 0.0

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--mode',choices=['leaf','afterstate'],default='leaf')
    ap.add_argument('--roots',type=int,default=64); ap.add_argument('--worlds',type=int,default=32); ap.add_argument('--proxy-worlds',type=int,default=12)
    ap.add_argument('--seed-start',type=int,default=918000000); ap.add_argument('--world-base',type=int,default=918100000); ap.add_argument('--proxy-base',type=int,default=918200000); ap.add_argument('--agent-seed-base',type=int,default=918300000)
    ap.add_argument('--out',type=Path,default=TEMP/'premove_both_probe.json')
    args=ap.parse_args()
    lex=Lexicon(P.default_lexicon_path().read_text(encoding='utf-8').splitlines(), name='NWL23', path=P.default_lexicon_path())
    P.m1381.LEXICON=lex; P.m1381.terminal.LEXICON=lex; P.m1381.terminal.native_topk_static_equity=P.native_topk_static_equity
    P._ensure_trie(lex)
    pred,meta=load_both()
    roots=P.collect_roots(lex,args.roots,args.seed_start,1,6)
    warm=Game.new(lex,seed=args.seed_start-1000); warm.apply(P.GreedyAgent().choose(warm.public_view()))
    P.make_champion(args.agent_seed_base-1).choose(warm.public_view())
    rows=[]; changed_g=changed_u=0; corrs=[]; pair_ok=pair_total=0; t0=time.perf_counter()
    for idx,(seed,view) in enumerate(roots):
        actor=int(view.player); opp=1-actor
        agent=P.make_champion(args.agent_seed_base+idx); control=agent.choose(view)
        t_sel=time.perf_counter()
        moves=list(_rank_search_candidates(generate_plays(view.board,view.rack,lex),view,candidates=6,candidate_pool='equity'))
        if all(P.move_key(control)!=P.move_key(m) for m in moves): moves.append(control)
        cand_vals=[[0.0]*args.worlds for _ in moves]; feats=[]; positions=[]
        for ci,mv in enumerate(moves):
            for wi in range(args.worlds):
                wseed=args.world_base+idx*args.worlds+wi
                g=P.m1381.terminal.make_world(view,wseed); g.apply(mv)
                if args.mode=='leaf':
                    if g.over:
                        cand_vals[ci][wi]=P.wdl_from_diff(int(g.scores[actor]-g.scores[1-actor])); continue
                    ov=g.public_view(); rep=P.native_best_play(ov.board,ov.rack,lex).best
                    if rep is None: rep=P.m1381.terminal.static_pick(g)
                    g.apply(rep)
                    if g.over:
                        cand_vals[ci][wi]=P.wdl_from_diff(int(g.scores[actor]-g.scores[1-actor])); continue
                    board=P.board_text(g)
                    own=['?' if t.is_blank else t.letter for t in g.racks[actor]]
                    other=['?' if t.is_blank else t.letter for t in g.racks[opp]]
                    feats.append(B.features(board,own,other,actor,list(g.scores),len(g.bag)))
                    positions.append((ci,wi,len(feats)-1,0))
                else:
                    if g.over:
                        cand_vals[ci][wi]=P.wdl_from_diff(int(g.scores[actor]-g.scores[1-actor])); continue
                    board=P.board_text(g)
                    own=['?' if t.is_blank else t.letter for t in g.racks[opp]]
                    other=['?' if t.is_blank else t.letter for t in g.racks[actor]]
                    feats.append(B.features(board,own,other,opp,list(g.scores),len(g.bag)))
                    positions.append((ci,wi,len(feats)-1,1))
        if feats:
            probs=pred(feats)
            for ci,wi,ri,flip in positions:
                if flip: cand_vals[ci][wi]=float(probs[ri,0]+0.5*probs[ri,1])
                else: cand_vals[ci][wi]=float(probs[ri,2]+0.5*probs[ri,1])
        means=[statistics.fmean(v) for v in cand_vals]
        ctrl_idx=next(i for i,m in enumerate(moves) if P.move_key(m)==P.move_key(control))
        ug=max(range(len(moves)),key=lambda i:(means[i],-i))
        guard=ug if moves[ug].score>=moves[ctrl_idx].score else ctrl_idx
        select_wall=(time.perf_counter()-t_sel)*1000.0
        proxy_mp_guard=[]; proxy_sp_guard=[]
        proxy_vals=[[0.0]*args.proxy_worlds for _ in moves]
        for wi in range(args.proxy_worlds):
            pseed=args.proxy_base+idx*args.proxy_worlds+wi
            for ci,mv in enumerate(moves):
                g=P.m1381.terminal.make_world(view,pseed); g.apply(mv)
                sc=P.m1381.terminal.finish(g,random.Random(pseed^0x4D313438)); diff=int(sc[actor]-sc[1-actor])
                proxy_vals[ci][wi]=P.wdl_from_diff(diff)
        pmeans=[statistics.fmean(v) for v in proxy_vals]
        if len(set(pmeans))>1 and len(set(means))>1: corrs.append(spearman(means,pmeans))
        for i in range(len(moves)):
            for j in range(i+1,len(moves)):
                if abs(pmeans[i]-pmeans[j])>=0.125:
                    pair_total+=1; pair_ok+=int((means[i]>means[j])==(pmeans[i]>pmeans[j]))
        cg=P.move_key(moves[guard])!=P.move_key(control); cu=P.move_key(moves[ug])!=P.move_key(control)
        changed_g+=int(cg); changed_u+=int(cu)
        rows.append({'root_index':idx,'seed':seed,'bag':int(view.bag_count),'margin':int(view.scores[actor]-view.scores[1-actor]),'n_candidates':len(moves),
            'model_means':[round(x,5) for x in means],'proxy_means':[round(x,5) for x in pmeans],
            'ctrl_idx':ctrl_idx,'guard_idx':guard,'unguard_idx':ug,'changed_guard':cg,'changed_unguard':cu,
            'select_wall_ms':round(select_wall,2),
            'proxy_mp_guard':pmeans[guard]-pmeans[ctrl_idx],'proxy_sp_guard':None,
            'proxy_mp_unguard':pmeans[ug]-pmeans[ctrl_idx]})
        if (idx+1)%16==0: print(json.dumps({'progress':idx+1,'elapsed_s':round(time.perf_counter()-t0,1),'changed_g':changed_g}),flush=True)
    def boot(vals):
        rng=random.Random(918999999); n=len(vals); draws=sorted(statistics.fmean(vals[rng.randrange(n)] for _ in range(n)) for _ in range(20000))
        return [draws[499],draws[19499]]
    mg=[r['proxy_mp_guard'] for r in rows]; mu=[r['proxy_mp_unguard'] for r in rows]
    tw=sorted(r['select_wall_ms'] for r in rows)
    summary={'mode':args.mode,'roots':len(rows),'worlds':args.worlds,'proxy_worlds':args.proxy_worlds,'elapsed_s':round(time.perf_counter()-t0,1),
        'changed_guard':changed_g,'changed_unguard':changed_u,
        'proxy_mp_guard_mean':statistics.fmean(mg),'proxy_mp_guard_ci95':boot(mg),
        'proxy_mp_unguard_mean':statistics.fmean(mu),'proxy_mp_unguard_ci95':boot(mu),
        'mean_spearman_model_vs_proxy':statistics.fmean(corrs) if corrs else None,
        'pairwise_accuracy':pair_ok/pair_total if pair_total else None,'pairwise_total':pair_total,
        'select_wall_ms_mean':statistics.fmean(tw),'select_wall_ms_p95':tw[int(0.95*(len(tw)-1))],'select_wall_ms_max':max(tw),
        'official_seeds_used':False,'strength_inference_permitted':False}
    args.out.write_text(json.dumps({'schema':'mitsake-premove-both-rack-action-probe/v1','config':{'mode':args.mode,'roots':args.roots,'worlds':args.worlds,'proxy_worlds':args.proxy_worlds,'seed_start':args.seed_start,'world_base':args.world_base,'proxy_base':args.proxy_base,'agent_seed_base':args.agent_seed_base},'summary':summary,'rows':rows},indent=2),encoding='utf-8')
    print(json.dumps({'written':str(args.out),'summary':summary},indent=2))
if __name__=='__main__': main()
