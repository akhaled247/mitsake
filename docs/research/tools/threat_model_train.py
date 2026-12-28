import json, math, random, statistics, sys, time
from pathlib import Path
import numpy as np, torch
from torch import nn

ROOT = Path(__file__).resolve().parents[3]
TEMP = Path(r"C:\Users\abdul\AppData\Local\Temp\opencode")
sys.path[:0] = [str(ROOT / "mitsake"), str(ROOT / "mitsake" / "scripts"), str(ROOT / "training")]
import m1243_spatial_value as base
from scrabble_engine.evaluate import leave_value, remaining_letters
from scrabble_engine.lexicon import Lexicon, default_lexicon_path
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.native_bridge import (
    _ensure_trie, native_rank_search_candidates, native_max_play_score_batch, native_prove_endgame_outcome_bounded,
)
from scrabble_engine.tiles import Tile

EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
PREMIUMS = base.PREMIUMS_FLAT
VALUES = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", [1,3,3,2,1,4,2,4,1,8,5,1,3,1,1,3,10,1,1,1,1,4,4,8,4,10]))

def geometry(board):
    empties = board.count('.')
    anchors = 0; empty_tw = 0; empty_dw = 0
    for r in range(15):
        rb = r * 15
        for c in range(15):
            i = rb+c
            if board[i] != '.':
                continue
            if PREMIUMS[i] == 4: empty_tw += 1
            elif PREMIUMS[i] == 3: empty_dw += 1
            if ((r>0 and board[i-15]!='.') or (r<14 and board[i+15]!='.') or
                (c>0 and board[i-1]!='.') or (c<14 and board[i+1]!='.')):
                anchors += 1
    occ_rows = sum(any(board[r*15+c] != '.' for c in range(15)) for r in range(15))
    occ_cols = sum(any(board[r*15+c] != '.' for r in range(15)) for c in range(15))
    return empties, anchors, empty_tw, empty_dw, occ_rows, occ_cols

def board_str(board_obj):
    return "".join("." if t is None else t.token() for row in board_obj.grid for t in row)

def placements(move):
    if move.kind != 'play': return []
    return [(int(p.row), int(p.col), str(p.letter).upper(), bool(p.is_blank)) for p in move.placements]

def features(view, move, lex):
    board = board_str(view.board)
    e0,a0,tw0,dw0,orr0,orc0 = geometry(board)
    b = list(board)
    ps = placements(move)
    for r,c,letter,is_bl in ps:
        b[r*15+c] = letter if not is_bl else letter.lower()
    ba = "".join(b)
    e1,a1,tw1,dw1,orr1,orc1 = geometry(ba)
    leave = remaining_letters(view.rack, move.placements)
    lv = float(leave_value(leave, lexicon_name=lex.name)) if leave else 0.0
    face = sum(0 if ch=='?' else VALUES.get(ch,0) for ch in leave)
    blanks = leave.count('?'); sct = leave.count('S'); vowels = sum(ch in 'AEIOU' for ch in leave); distinct = len(set(leave))
    bag = int(view.bag_count); total_unseen = sum(view.unseen.values())
    unseen_hi = sum(int(v) for k,v in view.unseen.items() if k in 'JQXZ') / max(1,total_unseen)
    unseen_bl = int(view.unseen.get('?',0)) / max(1,total_unseen)
    margin = float(view.scores[view.player] - view.scores[1-view.player]) / 200.0
    score = float(getattr(move, 'score', 0))
    nplaced = len(ps)
    # new tiles adjacent to empty TW/DW squares
    placed_set = {(r,c) for r,c,_,_ in ps}
    tw_adj = 0; dw_adj = 0
    for r,c,_,_ in ps:
        for dr,dc in ((1,0),(-1,0),(0,1),(0,-1)):
            nr,nc = r+dr,c+dc
            if 0<=nr<15 and 0<=nc<15:
                i = nr*15+nc
                if PREMIUMS[i] == 4 and ba[i] == '.': tw_adj += 1
                elif PREMIUMS[i] == 3 and ba[i] == '.': dw_adj += 1
    state = [
        bag/100.0, margin, float(bag<=14), float(bag<=6), float(bag==0),
        e0/225.0, a0/50.0, tw0/8.0, dw0/16.0, orr0/15.0, orc0/15.0,
        total_unseen/100.0, unseen_hi, unseen_bl,
    ]
    act = [
        score/25.0, lv/25.0, face/40.0, blanks/2.0, sct/2.0, vowels/7.0, distinct/7.0,
        len(leave)/7.0, nplaced/7.0, float(nplaced==7), len(str(move.main_word))/15.0,
        len(move.words)/6.0, int(move.row)/14.0, int(move.col)/14.0,
        e1/225.0, a1/50.0, tw1/8.0, dw1/16.0, orr1/15.0, orc1/15.0,
        (a1-a0)/50.0, (tw1-tw0)/8.0, (dw1-dw0)/16.0, (e1-e0)/225.0,
        tw_adj/4.0, dw_adj/4.0,
        score/25.0*bag/100.0, lv/25.0*bag/100.0, score/25.0*margin,
        (tw1-tw0)/8.0*bag/100.0, (dw1-dw0)/16.0*bag/100.0,
    ]
    return state + act

def sample_racks(view, seed, n):
    pool = [tok for tok,c in view.unseen.items() for _ in range(int(c))]
    rng = random.Random(seed)
    racks = []
    for _ in range(n):
        toks = rng.sample(pool, int(view.opponent_rack_size))
        racks.append([Tile('?', True) if t=='?' else Tile(t.upper(), False) for t in toks])
    return racks

def load_states(lex, max_states=420):
    states = []
    for label in ['M1474','M1475','M1476']:
        with (EXP/f'{label}_main_control_turns.jsonl').open(encoding='utf-8-sig') as f:
            for line in f:
                r = json.loads(line)
                if r.get('event_type')!='completed_decision' or r.get('agent_id')!='search': continue
                if r.get('public_view_before') and 7 <= int(r.get('bag_count_before',0)) <= 60:
                    states.append((label, int(r['seed']), int(r['game_index']), int(r['turn_index']), r['public_view_before']))
    states.sort(key=lambda x:(x[0],x[1],x[2],x[3]))
    if len(states) > max_states:
        # deterministic spread sample
        step = len(states)/max_states
        states = [states[int(i*step)] for i in range(max_states)]
    return states

def main():
    t0 = time.perf_counter()
    lex = Lexicon(default_lexicon_path().read_text(encoding='utf-8').splitlines(), name='NWL23', path=default_lexicon_path())
    _ensure_trie(lex)
    states = load_states(lex)
    print(json.dumps({'states': len(states)}), flush=True)
    X = []; y = []; groups = []; meta = []
    for si, (label, seed, gi, ti, pv) in enumerate(states):
        view = deserialize_view(pv, lex)
        moves = list(native_rank_search_candidates(view, candidates=6, candidate_pool='equity'))
        if len(moves) < 2:
            continue
        racks = sample_racks(view, 960000000 + si, 24)
        for mv in moves:
            after = view.board.copy()
            for p in mv.placements:
                after.place(p.row, p.col, Tile(p.letter, p.is_blank))
            replies = native_max_play_score_batch(after, racks, lex)
            label_val = sum(int(x.max_score) for x in replies) / len(replies)
            X.append(features(view, mv, lex)); y.append(label_val)
        groups.append(si + 0.0); meta.append((label, seed, gi, ti))
        if (si + 1) % 25 == 0:
            print(json.dumps({'built_states': si+1, 'rows': len(X), 'elapsed_s': round(time.perf_counter()-t0,1)}), flush=True)
    X = np.asarray(X, dtype=np.float32); y = np.asarray(y, dtype=np.float32)
    idxs = []
    for gi in range(len(meta)):
        n = len(X)//len(meta)
        idxs.append((gi*n, (gi+1)*n))
    # validation every 5th group
    val_mask = np.zeros(len(y), dtype=bool)
    for gi in range(len(meta)):
        if gi % 5 == 4:
            a,b = idxs[gi]; val_mask[a:b] = True
    tr_mask = ~val_mask
    np.savez_compressed(TEMP/'threat_model_dataset.npz', X=X, y=y, val_mask=val_mask, meta=np.array(meta, dtype=object))
    print(json.dumps({'rows': len(X), 'train': int(tr_mask.sum()), 'val': int(val_mask.sum()), 'elapsed_s': round(time.perf_counter()-t0,1)}), flush=True)
    mu = X[tr_mask].mean(0); sd = X[tr_mask].std(0) + 1e-6
    Xtr = torch.tensor(np.clip((X[tr_mask]-mu)/sd, -6, 6)); ytr = torch.tensor(y[tr_mask])
    Xva = torch.tensor(np.clip((X[val_mask]-mu)/sd, -6, 6)); yva = y[val_mask]
    class Resid(nn.Module):
        def __init__(self, d, h=32):
            super().__init__(); self.net = nn.Sequential(nn.Linear(d,h), nn.GELU(), nn.Linear(h,1))
        def forward(self,x): return self.net(x).squeeze(-1)
    models = {}
    for name, h, seed in [('linear', 0, 71), ('mlp32', 32, 72)]:
        torch.manual_seed(seed); torch.set_num_threads(4)
        model = nn.Linear(X.shape[1], 1) if h==0 else Resid(X.shape[1], h)
        opt = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
        for ep in range(120):
            model.train()
            perm = torch.randperm(len(Xtr))
            for k in range(0, len(perm), 128):
                idx = perm[k:k+128]
                loss = nn.functional.mse_loss(model(Xtr[idx]).squeeze(-1), ytr[idx])
                opt.zero_grad(); loss.backward(); opt.step()
        model.eval()
        def pred(Xm):
            with torch.no_grad(): return model(Xm).squeeze(-1).numpy()
        pv = pred(Xva)
        rmse = float(np.sqrt(np.mean((pv-yva)**2)))
        baseline_rmse = float(np.sqrt(np.mean((yva-yva.mean())**2)))
        # pairwise ranking accuracy within validation groups
        ok = tot = 0; gi = 0
        for g in range(len(meta)):
            if g % 5 != 4: continue
            n = len(y)//len(meta); a=g*n; b=a+n
            if b > len(y): break
            for i in range(a,b):
                for j in range(i+1,b):
                    if abs(y[i]-y[j]) > 1e-6:
                        tot += 1; ok += int((pv[i-a] > pv[j-a]) == (y[i] > y[j]))
        print(json.dumps({'model': name, 'val_rmse': rmse, 'baseline_rmse': baseline_rmse, 'pairwise_acc': ok/tot if tot else None, 'pairs': tot}), flush=True)
        path = TEMP/f'threat_model_{name}.pt'
        torch.save({'state_dict': model.state_dict(), 'mu': mu.tolist(), 'sd': sd.tolist(), 'feat_dim': int(X.shape[1]), 'hidden': h, 'model': name}, path)
        models[name] = {'rmse': rmse, 'baseline_rmse': baseline_rmse, 'pairwise_acc': ok/tot if tot else None}
    (TEMP/'threat_model_train.json').write_text(json.dumps({'rows': len(X), 'states': len(meta), 'models': models, 'elapsed_s': round(time.perf_counter()-t0,1)}, indent=2), encoding='utf-8')
    print('done', round(time.perf_counter()-t0,1), flush=True)

if __name__ == '__main__':
    main()
