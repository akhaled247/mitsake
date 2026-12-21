"""M1121 public-state features and allocation-free inference reference."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np

LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ?"
FEATURE_VERSION = "m1122-board-letter-rack-phase-v1"
def features(row):
    raw=row["board"]
    if len(raw)!=225: raise ValueError("expected 225 board cells")
    # Letter-conditioned row/column histograms preserve spatial letter identity
    # with a sparse CPU feature map; blank identity has its own plane.
    cells=np.frombuffer(raw.encode("ascii"),dtype=np.uint8).reshape(15,15)
    is_blank=(cells>=97)&(cells<=122)
    upper=np.where(is_blank,cells-32,cells)
    letter_index=np.where((upper>=65)&(upper<=90),upper-65,26)
    valid=(upper>=65)&(upper<=90)
    occ=(cells!=46).astype(np.float32).ravel()
    blank=is_blank.astype(np.float32).ravel()
    out=[*occ,*blank]
    row_bins=(np.arange(15,dtype=np.int32)[:,None]*27+letter_index)[valid]
    col_bins=(np.arange(15,dtype=np.int32)[None,:]*27+letter_index)[valid]
    row_hist=np.bincount(row_bins,minlength=405).reshape(15,27)
    col_hist=np.bincount(col_bins,minlength=405).reshape(15,27)
    out.extend((row_hist.T.astype(np.float32)/15).ravel().tolist())
    out.extend((col_hist.T.astype(np.float32)/15).ravel().tolist())
    rack=[str(t).upper() for t in row["rack"]]
    if len(rack) > 7: raise ValueError("actor rack exceeds seven tiles")
    out.extend(rack.count(t)/7 for t in LETTERS)
    actor=int(row["actor"]); scores=row["scores"]
    out.extend((len(rack)/7, sum(t in "AEIOU" for t in rack)/7,
        sum(t in "BCDFGHJKLMNPQRSTVWXYZ" for t in rack)/7,
        rack.count("?")/2, rack.count("S")/2,
        (scores[actor]-scores[1-actor])/500, scores[actor]/500,
        scores[1-actor]/500, float(row["bag"])/100,
        float(occ.sum())/225, float(row.get("ply",0))/40,
        float(row.get("kind")=="play"),float(row.get("kind")=="exchange"),
        float(row.get("kind")=="pass")))
    return np.asarray(out,dtype=np.float32)

def infer(model,x):
    mean=np.asarray(model["mean"],dtype=np.float32); scale=np.asarray(model["scale"],dtype=np.float32)
    w1=np.asarray(model["w1"],dtype=np.float32); b1=np.asarray(model["b1"],dtype=np.float32)
    w2=np.asarray(model["w2"],dtype=np.float32); b2=np.asarray(model["b2"],dtype=np.float32)
    w3=np.asarray(model["w3"],dtype=np.float32); b3=np.asarray(model["b3"],dtype=np.float32)
    z=(x-mean)/scale
    h1=np.maximum(0,z@w1.T+b1)
    h2=np.maximum(0,h1@w2.T+b2)
    y=h2@w3.T+b3
    logits=y[1:]-np.max(y[1:]); p=np.exp(logits); p/=p.sum()
    return float(y[0]),p

def load_games(path, required_split=None):
    with Path(path).open(encoding="utf-8") as f:
        header=json.loads(next(f))["header"]
        for line in f:
            if not line.strip(): continue
            g=json.loads(line)
            split=g.get("split",g["rows"][0].get("split"))
            if required_split is not None and split!=required_split: continue
            for row in g["rows"]:
                if "wdl" not in row:
                    margin=row["scores"][row["actor"]]-row["scores"][1-row["actor"]]+row["residual"]
                    row["wdl"]=1 if margin>0 else (0 if margin==0 else -1)
                row["split"]=split
                yield header,g,row
