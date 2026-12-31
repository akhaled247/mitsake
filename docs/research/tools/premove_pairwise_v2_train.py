import argparse, json, math, random, statistics, sys, time
from functools import lru_cache
from pathlib import Path
import numpy as np, torch
from torch import nn

ROOT = Path(__file__).resolve().parents[3]
TEMP = Path(r"C:\Users\abdul\AppData\Local\Temp\opencode")
sys.path[:0] = [str(ROOT / "mitsake"), str(ROOT / "mitsake" / "scripts"), str(ROOT / "training")]
import m1243_spatial_value as base
import m1381_empirical_wdl_objective as m1381
from scrabble_engine.evaluate import leave_value
from scrabble_engine.lexicon import Lexicon, default_lexicon_path
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.native_bridge import _ensure_trie, native_rank_search_candidates, native_topk_static_equity

EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
VALUES = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", [1,3,3,2,1,4,2,4,1,8,5,1,3,1,1,3,10,1,1,1,1,4,4,8,4,10]))
PREMIUMS = base.PREMIUMS_FLAT

@lru_cache(maxsize=300000)
def klv_cached(key):
    try:
        return float(leave_value(list(key), lexicon_name="nwl23"))
    except Exception:
        return -99.0

def board_str(view):
    return "".join("." if t is None else t.token() for row in view.board.grid for t in row)

def count_geometry(board):
    empties = board.count('.')
    anchors = 0; empty_tw = 0; empty_dw = 0
    for r in range(15):
        rb = r * 15
        for c in range(15):
            i = rb + c
            if board[i] != '.':
                continue
            if PREMIUMS[i] == 4: empty_tw += 1
            elif PREMIUMS[i] == 3: empty_dw += 1
            if ((r > 0 and board[i-15] != '.') or (r < 14 and board[i+15] != '.') or
                (c > 0 and board[i-1] != '.') or (c < 14 and board[i+1] != '.')):
                anchors += 1
    occ_rows = sum(any(board[r*15+c] != '.' for c in range(15)) for r in range(15))
    occ_cols = sum(any(board[r*15+c] != '.' for r in range(15)) for c in range(15))
    return empties, anchors, empty_tw, empty_dw, occ_rows, occ_cols

def move_placements(move):
    if move.kind != 'play': return []
    return [(int(p.row), int(p.col), str(p.letter).upper(), bool(p.is_blank)) for p in move.placements]

def leave_tokens(view, move):
    rack = [t.token().upper() for t in view.rack]
    for _, _, letter, is_blank in move_placements(move):
        tok = '?' if is_blank else letter
        try:
            rack.remove(tok)
        except ValueError:
            pass
    return rack

FEATURE_NAMES = None

def base_features(view, move):
    """Return candidate feature vector (state + action + interactions)."""
    board = board_str(view)
    e0, a0, tw0, dw0, orr0, orc0 = count_geometry(board)
    b = list(board)
    for r, c, letter, is_bl in move_placements(move):
        b[r*15+c] = letter if not is_bl else letter.lower()
    ba = "".join(b)
    e1, a1, tw1, dw1, orr1, orc1 = count_geometry(ba)
    leave = leave_tokens(view, move)
    lk = klv_cached(''.join(sorted(leave)))
    face = sum(0 if ch == '?' else VALUES.get(ch, 0) for ch in leave)
    blanks = leave.count('?'); sct = leave.count('S'); vowels = sum(ch in 'AEIOU' for ch in leave)
    distinct = len(set(leave))
    placements = move_placements(move)
    nplaced = len(placements)
    bag_i = int(view.bag_count)
    bag = bag_i / 100.0
    margin_raw = float(view.scores[view.player] - view.scores[1-view.player])
    margin = margin_raw / 500.0
    score_raw = float(getattr(move, 'score', 0))
    score = score_raw / 20.0
    leavev = lk / 20.0
    equity = (score_raw + lk) / 25.0
    bingo = float(nplaced == 7)
    # board impact signs: positive = opened; negative = closed
    d_anchors = (a1 - a0) / 50.0
    d_tw = (tw1 - tw0) / 8.0
    d_dw = (dw1 - dw0) /16.0
    d_empty = (e1 - e0) / 225.0
    # main word geometry and coverage
    main_len = len(str(move.main_word)) / 15.0
    nwords = len(move.words) / 6.0
    centers = sum(1 for r, c, _, _ in placements if 2 <= r <= 12 and 2 <= c <= 12) / 7.0
    r_raw = int(move.row); c_raw = int(move.col)
    rowf = max(0.0, 1.0 - abs(r_raw - 7.0) / 7.0)
    colf = max(0.0, 1.0 - abs(c_raw - 7.0) / 7.0)
    state = [
        margin, margin * margin, bag, bag_i / 14.0,
        float(bag_i == 0), float(bag_i <= 4), float(bag_i <= 6), float(bag_i <= 10), float(bag_i <= 14),
        e0 / 225.0, a0 / 50.0, tw0 / 8.0, dw0 / 16.0, orr0 / 15.0, orc0 / 15.0,
    ]
    act = [
        score, score_raw / 50.0, score * score, leavev, lk / 50.0, equity,
        face / 40.0, blanks / 2.0, sct / 2.0, vowels / 7.0, distinct / 7.0,
        len(leave) / 7.0, nplaced / 7.0, bingo, main_len, nwords, centers, rowf, colf,
        e1 / 225.0, a1 / 50.0, tw1 / 8.0, dw1 / 16.0,
        d_anchors, d_tw, d_dw, d_empty, orr1 / 15.0, orc1 / 15.0,
        score * bag, score * margin, leavev * bag, leavev * margin,
        d_anchors * bag, d_tw * bag, d_dw * bag, bingo * bag,
        score * float(bag_i <= 6), leavev * float(bag_i <= 6),
        score_raw * float(margin_raw < 0) / 50.0,
    ]
    return state + act

STATE_DIM = 15
# within-candidate-set contrastive features are appended for these action indices
# indices in the combined state+act base feature vector (state occupies 15 slots)
GROUP_INDEX = [15, 18, 20, 21, 28, 31, 38, 39, 40, 41, 44, 45, 46, 51]

def augment_group(mat):
    """mat: (n_candidates, d) -> append diff from max/mean on selected indices."""
    mat = np.asarray(mat, dtype=np.float32)
    n, d = mat.shape
    cols = []
    for idx in GROUP_INDEX:
        col = mat[:, idx]
        cols.append(col - col.max())
        cols.append(col - col.mean())
    return np.concatenate([mat, np.stack(cols, axis=1).astype(np.float32)], axis=1)

def load_states(lex, min_bag=1, max_bag=10):
    states = []
    for label in ['M1474', 'M1475', 'M1476']:
        with (EXP / f'{label}_main_control_turns.jsonl').open(encoding='utf-8-sig') as f:
            for line in f:
                r = json.loads(line)
                if r.get('event_type') != 'completed_decision' or r.get('agent_id') != 'search':
                    continue
                b = int(r.get('bag_count_before', 0))
                if min_bag <= b <= max_bag:
                    states.append((label, int(r['seed']), int(r['game_index']), int(r['turn_index']), r['public_view_before']))
    states.sort(key=lambda x: (x[0], x[1], x[2], x[3]))
    return states

class PairNet(nn.Module):
    def __init__(self, d, h=32):
        super().__init__()
        if h:
            self.net = nn.Sequential(nn.Linear(d, h), nn.GELU(), nn.Linear(h, 1))
        else:
            self.net = nn.Linear(d, 1)
    def forward(self, x):
        return self.net(x).squeeze(-1)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--train-worlds', type=int, default=8)
    ap.add_argument('--val-worlds', type=int, default=12)
    ap.add_argument('--cand-count', type=int, default=6)
    ap.add_argument('--min-bag', type=int, default=1)
    ap.add_argument('--max-bag', type=int, default=10)
    ap.add_argument('--epochs', type=int, default=120)
    ap.add_argument('--val-stride', type=int, default=6)
    ap.add_argument('--train-world-base', type=int, default=922500000)
    ap.add_argument('--val-world-base', type=int, default=922600000)
    ap.add_argument('--cache', type=Path, default=TEMP / 'premove_pairwise_v2_cache.npz')
    ap.add_argument('--model-out', type=Path, default=TEMP / 'premove_pairwise_v2_mlp32.pt')
    ap.add_argument('--out', type=Path, default=TEMP / 'premove_pairwise_v2_train.json')
    args = ap.parse_args()
    lex = Lexicon(default_lexicon_path().read_text(encoding='utf-8').splitlines(), name='NWL23', path=default_lexicon_path())
    m1381.LEXICON = lex; m1381.terminal.LEXICON = lex; m1381.terminal.native_topk_static_equity = native_topk_static_equity
    _ensure_trie(lex)
    t0 = time.perf_counter()
    if args.cache.exists():
        z = np.load(args.cache, allow_pickle=True)
        Xtr = z['Xtr']; ytr = z['ytr']; gtr = z['gtr']
        Xva = z['Xva']; yva = z['yva']; gva = z['gva']
        raw_meta = z['meta']
        meta = json.loads(raw_meta.item() if hasattr(raw_meta, 'item') else str(raw_meta))
    else:
        states = load_states(lex, args.min_bag, args.max_bag)
        print(json.dumps({'states_available': len(states)}), flush=True)
        groups = []  # (is_val, [features per candidate], [value per candidate], state_info)
        for si, (label, seed, gi, ti, pv) in enumerate(states):
            view = deserialize_view(pv, lex); actor = int(view.player)
            moves = list(native_rank_search_candidates(view, candidates=args.cand_count, candidate_pool='equity'))
            if len(moves) < 2:
                continue
            base_mat = np.asarray([base_features(view, mv) for mv in moves], dtype=np.float32)
            if not np.all(np.isfinite(base_mat)):
                print('nonfinite state', si, flush=True); continue
            feat_mat = augment_group(base_mat)
            is_val = (si % args.val_stride) == (args.val_stride - 1)
            W = args.val_worlds if is_val else args.train_worlds
            wbase = args.val_world_base if is_val else args.train_world_base
            vals = []
            for ci, mv in enumerate(moves):
                outs = []
                for wi in range(W):
                    wseed = wbase + si * W + wi
                    g = m1381.terminal.make_world(view, wseed)
                    g.apply(mv)
                    sc = m1381.terminal.finish(g, random.Random(wseed ^ 0x4D313438))
                    diff = int(sc[actor] - sc[1 - actor])
                    outs.append(1.0 if diff > 0 else 0.5 if diff == 0 else 0.0)
                vals.append(statistics.fmean(outs))
            groups.append((is_val, feat_mat, vals, {'source': label, 'seed': seed, 'game_index': gi, 'turn_index': ti, 'bag': int(view.bag_count)}))
            if (si + 1) % 25 == 0:
                print(json.dumps({'built': si + 1, 'kept': len(groups), 'elapsed_s': round(time.perf_counter() - t0, 1)}), flush=True)
        tr = [x for x in groups if not x[0] and len(set(x[2])) > 1]
        va = [x for x in groups if x[0] and len(set(x[2])) > 1]
        def pack(gs):
            X = np.concatenate([x[1] for x in gs], axis=0).astype(np.float32)
            y = np.asarray([v for x in gs for v in x[2]], dtype=np.float32)
            g = np.asarray([gi for gi, x in enumerate(gs) for _ in x[2]], dtype=np.int32)
            return X, y, g
        Xtr, ytr, gtr = pack(tr); Xva, yva, gva = pack(va)
        meta = {'states_available': len(states), 'states_kept': len(groups),
                'train_groups': len(tr), 'val_groups': len(va),
                'train_groups_usable': len(tr), 'val_groups_usable': len(va),
                'train_rows': int(len(Xtr)), 'val_rows': int(len(Xva)),
                'train_worlds': args.train_worlds, 'val_worlds': args.val_worlds,
                'cand_count': args.cand_count, 'min_bag': args.min_bag, 'max_bag': args.max_bag,
                'input_dim': int(Xtr.shape[1]), 'build_s': round(time.perf_counter() - t0, 1)}
        np.savez_compressed(args.cache, Xtr=Xtr, ytr=ytr, gtr=gtr, Xva=Xva, yva=yva, gva=gva, meta=json.dumps(meta))
    print(json.dumps(meta), flush=True)
    # Build pair lists from groups weighted by value difference
    def pairs(X, y, g):
        pi = []; pj = []; pw = []
        for gi in np.unique(g):
            idx = np.where(g == gi)[0]
            for a in range(len(idx)):
                for b in range(a + 1, len(idx)):
                    i, j = int(idx[a]), int(idx[b])
                    if y[i] > y[j]:
                        pi.append(i); pj.append(j); pw.append(float(y[i] - y[j]))
                    elif y[j] > y[i]:
                        pi.append(j); pj.append(i); pw.append(float(y[j] - y[i]))
        return np.asarray(pi, dtype=np.int64), np.asarray(pj, dtype=np.int64), np.asarray(pw, dtype=np.float32)
    pti, ptj, ptw = pairs(Xtr, ytr, gtr)
    print(json.dumps({'train_pairs': int(len(pti)), 'mean_pair_weight': float(ptw.mean()) if len(ptw) else None}), flush=True)
    mu = Xtr.mean(0); sd = Xtr.std(0) + 1e-6
    Xtr_s = torch.tensor(np.clip((Xtr - mu) / sd, -6, 6))
    Xva_s = torch.tensor(np.clip((Xva - mu) / sd, -6, 6))
    pi_t = torch.tensor(pti); pj_t = torch.tensor(ptj); pw_t = torch.tensor(ptw)
    # baseline ranking is the original candidate order (equity); group rows are sorted by equity
    def metrics(scores, y, g):
        # spearman within group averaged; pairwise accuracy vs heldout values
        ok = tot = 0
        for gi in np.unique(g):
            idx = np.where(g == gi)[0]
            for a in range(len(idx)):
                for b in range(a + 1, len(idx)):
                    i, j = int(idx[a]), int(idx[b])
                    if abs(y[i] - y[j]) > 1e-12:
                        tot += 1
                        ok += int((scores[i] > scores[j]) == (y[i] > y[j]))
        return {'pairwise_acc': ok / tot if tot else None, 'pairs': tot}
    baseline_va = metrics(np.arange(len(yva), dtype=float) * 0 + np.array([-g for g in gva], dtype=float), yva, gva)
    # above baseline: earlier candidate in group has larger score; recompute simply using -index within group
    base_scores = np.zeros(len(yva), dtype=float)
    for gi in np.unique(gva):
        idx = np.where(gva == gi)[0]
        for rank, i in enumerate(idx): base_scores[i] = -float(rank)
    baseline_va = metrics(base_scores, yva, gva)
    baseline_tr = np.zeros(len(ytr), dtype=float)
    for gi in np.unique(gtr):
        idx = np.where(gtr == gi)[0]
        for rank, i in enumerate(idx): baseline_tr[i] = -float(rank)
    baseline_tr = metrics(baseline_tr, ytr, gtr)
    print(json.dumps({'baseline_train': baseline_tr, 'baseline_val': baseline_va}), flush=True)
    results = {}
    best = None
    for name, h, seed in [('linear', 0, 51), ('mlp32', 32, 52), ('mlp64', 64, 53)]:
        torch.manual_seed(seed); torch.set_num_threads(4)
        model = PairNet(Xtr.shape[1], h)
        opt = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-3)
        best_state = None; best_val = None
        for ep in range(args.epochs):
            model.train()
            perm = torch.randperm(len(pi_t))
            for k in range(0, len(perm), 256):
                idx = perm[k:k+256]
                si = model(Xtr_s[pi_t[idx]]); sj = model(Xtr_s[pj_t[idx]])
                loss = (pw_t[idx] * nn.functional.softplus(-(si - sj))).sum() / pw_t[idx].sum()
                opt.zero_grad(); loss.backward(); opt.step()
            if (ep + 1) % 5 == 0:
                model.eval()
                with torch.no_grad():
                    sv = model(Xva_s).numpy().astype(float)
                    st = model(Xtr_s).numpy().astype(float)
                mtr = metrics(st, ytr, gtr); mva = metrics(sv, yva, gva)
                # select by validation pairwise accuracy then negative weighted error; use simple tuple
                key = (mva['pairwise_acc'] if mva['pairwise_acc'] is not None else -1, mtr['pairwise_acc'] if mtr['pairwise_acc'] is not None else -1)
                if best_val is None or key > best_val:
                    best_val = key; best_state = {k2: v2.detach().clone() for k2, v2 in model.state_dict().items()}
                    best_metrics = {'epoch': ep + 1, 'train': mtr, 'val': mva, 'loss': float(loss)}
        model.load_state_dict(best_state); model.eval()
        payload = {'state_dict': model.state_dict(), 'mu': mu.tolist(), 'sd': sd.tolist(), 'feat_dim': int(Xtr.shape[1]),
                   'hidden': h, 'group_index': GROUP_INDEX, 'state_dim': STATE_DIM, 'seed': seed,
                   'best_metrics': best_metrics, 'train_meta': meta}
        out_path = args.model_out if name == 'mlp32' else args.model_out.with_name('premove_pairwise_v2_' + name + '.pt')
        torch.save(payload, out_path)
        results[name] = {'path': str(out_path), **best_metrics}
        print(json.dumps({'model': name, **best_metrics}), flush=True)
    all_out = {'schema': 'mitsake-premove-pairwise-v2-training/v1', 'stage': 'exploration_mechanism_development',
               'meta': meta, 'baseline_train': baseline_tr, 'baseline_val': baseline_va, 'models': results,
               'seed_policy': 'archived M1474/M1475/M1476 public states for training/validation only; no official seeds',
               'official_seeds_used': False, 'elapsed_s': round(time.perf_counter() - t0, 1)}
    args.out.write_text(json.dumps(all_out, indent=2), encoding='utf-8')
    print(json.dumps({'written': str(args.out), 'elapsed_s': round(time.perf_counter() - t0, 1)}, indent=2), flush=True)

if __name__ == '__main__':
    main()
