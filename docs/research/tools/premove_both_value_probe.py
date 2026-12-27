import json, math, sys, time, os
from pathlib import Path
from functools import lru_cache
import numpy as np, torch
from torch import nn
ROOT=Path(r"C:\GitHub\scrabble")
sys.path[:0]=[str(ROOT/'mitsake'),str(ROOT/'training')]
import m1243_spatial_value as base
from scrabble_engine.evaluate import leave_value
EXP=ROOT/'ai-vault-scrabble/AI_Vault/experiments'
VALUES=dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ",[1,3,3,2,1,4,2,4,1,8,5,1,3,1,1,3,10,1,1,1,1,4,4,8,4,10]))
PREMIUMS=base.PREMIUMS_FLAT
CACHE=Path(r'C:\Users\abdul\AppData\Local\Temp\opencode\premove_both_cache.npz')
@lru_cache(maxsize=400000)
def klv_cached(key):
    try: return float(leave_value(list(key), lexicon_name='nwl23'))
    except Exception: return -99.0
def cdf(z): return 0.5*(1+math.erf(z/math.sqrt(2)))
def base_probs(margin,bag):
    sigma=25.0*math.sqrt(1.0+bag/8.0); loss=cdf((-0.5-margin)/sigma); dc=cdf((0.5-margin)/sigma)
    p=[max(0.0,loss),max(0.0,dc-loss),max(0.0,1-dc)]; s=sum(p); return [v/s for v in p]
def rack_feats(rack):
    rack=sorted(str(x).upper() for x in rack)
    return (klv_cached(''.join(rack))/20.0,
            sum(0 if ch=='?' else VALUES[ch] for ch in rack)/40.0,
            float(rack.count('?')), rack.count('S')/2.0, sum(ch in 'AEIOU' for ch in rack)/7.0,
            len(set(rack))/7.0)
def features(both_board, own_rack, other_rack, actor, scores, bag):
    # both_board is pre-move board; own_rack actor; other_rack non-actor.
    own=rack_feats(own_rack); other=rack_feats(other_rack)
    margin=float(scores[actor]-scores[1-actor]); bagf=float(bag); sigma=25.0*math.sqrt(1.0+bagf/8.0); z=margin/sigma
    empties=both_board.count('.')
    anchors=0
    for r in range(15):
        rb=r*15
        for c in range(15):
            i=rb+c
            if both_board[i]!='.': continue
            if (r>0 and both_board[i-15]!='.') or (r<14 and both_board[i+15]!='.') or (c>0 and both_board[i-1]!='.') or (c<14 and both_board[i+1]!='.'):
                anchors+=1
    empty_tw=0; empty_dw=0
    for i,ch in enumerate(both_board):
        if ch=='.':
            if PREMIUMS[i]==4: empty_tw+=1
            elif PREMIUMS[i]==3: empty_dw+=1
    occ_rows=sum(any(both_board[r*15+c]!='.' for c in range(15)) for r in range(15))
    occ_cols=sum(any(both_board[r*15+c]!='.' for r in range(15)) for c in range(15))
    actor_feats=[z, margin/100.0, bagf/100.0, sigma/50.0, float(bagf==0), float(bagf<=6), float(bagf<=14),
            empties/225.0, anchors/50.0, empty_tw/8.0, empty_dw/16.0, occ_rows/15.0, occ_cols/15.0,
            len(own_rack)/7.0, *own, scores[actor]/500.0, scores[1-actor]/500.0]
    other_feats=[*other, own[0]-other[0], own[1]-other[1]]
    return actor_feats+other_feats
def load_m1373(path):
    xs=[]; ys=[]; seeds=[]; qs=[]; bags=[]
    with open(path,encoding='utf-8') as f:
        next(f)
        for line in f:
            g=json.loads(line); seed=int(g['seed']); rows=g['rows']
            prev='.'*225; prev_scores=[0,0]; prev_bag=86
            for i,row in enumerate(rows):
                actor=int(row['actor']); board=row['board']
                if i>=2: own=list(rows[i-2]['rack'])
                else:
                    placed=[('?' if new.islower() else new.upper()) for old,new in zip(prev,board) if old=='.' and new!='.']
                    own=list(row['leave'])+placed
                if i>=1:
                    other=list(rows[i-1]['rack'])
                    margin=float(prev_scores[actor]-prev_scores[1-actor]); bagf=float(prev_bag)
                    y=2 if int(row['wdl'])>0 else 1 if int(row['wdl'])==0 else 0
                    xs.append(features(prev,own,other,actor,prev_scores,prev_bag)); ys.append(y); seeds.append(seed)
                    qs.append(base_probs(margin,bagf)); bags.append(int(prev_bag))
                prev=board; prev_scores=list(row['scores']); prev_bag=int(row['bag'])
    return (np.asarray(xs,dtype=np.float32),np.asarray(ys,dtype=np.int64),np.asarray(seeds,dtype=np.int32),
            np.asarray(qs,dtype=np.float64),np.asarray(bags,dtype=np.int32))
class ResidNet(nn.Module):
    def __init__(self,d,h=32):
        super().__init__(); self.net=nn.Sequential(nn.Linear(d,h),nn.GELU(),nn.Linear(h,3))
        nn.init.zeros_(self.net[-1].weight); nn.init.zeros_(self.net[-1].bias)
    def forward(self,x): return self.net(x)
def met(p,y):
    one=np.eye(3)[y]
    return {'n':int(len(y)),'brier':float(np.mean(np.sum((p-one)**2,axis=1))),'logloss':float(np.mean(-np.log(np.clip(p[np.arange(len(y)),y],1e-8,1)))),'accuracy':float(np.mean(np.argmax(p,axis=1)==y))}
def predict(model,X,mu,sd,q):
    with torch.no_grad():
        z=np.clip((X-mu)/sd,-6,6)
        return torch.softmax(torch.tensor(np.log(np.clip(q,1e-8,1)))+model(torch.tensor(z)),dim=1).numpy().astype(np.float64)
def main():
    t0=time.time()
    if CACHE.exists():
        z=np.load(CACHE)
        tr=tuple(z['tr_'+k] for k in ['X','y','seed','q','bag']); va=tuple(z['va_'+k] for k in ['X','y','seed','q','bag']); he=tuple(z['he_'+k] for k in ['X','y','seed','q','bag'])
    else:
        tr=load_m1373(EXP/'M1373_train.jsonl'); print('train',tr[0].shape,round(time.time()-t0,1),flush=True)
        va=load_m1373(EXP/'M1373_validation.jsonl'); print('val',va[0].shape,round(time.time()-t0,1),flush=True)
        he=load_m1373(EXP/'M1373_heldout.jsonl'); print('held',he[0].shape,round(time.time()-t0,1),flush=True)
        np.savez_compressed(CACHE,tr_X=tr[0],tr_y=tr[1],tr_seed=tr[2],tr_q=tr[3],tr_bag=tr[4],
            va_X=va[0],va_y=va[1],va_seed=va[2],va_q=va[3],va_bag=va[4],
            he_X=he[0],he_y=he[1],he_seed=he[2],he_q=he[3],he_bag=he[4])
    Xtr,ytr,_,qtr,_=tr; Xva,yva,_,qva,_=va; Xhe,yhe,_,qhe,_=he
    print('baseline val',met(qva,yva),'held',met(qhe,yhe))
    for name,h,seed in [('linear',0,21),('mlp32',32,22)]:
        mu=Xtr.mean(0); sd=Xtr.std(0)+1e-6; Xs=torch.tensor(np.clip((Xtr-mu)/sd,-6,6)); yt=torch.tensor(ytr); qlog=torch.tensor(np.log(np.clip(qtr,1e-8,1)))
        torch.manual_seed(seed); torch.set_num_threads(4)
        model=ResidNet(Xtr.shape[1],h) if h else nn.Linear(Xtr.shape[1],3)
        if not h: nn.init.zeros_(model.weight); nn.init.zeros_(model.bias)
        opt=torch.optim.AdamW(model.parameters(),lr=1e-3,weight_decay=1e-3)
        for ep in range(24):
            model.train(); perm=torch.randperm(len(Xs))
            for i in range(0,len(Xs),256):
                idx=perm[i:i+256]; loss=nn.functional.cross_entropy(qlog[idx]+model(Xs[idx]),yt[idx])
                opt.zero_grad(); loss.backward(); opt.step()
        model.eval()
        pv=predict(model,Xva,mu,sd,qva); ph=predict(model,Xhe,mu,sd,qhe)
        print(name,'val',met(pv,yva),'held',met(ph,yhe),flush=True)
        if name=='mlp32':
            torch.save({'state_dict':model.state_dict(),'mu':mu.tolist(),'sd':sd.tolist(),'feat_dim':int(Xtr.shape[1]),'seed':seed,'epochs':24,'train_rows':int(len(Xtr))},r'C:\Users\abdul\AppData\Local\Temp\opencode\premove_both_mlp32.pt')
    print('done',round(time.time()-t0,1),flush=True)
if __name__=='__main__': main()
