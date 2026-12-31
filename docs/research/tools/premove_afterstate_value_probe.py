import json, math, sys, time
from pathlib import Path
import numpy as np, torch
from torch import nn
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT/'mitsake'),str(ROOT/'training'),str(Path(__file__).resolve().parent)]
import premove_both_value_probe as B
EXP=ROOT/'ai-vault-scrabble/AI_Vault/experiments'
CACHE=Path(r'C:\Users\abdul\AppData\Local\Temp\opencode\premove_afterstate_cache.npz')
MODEL_OUT=Path(r'C:\Users\abdul\AppData\Local\Temp\opencode\premove_afterstate_mlp32.pt')

def load(path):
    xs=[]; ys=[]; seeds=[]; qs=[]; bags=[]
    with open(path,encoding='utf-8') as f:
        next(f)
        for line in f:
            g=json.loads(line); seed=int(g['seed']); rows=g['rows']
            for i in range(1,len(rows)):
                row=rows[i]; actor=int(row['actor'])
                own=list(row['rack']); other=list(rows[i-1]['rack'])
                board=row['board']; scores=list(row['scores']); bag=int(row['bag'])
                margin=float(scores[actor]-scores[1-actor]); y=2 if int(row['wdl'])>0 else 1 if int(row['wdl'])==0 else 0
                xs.append(B.features(board,own,other,actor,scores,bag)); ys.append(y); seeds.append(seed)
                qs.append(B.base_probs(margin,float(bag))); bags.append(bag)
    return (np.asarray(xs,dtype=np.float32),np.asarray(ys,dtype=np.int64),np.asarray(seeds,dtype=np.int32),
            np.asarray(qs,dtype=np.float64),np.asarray(bags,dtype=np.int32))

def main():
    t0=time.time()
    if CACHE.exists():
        z=np.load(CACHE)
        tr=tuple(z['tr_'+k] for k in ['X','y','seed','q','bag']); va=tuple(z['va_'+k] for k in ['X','y','seed','q','bag']); he=tuple(z['he_'+k] for k in ['X','y','seed','q','bag'])
    else:
        tr=load(EXP/'M1373_train.jsonl'); print('train',tr[0].shape,round(time.time()-t0,1),flush=True)
        va=load(EXP/'M1373_validation.jsonl'); print('val',va[0].shape,round(time.time()-t0,1),flush=True)
        he=load(EXP/'M1373_heldout.jsonl'); print('held',he[0].shape,round(time.time()-t0,1),flush=True)
        np.savez_compressed(CACHE,tr_X=tr[0],tr_y=tr[1],tr_seed=tr[2],tr_q=tr[3],tr_bag=tr[4],
            va_X=va[0],va_y=va[1],va_seed=va[2],va_q=va[3],va_bag=va[4],
            he_X=he[0],he_y=he[1],he_seed=he[2],he_q=he[3],he_bag=he[4])
    Xtr,ytr,_,qtr,_=tr; Xva,yva,_,qva,_=va; Xhe,yhe,_,qhe,_=he
    print('baseline val',B.met(qva,yva),'held',B.met(qhe,yhe))
    for name,h,seed in [('linear',0,31),('mlp32',32,32)]:
        mu=Xtr.mean(0); sd=Xtr.std(0)+1e-6; Xs=torch.tensor(np.clip((Xtr-mu)/sd,-6,6)); yt=torch.tensor(ytr); qlog=torch.tensor(np.log(np.clip(qtr,1e-8,1)))
        torch.manual_seed(seed); torch.set_num_threads(4)
        model=B.ResidNet(Xtr.shape[1],h) if h else nn.Linear(Xtr.shape[1],3)
        if not h: nn.init.zeros_(model.weight); nn.init.zeros_(model.bias)
        opt=torch.optim.AdamW(model.parameters(),lr=1e-3,weight_decay=1e-3)
        for ep in range(24):
            model.train(); perm=torch.randperm(len(Xs))
            for i in range(0,len(Xs),256):
                idx=perm[i:i+256]; loss=nn.functional.cross_entropy(qlog[idx]+model(Xs[idx]),yt[idx])
                opt.zero_grad(); loss.backward(); opt.step()
        model.eval()
        def pred(X,q):
            with torch.no_grad():
                xx=np.clip((X-mu)/sd,-6,6)
                return torch.softmax(torch.tensor(np.log(np.clip(q,1e-8,1)))+model(torch.tensor(xx)),dim=1).numpy().astype(np.float64)
        pv=pred(Xva,qva); ph=pred(Xhe,qhe)
        print(name,'val',B.met(pv,yva),'held',B.met(ph,yhe),flush=True)
        if name=='mlp32':
            torch.save({'state_dict':model.state_dict(),'mu':mu.tolist(),'sd':sd.tolist(),'feat_dim':int(Xtr.shape[1]),'seed':seed,'epochs':24,'train_rows':int(len(Xtr))},MODEL_OUT)
    print('done',round(time.time()-t0,1),flush=True)
if __name__=='__main__': main()
