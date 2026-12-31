import json, math, random, statistics, sys, time
from pathlib import Path
import numpy as np, torch
from torch import nn

ROOT = Path(__file__).resolve().parents[3]
TEMP = Path(r"C:\Users\abdul\AppData\Local\Temp\opencode")
sys.path[:0] = [str(ROOT / "mitsake"), str(ROOT / "mitsake" / "scripts"),
                str(ROOT / "training"), str(ROOT / "docs/research/tools"), str(TEMP), str(Path(__file__).resolve().parent)]
import m1381_empirical_wdl_objective as m1381
import premove_leaf_action_probe as P
import threat_model_train as T
from scrabble_engine.evaluate import leave_value, remaining_letters
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon, default_lexicon_path
from scrabble_engine.native_bridge import _ensure_trie, native_rank_search_candidates, native_topk_static_equity
from scrabble_engine.terminal_rollout import make_public_world, finish_terminal_world


def collect_roots(lex, target, seed_start, min_bag=15, max_bag=40):
    roots = []; seed = seed_start
    while len(roots) < target and seed < seed_start + 2000:
        game = Game.new(lex, seed=seed); got = None
        for _ in range(90):
            if game.over: break
            view = game.public_view(); b = int(view.bag_count)
            if min_bag <= b <= max_bag:
                got = view; break
            r = native_topk_static_equity(view.board, view.rack, view.lexicon, k=1)
            if not r: break
            game.apply(r[0][1])
        if got is not None: roots.append((seed, got))
        seed += 1
    if len(roots) != target: raise RuntimeError(f"got {len(roots)} roots")
    return roots


def main():
    ap_args = sys.argv[1:]
    roots_n = int(ap_args[0]) if ap_args else 48
    seed_start = int(ap_args[1]) if len(ap_args) > 1 else 954000000
    lex = Lexicon(default_lexicon_path().read_text(encoding='utf-8').splitlines(), name='NWL23', path=default_lexicon_path())
    _ensure_trie(lex)
    m1381.LEXICON = lex; m1381.terminal.LEXICON = lex; m1381.terminal.native_topk_static_equity = native_topk_static_equity
    class Resid(nn.Module):
        def __init__(self, d, h=32):
            super().__init__(); self.net = nn.Sequential(nn.Linear(d, h), nn.GELU(), nn.Linear(h, 1))
        def forward(self, x): return self.net(x).squeeze(-1)
    obj = torch.load(ROOT/'docs/research/discovery/threat_model/threat_model_mlp32.pt', map_location='cpu', weights_only=True)
    h = int(obj['hidden']); d = int(obj['feat_dim'])
    model = Resid(d, h); model.load_state_dict(obj['state_dict']); model.eval()
    mu = np.asarray(obj['mu'], dtype=np.float32); sd = np.asarray(obj['sd'], dtype=np.float32)
    def predict(view, moves):
        arr = np.asarray([T.features(view, m, lex) for m in moves], dtype=np.float32)
        z = np.clip((arr-mu)/sd, -6, 6)
        with torch.no_grad(): return model(torch.tensor(z)).squeeze(-1).numpy().astype(float)
    warm = Game.new(lex, seed=seed_start-1000)
    warm.apply(P.GreedyAgent().choose(warm.public_view()))
    P.make_champion(seed_start-1).choose(warm.public_view())
    t0 = time.perf_counter(); roots = collect_roots(lex, roots_n, seed_start); root_s = time.perf_counter()-t0
    print(json.dumps({'roots': len(roots), 'root_s': round(root_s,1)}), flush=True)
    rows = []
    for idx, (rseed, view) in enumerate(roots):
        actor = int(view.player)
        control = P.make_champion(954300000 + idx).choose(view)
        tsel = time.perf_counter()
        moves = list(native_rank_search_candidates(view, candidates=6, candidate_pool='equity'))
        if all(P.move_key(control) != P.move_key(m) for m in moves): moves.append(control)
        ctrl_idx = next(i for i, m in enumerate(moves) if P.move_key(m) == P.move_key(control))
        pred = predict(view, moves)
        static_scores = [m.score + (float(leave_value(remaining_letters(view.rack, m.placements), lexicon_name=lex.name)) if m.kind=='play' else 0.0) for m in moves]
        # guard threshold: first equity candidate score (moves[0] if control not appended first; native moves sorted equity)
        guard_scores = [m.score for m in moves]
        def pick(guard):
            vals = [static_scores[i] - float(pred[i]) for i in range(len(moves))]
            allowed = [i for i in range(len(moves)) if (not guard or moves[i].score >= moves[0].score)]
            return max(allowed, key=lambda i:(vals[i], -i))
        gi = pick(True); ui = pick(False)
        sel_wall = (time.perf_counter()-tsel)*1000.0
        # evaluate control, guard, unguard on shared proxy worlds
        pvals = {}
        for wi in range(4):
            wseed = 954100000 + idx*4 + wi
            for name, aidx in [('ctrl', ctrl_idx), ('guard', gi), ('unguard', ui)]:
                g = make_public_world(view, wseed); g.apply(moves[aidx])
                sc = finish_terminal_world(g)
                diff = int(sc[actor]-sc[1-actor])
                pvals.setdefault(name, []).append((1.0 if diff>0 else 0.5 if diff==0 else 0.0, float(diff)))
        def mean(name):
            xs = pvals[name]
            return statistics.fmean(x[0] for x in xs), statistics.fmean(x[1] for x in xs)
        cm, cs = mean('ctrl')
        gm, gs = mean('guard'); um, us = mean('unguard')
        rows.append({'root_index': idx, 'seed': rseed, 'bag': int(view.bag_count),
                     'changed_guard': bool(P.move_key(moves[gi])!=P.move_key(control)),
                     'changed_unguard': bool(P.move_key(moves[ui])!=P.move_key(control)),
                     'mp_guard': gm-cm, 'spread_guard': gs-cs,
                     'mp_unguard': um-cm, 'spread_unguard': us-cs,
                     'selection_wall_ms': round(sel_wall,2)})
        if (idx+1)%16==0: print(json.dumps({'progress': idx+1, 'elapsed_s': round(time.perf_counter()-t0,1)}), flush=True)
    def boot(vals, seed=954999999, draws=20000):
        rng = random.Random(seed); n = len(vals)
        a = sorted(statistics.fmean(vals[rng.randrange(n)] for _ in range(n)) for _ in range(draws))
        return [a[int(0.025*draws)], a[int(0.975*draws)]]
    summary = {'roots': len(rows), 'changed_guard': sum(r['changed_guard'] for r in rows),
               'changed_unguard': sum(r['changed_unguard'] for r in rows),
               'mp_guard': statistics.fmean(r['mp_guard'] for r in rows), 'mp_guard_ci95': boot([r['mp_guard'] for r in rows]),
               'spread_guard': statistics.fmean(r['spread_guard'] for r in rows), 'spread_guard_ci95': boot([r['spread_guard'] for r in rows]),
               'mp_unguard': statistics.fmean(r['mp_unguard'] for r in rows), 'mp_unguard_ci95': boot([r['mp_unguard'] for r in rows]),
               'spread_unguard': statistics.fmean(r['spread_unguard'] for r in rows), 'spread_unguard_ci95': boot([r['spread_unguard'] for r in rows]),
               'selection_wall_ms_mean': statistics.fmean(r['selection_wall_ms'] for r in rows),
               'selection_wall_ms_max': max(r['selection_wall_ms'] for r in rows),
               'root_s': round(root_s,1), 'elapsed_s': round(time.perf_counter()-t0,1),
               'official_seeds_used': False, 'strength_inference_permitted': False}
    (TEMP/'threat_action_probe.json').write_text(json.dumps({'schema':'mitsake-threat-action-probe/v1','config':{'roots':roots_n,'seed_start':seed_start},'summary':summary,'rows':rows},indent=2), encoding='utf-8')
    print(json.dumps({'written':str(TEMP/'threat_action_probe.json'),'summary':summary},indent=2), flush=True)

if __name__ == '__main__':
    main()
