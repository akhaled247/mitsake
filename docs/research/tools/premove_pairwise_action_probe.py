import argparse, json, math, random, statistics, sys, time
from pathlib import Path
from functools import lru_cache
import numpy as np, torch
from torch import nn
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT/'mitsake'),str(ROOT/'training'),str(ROOT/'mitsake'/'scripts'),str(Path(__file__).resolve().parent)]
import m1243_spatial_value as base
import m1381_empirical_wdl_objective as m1381
import premove_leaf_action_probe as P
from scrabble_engine.agents import HeuristicAgent, _rank_search_candidates
from scrabble_engine.evaluate import leave_value
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon, default_lexicon_path
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import _ensure_trie, native_rank_search_candidates, native_topk_static_equity

EXP=ROOT/'ai-vault-scrabble/AI_Vault/experiments'
VALUES=dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ",[1,3,3,2,1,4,2,4,1,8,5,1,3,1,1,3,10,1,1,1,1,4,4,8,4,10]))
PREMIUMS=base.PREMIUMS_FLAT

@lru_cache(maxsize=200000)
def klv_cached(key):
    try: return float(leave_value(list(key), lexicon_name="nwl23"))
    except Exception: return -99.0

def count_geometry(board):
    empties=board.count('.')
    anchors=0; empty_tw=0; empty_dw=0
    for r in range(15):
        rb=r*15
        for c in range(15):
            i=rb+c
            if board[i]!='.':
                if PREMIUMS[i]==4: empty_tw+=1
                elif PREMIUMS[i]==3: empty_dw+=1
                continue
            if (r>0 and board[i-15]!='.') or (r<14 and board[i+15]!='.') or (c>0 and board[i-1]!='.') or (c<14 and board[i+1]!='.'):
                anchors+=1
    occ_rows=sum(any(board[r*15+c]!='.' for c in range(15)) for r in range(15))
    occ_cols=sum(any(board[r*15+c]!='.' for c in range(15)) for c in range(15))
    return empties,anchors,empty_tw,empty_dw,occ_rows,occ_cols

def board_str(view):
    return "".join("." if t is None else t.token() for row in view.board.grid for t in row)

def move_placements(move):
    if move.kind!='play': return []
    return [(int(p.row),int(p.col),str(p.letter).upper(),bool(p.is_blank)) for p in move.placements]

def leave_tokens(view,move):
    rack=[t.token().upper() for t in view.rack]
    for _,_,letter,is_blank in move_placements(move):
        tok='?' if is_blank else letter
        try: rack.remove(tok)
        except ValueError:
            # fallback count remove first matching letter if token case differs
            pass
    return rack

def action_features(view, move):
    board=board_str(view)
    e0,a0,tw0,dw0,orr0,orc0=count_geometry(board)
    b=list(board)
    for r,c,letter,is_bl in move_placements(move):
        b[r*15+c]=letter if not is_bl else letter.lower()
    ba="".join(b)
    e1,a1,tw1,dw1,orr1,orc1=count_geometry(ba)
    leave=leave_tokens(view,move)
    lk=klv_cached(''.join(sorted(leave)))
    face=sum(0 if ch=='?' else VALUES.get(ch,0) for ch in leave)
    blanks=leave.count('?'); sct=leave.count('S'); vowels=sum(ch in 'AEIOU' for ch in leave)
    distinct=len(set(leave)); nplaced=len(move_placements(move))
    bag=float(view.bag_count)/100.0; margin=float(view.scores[view.player]-view.scores[1-view.player])/500.0
    score=float(getattr(move,'score',0))/20.0
    leavev=lk/20.0
    # state-constant context + action features and interactions
    state=[margin, bag, float(view.bag_count<=6), float(view.bag_count<=14), e0/225.0]
    act=[score, leavev, face/40.0, float(blanks), sct/2.0, vowels/7.0, distinct/7.0,
         nplaced/7.0, float(nplaced==7), e1/225.0, a1/50.0, tw1/8.0, dw1/16.0,
         (a1-a0)/50.0, (tw1-tw0)/8.0, (dw1-dw0)/16.0, (e1-e0)/225.0,
         score*bag, score*margin, leavev*bag, leavev*margin,
         ((a1-a0)/50.0)*bag, ((tw1-tw0)/8.0)*bag]
    return state+act, (e1,a1,tw1,dw1)

class PairNet(nn.Module):
    def __init__(self,d=30,h=32):
        super().__init__(); self.net=nn.Sequential(nn.Linear(d,h),nn.GELU(),nn.Linear(h,1))
    def forward(self,x): return self.net(x).squeeze(-1)

def load_training_states(lex):
    states=[]
    for label in ['M1474','M1475','M1476']:
        with (EXP/f'{label}_main_control_turns.jsonl').open(encoding='utf-8-sig') as f:
            for line in f:
                r=json.loads(line)
                if r.get('event_id')=='x': pass
                if r.get('agent_id')!='search' or r.get('event_type')!='completed_decision': continue
                if 1<=int(r.get('bag_count_before',0))<=14:
                    states.append((label,int(r['seed']),int(r['game_index']),int(r['turn_index']),r['public_view_before']))
    states.sort(key=lambda x:(x[0],x[1],x[2],x[3]))
    return states

def build_training(lex, states, max_states, cand_count, worlds, world_base):
    X=[]; labels=[]; groups=[]; row_info=[]
    for si,(label,seed,gi,ti,pv) in enumerate(states[:max_states]):
        view=deserialize_view(pv,lex); actor=int(view.player)
        moves=list(native_rank_search_candidates(view,candidates=cand_count,candidate_pool='equity'))
        if len(moves)<2: continue
        vals=[]
        for ci,mv in enumerate(moves):
            mp=[]
            for wi in range(worlds):
                wseed=world_base+(si*cand_count+ci)*worlds+wi
                g=m1381.terminal.make_world(view,wseed); g.apply(mv)
                sc=m1381.terminal.finish(g,random.Random(wseed^0x4D313438)); diff=int(sc[actor]-sc[1-actor])
                mp.append(1.0 if diff>0 else 0.5 if diff==0 else 0.0)
            vals.append(statistics.fmean(mp))
        if len(set(vals))<2: continue
        gidx=len(groups)
        for ci,mv in enumerate(moves):
            f,_=action_features(view,mv); X.append(f); labels.append(vals[ci]); groups.append(gidx)
        row_info.append({'state_index':si,'source':label,'seed':seed,'game_index':gi,'turn_index':ti,'candidate_values':vals})
    # build pair arrays
    pair_i=[]; pair_j=[]; pair_y=[]
    by_group={}
    for idx,g in enumerate(groups): by_group.setdefault(g,[]).append(idx)
    for gidxs in by_group.values():
        for a in range(len(gidxs)):
            for b in range(a+1,len(gidxs)):
                i,j=gidxs[a],gidxs[b]
                if labels[i]>labels[j]: pair_i.append(i); pair_j.append(j); pair_y.append(1)
                elif labels[j]>labels[i]: pair_i.append(j); pair_j.append(i); pair_y.append(1)
    return np.asarray(X,dtype=np.float32), np.asarray(labels,dtype=np.float32), np.asarray(pair_i), np.asarray(pair_j), row_info

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--train-states',type=int,default=442)
    ap.add_argument('--cand-count',type=int,default=4)
    ap.add_argument('--train-worlds',type=int,default=4)
    ap.add_argument('--train-world-base',type=int,default=920500000)
    ap.add_argument('--roots',type=int,default=48)
    ap.add_argument('--seed-start',type=int,default=921000000)
    ap.add_argument('--world-base',type=int,default=921100000)
    ap.add_argument('--proxy-base',type=int,default=921200000)
    ap.add_argument('--agent-seed-base',type=int,default=921300000)
    ap.add_argument('--out',type=Path,default=Path(r'C:\Users\abdul\AppData\Local\Temp\opencode\premove_pairwise_probe.json'))
    args=ap.parse_args()
    lex=Lexicon(default_lexicon_path().read_text(encoding='utf-8').splitlines(),name='NWL23',path=default_lexicon_path())
    m1381.LEXICON=lex; m1381.terminal.LEXICON=lex; m1381.terminal.native_topk_static_equity=native_topk_static_equity
    _ensure_trie(lex)
    t0=time.perf_counter()
    states=load_training_states(lex)
    print(json.dumps({'training_states_available':len(states)}),flush=True)
    X,labels,pair_i,pair_j,row_info=build_training(lex,states,args.train_states,args.cand_count,args.train_worlds,args.train_world_base)
    print(json.dumps({'training_rows':len(X),'pairs':len(pair_i),'states_used':len(row_info),'build_s':round(time.perf_counter()-t0,1)}),flush=True)
    mu=X.mean(0); sd=X.std(0)+1e-6; Xs=torch.tensor(np.clip((X-mu)/sd,-6,6))
    pi=torch.tensor(pair_i,dtype=torch.long); pj=torch.tensor(pair_j,dtype=torch.long)
    torch.manual_seed(41); torch.set_num_threads(4)
    model=PairNet(X.shape[1],32); opt=torch.optim.AdamW(model.parameters(),lr=1e-3,weight_decay=1e-3)
    for epoch in range(120):
        model.train(); perm=torch.randperm(len(pair_i))
        for k in range(0,len(perm),512):
            idx=perm[k:k+512]
            si=model(Xs[pi[idx]]); sj=model(Xs[pj[idx]])
            loss=nn.functional.softplus(-(si-sj)).mean()
            opt.zero_grad(); loss.backward(); opt.step()
    model.eval()
    def score_moves(view,moves):
        feats=[action_features(view,m)[0] for m in moves]
        arr=np.asarray(feats,dtype=np.float32); z=np.clip((arr-mu)/sd,-6,6)
        with torch.no_grad(): return model(torch.tensor(z)).numpy().astype(float)
    # generate fresh roots quickly via HeuristicAgent
    heur=HeuristicAgent(); roots=[]; seed=args.seed_start
    while len(roots)<args.roots and seed<args.seed_start+2000:
        game=Game.new(lex,seed=seed); got=None
        for _ in range(100):
            if game.over: break
            view=game.public_view()
            if 1<=int(view.bag_count)<=6:
                got=view; break
            mv=heur.choose(view)
            if mv is None: break
            game.apply(mv)
        if got is not None: roots.append((seed,got))
        seed+=1
    if len(roots)!=args.roots: raise RuntimeError(f'got {len(roots)} roots')
    print(json.dumps({'roots':len(roots),'root_collect_s':round(time.perf_counter()-t0,1)}),flush=True)
    rows=[]; cg=cug=0
    for idx,(rseed,view) in enumerate(roots):
        actor=int(view.player)
        agent=P.make_champion(args.agent_seed_base+idx); control=agent.choose(view)
        tsel=time.perf_counter()
        moves=list(native_rank_search_candidates(view,candidates=6,candidate_pool='equity'))
        if all(P.move_key(control)!=P.move_key(m) for m in moves): moves.append(control)
        scores_arr=score_moves(view,moves)
        ctrl_idx=next(i for i,m in enumerate(moves) if P.move_key(m)==P.move_key(control))
        ug=int(np.argmax(scores_arr)); guard=ug if moves[ug].score>=moves[ctrl_idx].score else ctrl_idx
        selwall=(time.perf_counter()-tsel)*1000.0
        # proxy all candidates
        pworlds=8; pvals=np.zeros((len(moves),pworlds))
        for wi in range(pworlds):
            pseed=args.proxy_base+idx*pworlds+wi
            for ci,mv in enumerate(moves):
                g=m1381.terminal.make_world(view,pseed); g.apply(mv)
                sc=m1381.terminal.finish(g,random.Random(pseed^0x4D313438)); diff=int(sc[actor]-sc[1-actor])
                pvals[ci,wi]=1.0 if diff>0 else 0.5 if diff==0 else 0.0
        pmeans=pvals.mean(axis=1)
        cg+=int(P.move_key(moves[guard])!=P.move_key(control)); cug+=int(P.move_key(moves[ug])!=P.move_key(control))
        rows.append({'root_index':idx,'seed':rseed,'bag':int(view.bag_count),'n_candidates':len(moves),
            'model_scores':[round(float(x),4) for x in scores_arr],'proxy_means':[round(float(x),4) for x in pmeans],
            'ctrl_idx':ctrl_idx,'guard_idx':guard,'unguard_idx':ug,
            'changed_guard':P.move_key(moves[guard])!=P.move_key(control),'changed_unguard':P.move_key(moves[ug])!=P.move_key(control),
            'select_wall_ms':round(selwall,2),'proxy_mp_guard':float(pmeans[guard]-pmeans[ctrl_idx]),
            'proxy_mp_unguard':float(pmeans[ug]-pmeans[ctrl_idx])})
        if (idx+1)%16==0: print(json.dumps({'progress':idx+1,'elapsed_s':round(time.perf_counter()-t0,1),'changed_g':cg}),flush=True)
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
    corrs=[]; pair_ok=pair_total=0
    for r in rows:
        ms,ps=r['model_scores'],r['proxy_means']
        if len(set(ms))>1 and len(set(ps))>1: corrs.append(spearman(ms,ps))
        for i in range(len(ms)):
            for j in range(i+1,len(ms)):
                if abs(ps[i]-ps[j])>=0.125:
                    pair_total+=1; pair_ok+=int((ms[i]>ms[j])==(ps[i]>ps[j]))
    def boot(vals):
        rng=random.Random(921999999); n=len(vals); draws=sorted(statistics.fmean(vals[rng.randrange(n)] for _ in range(n)) for _ in range(20000)); return [draws[499],draws[19499]]
    mg=[r['proxy_mp_guard'] for r in rows]; mu=[r['proxy_mp_unguard'] for r in rows]; tw=sorted(r['select_wall_ms'] for r in rows)
    summary={'train_states_requested':args.train_states,'training_states_used':len(row_info),'training_pairs':int(len(pair_i)),
        'roots':len(rows),'changed_guard':cg,'changed_unguard':cug,
        'proxy_mp_guard_mean':statistics.fmean(mg),'proxy_mp_guard_ci95':boot(mg),
        'proxy_mp_unguard_mean':statistics.fmean(mu),'proxy_mp_unguard_ci95':boot(mu),
        'mean_spearman_model_vs_proxy':statistics.fmean(corrs) if corrs else None,
        'pairwise_accuracy':pair_ok/pair_total if pair_total else None,'pairwise_total':pair_total,
        'select_wall_ms_mean':statistics.fmean(tw),'select_wall_ms_p95':tw[int(0.95*(len(tw)-1))],'select_wall_ms_max':max(tw),
        'elapsed_s':round(time.perf_counter()-t0,1),'official_seeds_used':False,'strength_inference_permitted':False}
    out={'schema':'mitsake-premove-pairwise-probe/v1','config':{'train_states':args.train_states,'cand_count':args.cand_count,'train_worlds':args.train_worlds,'roots':args.roots,'train_world_base':args.train_world_base,'seed_start':args.seed_start,'world_base':args.world_base,'proxy_base':args.proxy_base,'agent_seed_base':args.agent_seed_base},'summary':summary,'rows':rows}
    args.out.write_text(json.dumps(out,indent=2),encoding='utf-8')
    print(json.dumps({'written':str(args.out),'summary':summary},indent=2))
if __name__=='__main__': main()
