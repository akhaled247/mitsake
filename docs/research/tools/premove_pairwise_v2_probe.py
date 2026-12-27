import argparse, json, math, random, statistics, sys, time
from pathlib import Path
import numpy as np, torch

TEMP = Path(r"C:\Users\abdul\AppData\Local\Temp\opencode")
ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "mitsake"), str(ROOT / "mitsake" / "scripts"), str(ROOT / "training"),
                str(Path(__file__).resolve().parent)]
import premove_leaf_action_probe as P
import premove_pairwise_v2_train as T
import m1381_empirical_wdl_objective as m1381
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon, default_lexicon_path
from scrabble_engine.native_bridge import _ensure_trie, native_rank_search_candidates, native_topk_static_equity

def load_model(path):
    obj = torch.load(path, map_location='cpu', weights_only=True)
    h = int(obj.get('hidden', 32)); d = int(obj['feat_dim'])
    model = T.PairNet(d, h); model.load_state_dict(obj['state_dict']); model.eval()
    mu = np.asarray(obj['mu'], dtype=np.float32); sd = np.asarray(obj['sd'], dtype=np.float32)
    def score(view, moves):
        mat = np.asarray([T.base_features(view, mv) for mv in moves], dtype=np.float32)
        mat = T.augment_group(mat)
        z = np.clip((mat - mu) / sd, -6, 6)
        with torch.no_grad():
            return model(torch.tensor(z)).numpy().astype(float)
    return score, obj

def spearman(x, y):
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]: j += 1
            avg = (i + j) / 2 + 1
            for k in range(i, j + 1): r[order[k]] = avg
            i = j + 1
        return r
    rx, ry = ranks(x), ranks(y); mx = statistics.fmean(rx); my = statistics.fmean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    dx = math.sqrt(sum((a - mx) ** 2 for a in rx)); dy = math.sqrt(sum((b - my) ** 2 for b in ry))
    return num / (dx * dy) if dx and dy else 0.0

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', type=Path, default=ROOT / 'docs/research/discovery/premove_model/premove_pairwise_v2_mlp32.pt')
    ap.add_argument('--roots', type=int, default=128)
    ap.add_argument('--proxy-worlds', type=int, default=16)
    ap.add_argument('--min-bag', type=int, default=1); ap.add_argument('--max-bag', type=int, default=6)
    ap.add_argument('--seed-start', type=int, default=923000000)
    ap.add_argument('--proxy-base', type=int, default=923100000)
    ap.add_argument('--agent-seed-base', type=int, default=923300000)
    ap.add_argument('--out', type=Path, default=TEMP / 'premove_pairwise_v2_probe.json')
    args = ap.parse_args()
    lex = Lexicon(default_lexicon_path().read_text(encoding='utf-8').splitlines(), name='NWL23', path=default_lexicon_path())
    m1381.LEXICON = lex; m1381.terminal.LEXICON = lex; m1381.terminal.native_topk_static_equity = native_topk_static_equity
    _ensure_trie(lex)
    score_fn, meta = load_model(args.model)
    # warm up champion/native paths
    warm = Game.new(lex, seed=args.seed_start - 1000)
    warm.apply(P.GreedyAgent().choose(warm.public_view()))
    P.make_champion(args.agent_seed_base - 1).choose(warm.public_view())
    t0 = time.perf_counter()
    roots = P.collect_roots(lex, args.roots, args.seed_start, args.min_bag, args.max_bag)
    root_s = time.perf_counter() - t0
    print(json.dumps({'roots_collected': len(roots), 'root_collect_s': round(root_s, 1)}), flush=True)
    rows = []; cg = cug = 0; corrs = []; pair_ok = pair_total = 0
    for idx, (rseed, view) in enumerate(roots):
        actor = int(view.player)
        agent = P.make_champion(args.agent_seed_base + idx)
        tc = time.perf_counter(); control = agent.choose(view); control_wall = (time.perf_counter() - tc) * 1000.0
        tsel = time.perf_counter()
        moves = list(native_rank_search_candidates(view, candidates=6, candidate_pool='equity'))
        if all(P.move_key(control) != P.move_key(m) for m in moves):
            moves.append(control)
        scores = score_fn(view, moves)
        ctrl_idx = next(i for i, m in enumerate(moves) if P.move_key(m) == P.move_key(control))
        ug = int(np.argmax(scores))
        guard = ug if moves[ug].score >= moves[ctrl_idx].score else ctrl_idx
        install_wall = (time.perf_counter() - tsel) * 1000.0
        pvals = np.zeros((len(moves), args.proxy_worlds))
        for wi in range(args.proxy_worlds):
            pseed = args.proxy_base + idx * args.proxy_worlds + wi
            for ci, mv in enumerate(moves):
                g = m1381.terminal.make_world(view, pseed); g.apply(mv)
                sc = m1381.terminal.finish(g, random.Random(pseed ^ 0x4D313438))
                pvals[ci, wi] = P.wdl_from_diff(int(sc[actor] - sc[1 - actor]))
        pmeans = pvals.mean(axis=1)
        if len(set(scores)) > 1 and len(set(pmeans)) > 1:
            corrs.append(spearman(scores, pmeans))
        for i in range(len(moves)):
            for j in range(i + 1, len(moves)):
                if abs(pmeans[i] - pmeans[j]) >= 0.125:
                    pair_total += 1; pair_ok += int((scores[i] > scores[j]) == (pmeans[i] > pmeans[j]))
        changed_g = P.move_key(moves[guard]) != P.move_key(control)
        changed_u = P.move_key(moves[ug]) != P.move_key(control)
        cg += int(changed_g); cug += int(changed_u)
        rows.append({
            'root_index': idx, 'seed': rseed, 'bag': int(view.bag_count),
            'margin': int(view.scores[actor] - view.scores[1 - actor]),
            'n_candidates': len(moves), 'control_idx': ctrl_idx,
            'model_scores': [round(float(x), 5) for x in scores],
            'proxy_means': [round(float(x), 5) for x in pmeans],
            'guard_idx': guard, 'unguard_idx': ug,
            'changed_guard': bool(changed_g), 'changed_unguard': bool(changed_u),
            'control_wall_ms': round(control_wall, 2), 'install_wall_ms': round(install_wall, 2),
            'total_wall_ms': round(control_wall + install_wall, 2),
            'proxy_mp_guard': float(pmeans[guard] - pmeans[ctrl_idx]),
            'proxy_mp_unguard': float(pmeans[ug] - pmeans[ctrl_idx]),
        })
        if (idx + 1) % 16 == 0:
            print(json.dumps({'progress': idx + 1, 'elapsed_s': round(time.perf_counter() - t0, 1), 'changed_guard': cg}), flush=True)
    def boot(vals, seed=923999999, draws=20000):
        rng = random.Random(seed); n = len(vals)
        arr = sorted(statistics.fmean(vals[rng.randrange(n)] for _ in range(n)) for _ in range(draws))
        return [arr[int(0.025 * draws)], arr[int(0.975 * draws)]]
    mg = [r['proxy_mp_guard'] for r in rows]; mu = [r['proxy_mp_unguard'] for r in rows]
    walls = sorted(r['total_wall_ms'] for r in rows); iwalls = sorted(r['install_wall_ms'] for r in rows)
    summary = {
        'model': str(args.model), 'roots': len(rows), 'proxy_worlds': args.proxy_worlds,
        'min_bag': args.min_bag, 'max_bag': args.max_bag,
        'changed_guard': cg, 'changed_unguard': cug,
        'proxy_mp_guard_mean': statistics.fmean(mg), 'proxy_mp_guard_ci95': boot(mg),
        'proxy_mp_unguard_mean': statistics.fmean(mu), 'proxy_mp_unguard_ci95': boot(mu),
        'mean_spearman_model_vs_proxy': statistics.fmean(corrs) if corrs else None,
        'pairwise_accuracy': pair_ok / pair_total if pair_total else None, 'pairwise_total': pair_total,
        'install_wall_ms_mean': statistics.fmean(iwalls), 'install_wall_ms_p95': iwalls[int(0.95 * (len(iwalls) - 1))], 'install_wall_ms_max': max(iwalls),
        'total_wall_ms_mean': statistics.fmean(walls), 'total_wall_ms_p95': walls[int(0.95 * (len(walls) - 1))], 'total_wall_ms_max': max(walls),
        'over_2000ms': sum(w > 2000.0 for w in walls),
        'root_collect_s': round(root_s, 1), 'elapsed_s': round(time.perf_counter() - t0, 1),
        'official_seeds_used': False, 'strength_inference_permitted': False,
    }
    out = {'schema': 'mitsake-premove-pairwise-v2-action-probe/v1',
           'config': {'model': str(args.model), 'roots': args.roots, 'proxy_worlds': args.proxy_worlds,
                      'min_bag': args.min_bag, 'max_bag': args.max_bag, 'seed_start': args.seed_start,
                      'proxy_base': args.proxy_base, 'agent_seed_base': args.agent_seed_base},
           'summary': summary, 'rows': rows}
    args.out.write_text(json.dumps(out, indent=2), encoding='utf-8')
    print(json.dumps({'written': str(args.out), 'summary': summary}, indent=2), flush=True)

if __name__ == '__main__':
    main()
