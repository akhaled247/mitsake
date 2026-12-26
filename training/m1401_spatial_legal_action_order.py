from __future__ import annotations

import argparse, hashlib, json, random, statistics, time
from collections import defaultdict
from pathlib import Path
import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "training"))
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_exchanges, pass_move
from scrabble_engine.native_bridge import native_list_plays, native_topk_static_equity
from scrabble_engine.board import PREMIUMS
import m1243_spatial_value as base
from m1373_spatial_outcome import OutcomeSpatialValueNet

EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
MODEL = EXP / "M1373_models/candidate.pt"
PREREG = EXP / "M1401_spatial_legal_action_order_preregistration.md"
OUTPUT = EXP / "M1401_spatial_legal_action_order_results.json"
START, GAMES, BOOT = 14020001, 120, 14020123
XOR = 0x4D31313231

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()

def key(move): return move.placement_key()

def freeze():
    import scrabble_native
    files=[Path(__file__).resolve(),PREREG,MODEL,ROOT/'training/m1373_spatial_outcome.py',ROOT/'training/m1243_spatial_value.py',ROOT/'mitsake/scrabble_native/src/lib.rs',default_lexicon_path(),Path(scrabble_native.__file__).resolve()]
    return {str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p):sha(p) for p in files}

def collect(seed, lexicon):
    style=(seed-START)%3; rng=random.Random(seed^XOR)
    game=Game.new(lexicon,seed=seed,endgame_mode='wespa_double')
    owners=np.zeros(225,dtype=np.int8); pending=[None,None]; rows=[]; ply=0
    while not game.over and ply<180:
        actor=game.turn; view=game.public_view(actor)
        ranked=native_topk_static_equity(view.board,view.rack,lexicon,k=8)
        pool=ranked[:min((2,4,8)[style],len(ranked))]
        if pool:
            if style==0: move=pool[0][1]
            else: move=rng.choices([m for _,m in pool],weights=[1/(i+1)**(0.65+0.25*style) for i in range(len(pool))],k=1)[0]
        else:
            ex=generate_exchanges(view.rack,view.bag_count); move=ex[rng.randrange(len(ex))] if ex else pass_move()
        before=''.join('.' if t is None else t.token() for row in game.board.grid for t in row)
        if pending[actor] is not None and move.kind=='play':
            legal=native_list_plays(view.board,view.rack,lexicon)
            rows.append((seed,pending[actor],key(move),[key(m) for m in legal],[key(m) for _,m in native_topk_static_equity(view.board,view.rack,lexicon,k=8)]))
        game.apply(move)
        after=''.join('.' if t is None else t.token() for row in game.board.grid for t in row)
        new=base.added_squares(before,after); owners[new.astype(bool)]=actor+1
        pending[actor]=None
        if not game.over and move.kind=='play':
            board=after; rack=[t.token() for t in game.racks[actor]]
            owner=np.where(owners==actor+1,1,np.where(owners==(1-actor)+1,2,0)).astype(np.int64)
            rc,uc=base._rack_and_unseen(board,rack); chars=[x.upper() for x in rack]
            pending[actor]={
                'tile':base._board_ids(board),'owner':owner,'premium':base.PREMIUMS_FLAT.copy(),
                'tile_counts':np.stack((rc,uc),axis=1),
                'globals':np.asarray([(game.scores[actor]-game.scores[1-actor])/500,game.scores[actor]/500,game.scores[1-actor]/500,len(game.bag)/100,board.count('.')/225,ply/180,len(chars)/7,sum(x in 'AEIOU' for x in chars)/7,chars.count('S')/2,chars.count('?')/2,1,0,0],dtype=np.float32),
                'next_opp':np.zeros(225,dtype=np.float32),'next_self':np.zeros(225,dtype=np.float32)}
        ply+=1
    if not game.over: raise RuntimeError(f'game {seed} exceeded 180 plies')
    return rows

def main():
    global START, GAMES, BOOT, OUTPUT
    parser=argparse.ArgumentParser(); parser.add_argument('--smoke',action='store_true'); args=parser.parse_args()
    if args.smoke:
        START,GAMES,BOOT=14019001,3,14019023
        OUTPUT=EXP/'M1401_smoke_results.json'
    if OUTPUT.exists(): raise SystemExit('refusing to overwrite M1401 results')
    torch.set_num_threads(1); start=time.perf_counter()
    frozen=freeze(); model=OutcomeSpatialValueNet().cpu().eval()
    model.load_state_dict(torch.load(MODEL,map_location='cpu',weights_only=True)['state_dict'])
    lex=get_cached_lexicon(str(default_lexicon_path())); records=[]
    for seed in range(START,START+GAMES): records.extend(collect(seed,lex))
    data=base._stack([r[1] for r in records]); batch=base._torch_batch(data,np.arange(len(records)))
    with torch.inference_mode(): scores=1/(1+np.exp(-np.clip(model(batch)[4].numpy(),-40,40)))
    per=defaultdict(lambda:{'head_rr':[],'static_rr':[],'head_top8':[],'static_top8':[]})
    for i,(seed,_,actual,legal,static) in enumerate(records):
        # Score a move by expected number of its new squares recovered by the frozen spatial head.
        rank=sorted(enumerate(legal),key=lambda z:(-float(scores[i,[r*15+c for r,c,_,_ in z[1]]].sum()),z[0]))
        head_keys=[k for _,k in rank]
        hr=head_keys.index(actual)+1
        sr=static.index(actual)+1 if actual in static else len(static)+1
        per[seed]['head_rr'].append(1/hr); per[seed]['static_rr'].append(1/sr)
        per[seed]['head_top8'].append(float(hr<=8)); per[seed]['static_top8'].append(float(sr<=8))
    games=[{'seed':s,**{k:statistics.fmean(v) for k,v in d.items()},'transitions':len(d['head_rr'])} for s,d in sorted(per.items())]
    rng=random.Random(BOOT)
    def ci(key,delta=False):
        vals=[g[key[0]]-g[key[1]] for g in games] if delta else [g[key] for g in games]
        draws=sorted(statistics.fmean(vals[rng.randrange(len(vals))] for _ in vals) for _ in range(20000))
        return {'mean':statistics.fmean(vals),'ci95':[draws[499],draws[19499]]}
    metrics={'head_mrr':ci('head_rr'),'static_mrr':ci('static_rr'),'mrr_delta':ci(('head_rr','static_rr'),True),'head_top8':ci('head_top8'),'static_top8':ci('static_top8'),'top8_delta':ci(('head_top8','static_top8'),True)}
    out={'experiment':'M1401','status':'SMOKE' if args.smoke else 'SCREEN_COMPLETE','seed_start':START,'games':GAMES,'games_with_transitions':len(games),'transitions':sum(g['transitions'] for g in games),'model_sha256':sha(MODEL),'source_hashes':frozen,'mean_seconds_per_game':(time.perf_counter()-start)/GAMES,'metrics':metrics,'outcomes_or_hidden_tiles_used':False,'rows_or_actions_persisted':False,'per_game':games}
    out['advance']=False if args.smoke else metrics['mrr_delta']['ci95'][0]>0 and metrics['top8_delta']['ci95'][0]>=-0.02
    OUTPUT.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:out[k] for k in ('status','games_with_transitions','transitions','mean_seconds_per_game','metrics','advance')},indent=2))

if __name__=='__main__': main()
