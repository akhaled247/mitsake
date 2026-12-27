import argparse, json, random, statistics, sys, time
from pathlib import Path

TEMP = Path(r"C:\Users\abdul\AppData\Local\Temp\opencode")
ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "mitsake"), str(ROOT / "mitsake" / "scripts"),
                str(ROOT / "training"), str(ROOT / "docs/research/tools")]
import premove_leaf_action_probe as P
import m1381_empirical_wdl_objective as m1381
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon, default_lexicon_path
from scrabble_engine.moves import pass_move
from scrabble_engine.native_bridge import (
    _ensure_trie, native_rank_search_candidates, native_topk_static_equity,
)
from scrabble_engine.terminal_rollout import make_public_world, finish_terminal_world


def collect_roots(lex, target, seed_start, min_total=7, max_total=14):
    roots = []
    seed = seed_start
    while len(roots) < target and seed < seed_start + 5000:
        game = Game.new(lex, seed=seed)
        got = None
        for _ in range(90):
            if game.over:
                break
            view = game.public_view()
            bag = int(view.bag_count)
            total = len(view.rack) + int(view.opponent_rack_size)
            if bag == 0:
                if total < min_total:
                    break
                if total <= max_total:
                    got = view
                break
            ranked = native_rank_search_candidates(view, candidates=1, candidate_pool="equity")
            if not ranked:
                break
            game.apply(ranked[0])
        if got is not None:
            roots.append((seed, got))
        seed += 1
    if len(roots) != target:
        raise RuntimeError(f"got {len(roots)} roots")
    return roots


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--roots', type=int, default=128)
    ap.add_argument('--seed-start', type=int, default=943000000)
    ap.add_argument('--out', type=Path, default=TEMP / 'bag0_response_planning.json')
    args = ap.parse_args()
    lex = Lexicon(default_lexicon_path().read_text(encoding='utf-8').splitlines(), name='NWL23', path=default_lexicon_path())
    m1381.LEXICON = lex; m1381.terminal.LEXICON = lex
    m1381.terminal.native_topk_static_equity = native_topk_static_equity
    _ensure_trie(lex)
    t0 = time.perf_counter()
    roots = collect_roots(lex, args.roots, args.seed_start)
    print(json.dumps({'roots': len(roots), 'root_s': round(time.perf_counter()-t0, 1)}), flush=True)
    rows = []
    for idx, (rseed, view) in enumerate(roots):
        actor = int(view.player)
        moves = list(native_rank_search_candidates(view, candidates=6, candidate_pool='equity'))
        control = P.make_champion(943300000 + idx).choose(view)
        if all(P.move_key(control) != P.move_key(m) for m in moves):
            moves.append(control)
        ctrl_idx = next(i for i, m in enumerate(moves) if P.move_key(m) == P.move_key(control))
        tsel = time.perf_counter()
        vals_static = []; vals_min3 = []; vals_mean3 = []
        for ci, mv in enumerate(moves):
            base_seed = 943100000 + idx
            g0 = make_public_world(view, base_seed); g0.apply(mv)
            if g0.over:
                sc0 = [int(x) for x in g0.scores]
                s0 = float(sc0[actor] - sc0[1-actor])
                vals_static.append(s0); vals_min3.append(s0); vals_mean3.append(s0)
                continue
            opp_view = g0.public_view()
            sc0 = finish_terminal_world(g0)
            s0 = float(sc0[actor] - sc0[1-actor])
            vals_static.append(s0)
            reps = [m for _, m in native_topk_static_equity(opp_view.board, opp_view.rack, lex, k=3)]
            if not reps:
                reps = [pass_move()]
            spreads = []
            for rep in reps:
                g = make_public_world(view, base_seed); g.apply(mv)
                if not g.over:
                    g.apply(rep)
                sc = finish_terminal_world(g)
                spreads.append(float(sc[actor] - sc[1-actor]))
            vals_min3.append(min(spreads)); vals_mean3.append(statistics.fmean(spreads))
        sel_wall = (time.perf_counter()-tsel)*1000.0
        arms = {}
        for name, vals in [('static', vals_static), ('min3', vals_min3), ('mean3', vals_mean3)]:
            aidx = max(range(len(moves)), key=lambda i: (vals[i], -i))
            arms[name] = {'idx': aidx, 'changed': bool(P.move_key(moves[aidx]) != P.move_key(control)),
                          'proxy_spread': float(vals_static[aidx] - vals_static[ctrl_idx]),
                          'mp': (1.0 if vals_static[aidx] > 0 else 0.5 if vals_static[aidx] == 0 else 0.0)
                                - (1.0 if vals_static[ctrl_idx] > 0 else 0.5 if vals_static[ctrl_idx] == 0 else 0.0)}
        rows.append({'root_index': idx, 'seed': rseed, 'bag': int(view.bag_count),
                     'n_candidates': len(moves), 'control_idx': ctrl_idx,
                     'selection_wall_ms': round(sel_wall, 2), 'arms': arms,
                     'vals_static': [round(x,2) for x in vals_static],
                     'vals_min3': [round(x,2) for x in vals_min3],
                     'vals_mean3': [round(x,2) for x in vals_mean3]})
        if (idx+1) % 32 == 0:
            print(json.dumps({'progress': idx+1, 'elapsed_s': round(time.perf_counter()-t0,1)}), flush=True)
    def boot(vals, seed=943999999, draws=20000):
        rng = random.Random(seed); n = len(vals)
        arr = sorted(statistics.fmean(vals[rng.randrange(n)] for _ in range(n)) for _ in range(draws))
        return [arr[int(0.025*draws)], arr[int(0.975*draws)]]
    summary = {'roots': len(rows), 'root_s': round(time.perf_counter()-t0,1),
               'selection_wall_ms_mean': statistics.fmean(r['selection_wall_ms'] for r in rows),
               'selection_wall_ms_p95': sorted(r['selection_wall_ms'] for r in rows)[int(0.95*(len(rows)-1))],
               'selection_wall_ms_max': max(r['selection_wall_ms'] for r in rows)}
    for name in ['static','min3','mean3']:
        vals = [r['arms'][name]['proxy_spread'] for r in rows]
        mps = [r['arms'][name]['mp'] for r in rows]
        summary[name] = {'changed': sum(r['arms'][name]['changed'] for r in rows),
                         'proxy_spread_mean': statistics.fmean(vals), 'proxy_spread_ci95': boot(vals),
                         'mp_mean': statistics.fmean(mps), 'mp_ci95': boot(mps)}
    out = {'schema':'mitsake-bag0-opponent-response-planning-probe/v1',
           'config': {'roots': args.roots, 'seed_start': args.seed_start},
           'summary': summary, 'rows': rows}
    args.out.write_text(json.dumps(out, indent=2), encoding='utf-8')
    print(json.dumps({'written': str(args.out), 'summary': summary}, indent=2), flush=True)


if __name__ == '__main__':
    main()
