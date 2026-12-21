"""Fit the fixed M1122 32x32 two-head CPU leaf evaluator on aligned racks."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from m1122_leaf_model import FEATURE_VERSION, features, infer, load_games

def rows(path, split=None, m1119=False):
    result=[]; seen=set()
    for header,g,r in load_games(path,split):
        if m1119 and (header.get("experiment")!="M1119" or r.get("split")!="train"):
            continue
        result.append(r)
        seen.add(g["seed"])
    return result,seen

def read_dataset(paths, split=None, m1119=False):
    all_rows=[]; game_seeds=set()
    for p in paths:
        rs,seeds=rows(p,split,m1119); all_rows.extend(rs)
        if game_seeds & seeds: raise ValueError("game seed overlap across sources")
        game_seeds |= seeds
    return all_rows

def evaluate(model, rs):
    preds=[]; probs=[]; ys=[]; labels=[]
    for r in rs:
        v,p=infer(model,features(r)); preds.append(v); probs.append(p)
        ys.append(float(r["residual"])); labels.append({-1:0,0:1,1:2}[int(r["wdl"])])
    p=np.asarray(probs); y=np.asarray(ys); pred=np.asarray(preds); lab=np.asarray(labels)
    return {"n":len(rs),"residual_mae":float(np.mean(np.abs(pred-y)),),
        "residual_rmse":float(np.sqrt(np.mean((pred-y)**2))),
        "wdl_accuracy":float(np.mean(np.argmax(p,axis=1)==lab)),
        "wdl_logloss":float(-np.log(np.clip(p[np.arange(len(lab)),lab],1e-8,1)).mean()),
        "wdl_class_counts":np.bincount(lab,minlength=3).tolist()}

def fit(train, epochs, seed):
    rng=np.random.default_rng(seed)
    x=np.stack([features(r) for r in train]); residual=np.asarray([r["residual"] for r in train],np.float32)
    labels=np.asarray([{ -1:0,0:1,1:2}[int(r["wdl"])] for r in train])
    mean=x.mean(0); scale=x.std(0); scale[scale<1e-5]=1
    x=(x-mean)/scale
    n,d=x.shape; h=32
    params={"w1":rng.normal(0,np.sqrt(2/d),(h,d)).astype(np.float32),"b1":np.zeros(h,np.float32),
            "w2":rng.normal(0,np.sqrt(2/h),(h,h)).astype(np.float32),"b2":np.zeros(h,np.float32),
            "w3":rng.normal(0,np.sqrt(1/h),(4,h)).astype(np.float32),"b3":np.zeros(4,np.float32)}
    adam_m={k:np.zeros_like(v) for k,v in params.items()}; adam_v={k:np.zeros_like(v) for k,v in params.items()}
    step=0; batch=512
    for epoch in range(epochs):
        order=rng.permutation(n)
        for start in range(0,n,batch):
            ids=order[start:start+batch]; xb=x[ids]; b=len(ids)
            z1=xb@params["w1"].T+params["b1"]; a1=np.maximum(0,z1)
            z2=a1@params["w2"].T+params["b2"]; a2=np.maximum(0,z2)
            y=a2@params["w3"].T+params["b3"]
            err=y[:,0]-residual[ids]; delta=np.clip(err,-20,20)*(2/b)
            dlog=np.exp(y[:,1:]-y[:,1:].max(axis=1,keepdims=True)); dlog/=dlog.sum(1,keepdims=True)
            dlog[np.arange(b),labels[ids]]-=1; dlog*=0.35/b
            dy=np.concatenate((delta[:,None],dlog),axis=1)
            grads={}; grads["w3"]=dy.T@a2; grads["b3"]=dy.sum(0)
            da2=dy@params["w3"]; dz2=da2*(z2>0)
            grads["w2"]=dz2.T@a1; grads["b2"]=dz2.sum(0)
            da1=dz2@params["w2"]; dz1=da1*(z1>0)
            grads["w1"]=dz1.T@xb; grads["b1"]=dz1.sum(0)
            step+=1
            for k in params:
                adam_m[k]=.9*adam_m[k]+.1*grads[k]; adam_v[k]=.999*adam_v[k]+.001*grads[k]**2
                mh=adam_m[k]/(1-.9**step); vh=adam_v[k]/(1-.999**step)
                params[k]-=.001*mh/(np.sqrt(vh)+1e-8)
        print(f"epoch {epoch+1}/{epochs}",flush=True)
    return {"feature_version":FEATURE_VERSION,"hidden":[32,32],"mean":mean.tolist(),"scale":scale.tolist(),
            **{k:v.tolist() for k,v in params.items()},"wdl_order":["loss","draw","win"],
            "leaf_value":"0.75*(margin+residual)+0.25*100*(pwin-ploss)","seed":seed}

def main():
    p=argparse.ArgumentParser();p.add_argument("--train",type=Path,required=True)
    p.add_argument("--validation",type=Path,required=True);p.add_argument("--model",type=Path,required=True)
    p.add_argument("--result",type=Path,required=True);p.add_argument("--epochs",type=int,default=12)
    p.add_argument("--seed",type=int,default=112200001);a=p.parse_args()
    print("loading fresh post-refill training rows only",flush=True)
    train=read_dataset([a.train],"train")
    if not train or any("rack" not in r for r in train):
        raise ValueError("training rows missing post-refill rack schema")
    print(f"loaded {len(train)} training positions; loading fresh validation",flush=True)
    val=read_dataset([a.validation],"validation")
    if not val or any("rack" not in r for r in val):
        raise ValueError("validation rows missing post-refill rack schema")
    train_seeds={r["game_seed"] for r in train}; val_seeds={r["game_seed"] for r in val}
    if train_seeds & val_seeds: raise ValueError("train/validation game seed overlap")
    print(f"loaded {len(val)} validation positions; fitting",flush=True)
    model=fit(train,a.epochs,a.seed)
    train_res=np.asarray([float(r["residual"]) for r in train])
    train_labels=np.asarray([{ -1:0,0:1,1:2}[int(r["wdl"])] for r in train])
    class_prior=(np.bincount(train_labels,minlength=3)+1)/(len(train_labels)+3)
    result={"experiment":"M1122","status":"model_frozen_validation_complete",
        "feature_version":FEATURE_VERSION,"architecture":[1301,32,32,4],"epochs":a.epochs,
        "training_rows":len(train),"training_games":len(train_seeds),
        "validation_rows":len(val),"validation_games":len(val_seeds),
        "validation_model":evaluate(model,val),
        "validation_baseline":{"residual_constant":float(train_res.mean()),
            "residual_mae":float(np.mean(np.abs(np.asarray([r["residual"] for r in val])-train_res.mean()))),
            "wdl_class_prior":class_prior.tolist(),
            "wdl_logloss":float(-np.log(np.clip(class_prior[[{ -1:0,0:1,1:2}[int(r["wdl"])] for r in val]],1e-8,1)).mean())},
        "source_sha256":{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [a.train,a.validation]},
        "split_policy":"fresh M1122 train and validation game blocks, disjoint by seed; heldout unopened"}
    model_bytes=json.dumps(model,separators=(",",":"),allow_nan=False).encode()
    result["model_sha256"]=hashlib.sha256(model_bytes).hexdigest()
    for path,obj in ((a.model,model),(a.result,result)):
        with path.open("x",encoding="utf-8",newline="\n") as f: json.dump(obj,f,separators=(",",":"),allow_nan=False);f.write("\n")
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()
