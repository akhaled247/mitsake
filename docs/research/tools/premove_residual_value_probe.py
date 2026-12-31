import json, math, sys, time, os
from pathlib import Path
from functools import lru_cache
from collections import Counter
import numpy as np
import torch
from torch import nn
ROOT=Path(r"C:\GitHub\scrabble")
sys.path[:0]=[str(ROOT/'mitsake'),str(ROOT/'training')]
import m1243_spatial_value as base
from scrabble_engine.evaluate import leave_value
from scrabble_engine.tiles import DISTRIBUTION
from scrabble_engine import klv2_reader
EXP=ROOT/'ai-vault-scrabble/AI_Vault/experiments'
VALUES=dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ",[1,3,3,2,1,4,2,4,1,8,5,1,3,1,1,3,10,1,1,1,1,4,4,8,4,10]))
PREMIUMS=base.PREMIUMS_FLAT
CACHE=Path(r'C:\Users\abdul\AppData\Local\Temp\opencode\premove_features_cache.npz')
@lru_cache(maxsize=300000)
def klv_cached(key):
    try: return float(leave_value(list(key), lexicon_name='nwl23'))
    except Exception: return -99.0
def cdf(z): return 0.5*(1+math.erf(z/math.sqrt(2)))
def base_probs(margin,bag):
    sigma=25.0*math.sqrt(1.0+bag/8.0)
    loss=cdf((-0.5-margin)/sigma); dc=cdf((0.5-margin)/sigma)
    p=[max(0.0,loss),max(0.0,dc-loss),max(0.0,1-dc)]; s=sum(p)
    return [v/s for v in p]
def features(prev_board,rack,actor,prev_scores,prev_bag):
    rack=sorted(str(x).upper() for x in rack)
    leavev=klv_cached(''.join(rack))
    margin=float(prev_scores[actor]-prev_scores[1-actor]); bag=float(prev_bag)
    sigma=25.0*math.sqrt(1.0+bag/8.0); z=margin/sigma
    face=sum(0 if ch=='?' else VALUES[ch] for ch in rack)
    blanks=rack.count('?'); s_count=rack.count('S'); vowels=sum(ch in 'AEIOU' for ch in rack)
    empties=prev_board.count('.')
    anchors=0
    for r in range(15):
        rb=r*15
        for c in range(15):
            i=rb+c
            if prev_board[i]!='.': continue
            if (r>0 and prev_board[i-15]!='.') or (r<14 and prev_board[i+15]!='.') or (c>0 and prev_board[i-1]!='.') or (c<14 and prev_board[i+1]!='.'):
                anchors+=1
    empty_tw=0; empty_dw=0
    for i,ch in enumerate(prev_board):
        if ch=='.':
            if PREMIUMS[i]==4: empty_tw+=1
            elif PREMIUMS[i]==3: empty_dw+=1
    occ_rows=sum(any(prev_board[r*15+c]!='.' for c in range(15)) for r in range(15))
    occ_cols=sum(any(prev_board[r*15+c]!='.' for r in range(15)) for c in range(15))
    return [z, margin/100.0, bag/100.0, sigma/50.0, float(bag==0), float(bag<=6), float(bag<=14),
            empties/225.0, anchors/50.0, empty_tw/8.0, empty_dw/16.0, occ_rows/15.0, occ_cols/15.0,
            len(rack)/7.0, face/40.0, leavev/20.0, float(blanks), s_count/2.0, vowels/7.0,
            len(set(rack))/7.0, prev_scores[actor]/500.0, prev_scores[1-actor]/500.0]
def load_m1373(path):
    xs=[]; ys=[]; seeds=[]; qs=[]; bags=[]
    with open(path,encoding='utf-8') as f:
        next(f)
        for line in f:
            g=json.loads(line); seed=int(g['seed']); rows=g['rows']
            prev='.'*225; prev_scores=[0,0]; prev_bag=86
            for i,row in enumerate(rows):
                actor=int(row['actor']); board=row['board']
                if i>=2: rack=list(rows[i-2]['rack'])
                else:
                    placed=[('?' if new.islower() else new.upper()) for old,new in zip(prev,board) if old=='.' and new!='.']
                    rack=list(row['leave'])+placed
                margin=float(prev_scores[actor]-prev_scores[1-actor]); bag=float(prev_bag)
                y=2 if int(row['wdl'])>0 else 1 if int(row['wdl'])==0 else 0
                xs.append(features(prev,rack,actor,prev_scores,prev_bag)); ys.append(y); seeds.append(seed)
                qs.append(base_probs(margin,bag)); bags.append(int(prev_bag))
                prev=board; prev_scores=list(row['scores']); prev_bag=int(row['bag'])
    return (np.asarray(xs,dtype=np.float32),np.asarray(ys,dtype=np.int64),np.asarray(seeds,dtype=np.int32),
            np.asarray(qs,dtype=np.float64),np.asarray(bags,dtype=np.int32))
def load_external():
    xs=[];ys=[];seeds=[];qs=[];bags=[];cohorts=[]
    for label in ['M1474','M1475','M1476']:
        panel=json.loads((EXP/f'{label}_main_control_panel.json').read_text(encoding='utf-8-sig'))
        outcomes={(int(g['seed']),int(g['index'])):float(g['outcome_a']) for g in panel['games_detail']}
        with (EXP/f'{label}_main_control_turns.jsonl').open(encoding='utf-8-sig') as f:
            for line in f:
                r=json.loads(line)
                if r.get('agent_id')!='search' or r.get('event_type')!='completed_decision': continue
                pv=r['public_view_before']; actor=int(r['player'])
                board=''.join(str(x) for x in r['board_before'])
                rack=[str(x).upper() for x in pv['rack']]
                scores=[int(x) for x in r['scores_before']]; bag=int(r['bag_count_before'])
                oa=outcomes[(int(r['seed']),int(r['game_index']))]
                y=2 if oa==1.0 else 1 if oa==0.5 else 0
                xs.append(features(board,rack,actor,scores,bag)); ys.append(y); seeds.append(int(r['seed']))
                qs.append(base_probs(float(scores[actor]-scores[1-actor]),bag)); bags.append(bag); cohorts.append(label)
    return (np.asarray(xs,dtype=np.float32),np.asarray(ys,dtype=np.int64),np.asarray(seeds,dtype=np.int32),
            np.asarray(qs,dtype=np.float64),np.asarray(bags,dtype=np.int32),np.asarray(cohorts))
class ResidNet(nn.Module):
    def __init__(self,d,h=0):
        super().__init__()
        self.net=nn.Sequential(nn.Linear(d,h),nn.GELU(),nn.Linear(h,3)) if h else nn.Linear(d,3)
        last=self.net[-1] if h else self.net
        nn.init.zeros_(last.weight); nn.init.zeros_(last.bias)
    def forward(self,x): return self.net(x)
def metrics(p,y):
    one=np.eye(3)[y]
    br=np.sum((p-one)**2,axis=1); ll=-np.log(np.clip(p[np.arange(len(y)),y],1e-8,1)); acc=(np.argmax(p,axis=1)==y).astype(float)
    return {'n':int(len(y)),'brier':float(br.mean()),'logloss':float(ll.mean()),'accuracy':float(acc.mean()),
            '_br':br,'_ll':ll,'_acc':acc}
def boot_delta(rows_seed,pred_m,pred_b,y,reps=20000,seed0=149300001):
    seeds=sorted(set(int(x) for x in rows_seed)); idx={s:i for i,s in enumerate(seeds)}; n=len(seeds)
    one=np.eye(3)[y]
    bm=np.sum((pred_m-one)**2,axis=1); bb=np.sum((pred_b-one)**2,axis=1)
    lm=-np.log(np.clip(pred_m[np.arange(len(y)),y],1e-8,1)); lb=-np.log(np.clip(pred_b[np.arange(len(y)),y],1e-8,1))
    out={}
    rng=np.random.default_rng(seed0); draws=rng.integers(0,n,size=(reps,n))
    for name,d in [('brier',bm-bb),('logloss',lm-lb),('negaccuracy',(np.argmax(pred_m,axis=1)==y).astype(float)-(np.argmax(pred_b,axis=1)==y).astype(float))]:
        sums=np.zeros(n); counts=np.zeros(n)
        for i,s in enumerate(rows_seed): si=idx[int(s)]; sums[si]+=d[i]; counts[si]+=1
        bs=sums[draws].sum(axis=1)/counts[draws].sum(axis=1)
        out[name]={'mean':float(d.mean()),'ci95':[float(np.quantile(bs,0.025)),float(np.quantile(bs,0.975))]}
    return out
def predict(model,X,mu,sd,q):
    Xs=np.clip((X-mu)/sd,-6,6)
    with torch.no_grad():
        return torch.softmax(torch.tensor(np.log(np.clip(q,1e-8,1)))+model(torch.tensor(Xs)),dim=1).numpy().astype(np.float64)
def train_model(X,y,q,h,seed,epochs=24,drop=()):
    keep=[i for i in range(X.shape[1]) if i not in drop]
    Xk=X[:,keep]; mu=Xk.mean(0); sd=Xk.std(0)+1e-6; Xs=np.clip((Xk-mu)/sd,-6,6)
    torch.manual_seed(seed); torch.set_num_threads(4)
    model=ResidNet(len(keep),h); opt=torch.optim.AdamW(model.parameters(),lr=1e-3,weight_decay=1e-3)
    xt=torch.tensor(Xs); yt=torch.tensor(y); logq=torch.tensor(np.log(np.clip(q,1e-8,1)))
    for _ in range(epochs):
        model.train(); perm=torch.randperm(len(xt))
        for i in range(0,len(xt),256):
            idx=perm[i:i+256]; loss=nn.functional.cross_entropy(logq[idx]+model(xt[idx]),yt[idx])
            opt.zero_grad(); loss.backward(); opt.step()
    model.eval()
    def pred(Xnew,qnew):
        Xk=Xnew[:,keep]; Xs=np.clip((Xk-mu)/sd,-6,6)
        with torch.no_grad():
            return torch.softmax(torch.tensor(np.log(np.clip(qnew,1e-8,1)))+model(torch.tensor(Xs)),dim=1).numpy().astype(np.float64)
    return pred
if __name__=='__main__':
    t0=time.time()
    if CACHE.exists():
        z=np.load(CACHE)
        tr=tuple(z['tr_'+k] for k in ['X','y','seed','q','bag'])
        va=tuple(z['va_'+k] for k in ['X','y','seed','q','bag'])
        he=tuple(z['he_'+k] for k in ['X','y','seed','q','bag'])
        ex=tuple(z['ex_'+k] for k in ['X','y','seed','q','bag','cohort'])
        print('cache loaded',round(time.time()-t0,1),flush=True)
    else:
        tr=load_m1373(EXP/'M1373_train.jsonl'); print('train',round(time.time()-t0,1),flush=True)
        va=load_m1373(EXP/'M1373_validation.jsonl'); print('val',round(time.time()-t0,1),flush=True)
        he=load_m1373(EXP/'M1373_heldout.jsonl'); print('held',round(time.time()-t0,1),flush=True)
        ex=load_external(); print('ext',round(time.time()-t0,1),flush=True)
        np.savez_compressed(CACHE,
            tr_X=tr[0],tr_y=tr[1],tr_seed=tr[2],tr_q=tr[3],tr_bag=tr[4],
            va_X=va[0],va_y=va[1],va_seed=va[2],va_q=va[3],va_bag=va[4],
            he_X=he[0],he_y=he[1],he_seed=he[2],he_q=he[3],he_bag=he[4],
            ex_X=ex[0],ex_y=ex[1],ex_seed=ex[2],ex_q=ex[3],ex_bag=ex[4],ex_cohort=ex[5])
    Xtr,ytr,str_,qtr,btr=tr; Xva,yva,sva,qva,bva=va; Xhe,yhe,she,qhe,bhe=he; Xex,yex,sex,qex,bex,cex=ex
    res={}
    for name,h,seed,drop in [('mlp32',32,12,()),('linear',0,11,()),('linear_no_leave',0,13,(15,)),('mlp32_no_leave',32,14,(15,))]:
        t1=time.time(); pred=train_model(Xtr,ytr,qtr,h,seed,drop=drop)
        pv=pred(Xva,qva); ph=pred(Xhe,qhe); pe=pred(Xex,qex)
        print(name,'train_s',round(time.time()-t1,1),'val',metrics(pv,yva),'held',metrics(ph,yhe),flush=True)
        print(name,'ext',metrics(pe,yex))
        res[name]={'pv':pv,'ph':ph,'pe':pe}
        np.savez_compressed(rf'C:\Users\abdul\AppData\Local\Temp\opencode\premove_{name}_preds.npz',pv=pv,ph=ph,pe=pe)
    print('baseline val',metrics(qva,yva),'held',metrics(qhe,yhe),'ext',metrics(qex,yex))
    # bootstrap external all/cohorts/bag1-6 for selected mlp32 and linear
    for name in ['mlp32','linear']:
        pe=res[name]['pe']
        print('BOOT',name,'ext all',boot_delta(sex,pe,qex,yex))
        for c in ['M1474','M1475','M1476']:
            m=cex==c; print('BOOT',name,'ext',c,boot_delta(sex[m],pe[m],qex[m],yex[m]))
        for label,mask in [('bag0',bex==0),('bag1-6',(bex>=1)&(bex<=6)),('bag7-14',(bex>=7)&(bex<=14)),('bag15-30',(bex>=15)&(bex<=30)),('bag31+',bex>=31)]:
            print('BOOT',name,'ext',label,int(mask.sum()),boot_delta(sex[mask],pe[mask],qex[mask],yex[mask]))
        print('BOOT',name,'held',boot_delta(she,res[name]['ph'],qhe,yhe))
        print('BOOT',name,'val',boot_delta(sva,res[name]['pv'],qva,yva))
