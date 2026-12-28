import json, math, sys, time
from pathlib import Path
import numpy as np, torch
from torch import nn

ROOT = Path(__file__).resolve().parents[3]
TEMP = Path(r"C:\Users\abdul\AppData\Local\Temp\opencode")
sys.path[:0] = [str(ROOT / "mitsake"), str(ROOT / "mitsake" / "scripts"), str(TEMP)]
import threat_model_train as T
from scrabble_engine.lexicon import Lexicon, default_lexicon_path
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.native_bridge import _ensure_trie, native_rank_search_candidates

PREMIUMS = T.PREMIUMS

def board_planes(view, move, lex):
    before = np.zeros((15, 15), dtype=np.float32)
    after = np.zeros((15, 15), dtype=np.float32)
    placed = np.zeros((15, 15), dtype=np.float32)
    premium = np.zeros((15, 15), dtype=np.float32)
    for r in range(15):
        for c in range(15):
            tok = view.board.grid[r][c]
            if tok is not None:
                before[r, c] = 1.0
            p = PREMIUMS[r*15+c]
            if p == 4: premium[r, c] = 1.0
            elif p == 3: premium[r, c] = 0.5
    for r, c, letter, is_bl in T.placements(move):
        after[r, c] = 1.0; placed[r, c] = 1.0
    return np.stack([before, after, placed, premium], axis=0)

class SpatialResid(nn.Module):
    def __init__(self, scalar_dim, h=32):
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv2d(4, 12, kernel_size=3, padding=1), nn.GELU(),
            nn.Conv2d(12, 16, kernel_size=3, padding=1, stride=2), nn.GELU(),
            nn.Conv2d(16, 16, kernel_size=3, padding=1), nn.GELU(),
        )
        self.head = nn.Sequential(nn.Linear(16 + scalar_dim, h), nn.GELU(), nn.Linear(h, 1))
    def forward(self, spatial, scalar):
        z = self.conv(spatial).mean(dim=(2,3))
        return self.head(torch.cat([z, scalar], dim=1)).squeeze(-1)

def main():
    t0 = time.perf_counter()
    z = np.load(TEMP/'threat_model_dataset.npz', allow_pickle=True)
    Xs = z['X']; y = z['y']; vm = z['val_mask']; meta = z['meta']
    lex = Lexicon(default_lexicon_path().read_text(encoding='utf-8').splitlines(), name='NWL23', path=default_lexicon_path())
    _ensure_trie(lex)
    states = T.load_states(lex)
    print(json.dumps({'states': len(states), 'expected_rows': len(y)}), flush=True)
    planes = []
    for si, (label, seed, gi, ti, pv) in enumerate(states):
        view = deserialize_view(pv, lex)
        moves = list(native_rank_search_candidates(view, candidates=6, candidate_pool='equity'))
        for mv in moves[:6]:
            planes.append(board_planes(view, mv, lex))
        if (si+1) % 100 == 0:
            print(json.dumps({'built_states': si+1, 'planes': len(planes), 'elapsed_s': round(time.perf_counter()-t0,1)}), flush=True)
    P = np.asarray(planes, dtype=np.float32)
    print('planes', P.shape, 'rows', len(y), flush=True)
    n_groups = len(meta); per = len(y)//n_groups
    yg = y.copy(); Xg = Xs.copy()
    for g in range(n_groups):
        a = g*per; b = a+per
        yg[a:b] -= yg[a:b].mean()
        Xg[a:b] -= Xg[a:b].mean(0, keepdims=True)
    mu = Xg[~vm].mean(0); sd = Xg[~vm].std(0)+1e-6
    S = np.clip((Xg-mu)/sd, -6, 6).astype(np.float32)
    tr = torch.tensor(S[~vm]); yt = torch.tensor(yg[~vm], dtype=torch.float32)
    Pt = torch.tensor(P[~vm])
    vaS = torch.tensor(S[vm]); Pv = torch.tensor(P[vm])
    torch.manual_seed(91); torch.set_num_threads(4)
    model = SpatialResid(S.shape[1], 32)
    opt = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-3)
    for ep in range(60):
        model.train(); perm = torch.randperm(len(tr))
        for k in range(0, len(perm), 128):
            idx = perm[k:k+128]
            loss = nn.functional.mse_loss(model(Pt[idx], tr[idx]), yt[idx])
            opt.zero_grad(); loss.backward(); opt.step()
    model.eval()
    with torch.no_grad():
        p = model(Pv, vaS).numpy()
    rows = np.where(vm)[0]
    ok = tot = 0
    for g in range(n_groups):
        if not vm[g*per]: continue
        a = g*per; poss = [i for i,r in enumerate(rows) if a <= r < a+per]
        for x in range(len(poss)):
            for yy in range(x+1, len(poss)):
                i, j = poss[x], poss[yy]
                if abs(y[rows[i]]-y[rows[j]]) > 1e-6:
                    tot += 1; ok += int((p[i] > p[j]) == (y[rows[i]] > y[rows[j]]))
    rmse = float(np.sqrt(np.mean((p - yg[vm])**2)))
    print(json.dumps({'val_rmse_centered': rmse, 'pairwise_acc': ok/tot if tot else None, 'pairs': tot,
                      'elapsed_s': round(time.perf_counter()-t0,1)}), flush=True)
    torch.save({'state_dict': model.state_dict(), 'mu': mu.tolist(), 'sd': sd.tolist(),
                'feat_dim': int(S.shape[1]), 'hidden': 32, 'centered': True, 'spatial': True},
               TEMP/'threat_model_spatial_centered.pt')

if __name__ == '__main__':
    main()
