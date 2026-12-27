import argparse, json, math, random, statistics, sys, time
from pathlib import Path
import numpy as np

TEMP = Path(r"C:\Users\abdul\AppData\Local\Temp\opencode")
ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "mitsake"), str(ROOT / "mitsake" / "scripts"), str(ROOT / "training"),
                str(ROOT / "docs/research/tools")]
import premove_leaf_action_probe as P
import m1381_empirical_wdl_objective as m1381
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon, default_lexicon_path
from scrabble_engine.native_bridge import _ensure_trie, native_rank_search_candidates, native_topk_static_equity


def collect_roots_fast(lex, target, seed_start, min_bag, max_bag, min_total_tiles=0, max_total_tiles=30):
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
            if min_bag <= bag <= max_bag:
                if bag != 0 or min_total_tiles <= total <= max_total_tiles:
                    got = view
                    break
                if bag == 0 and total < min_total_tiles:
                    break
            move = m1381.terminal.static_pick(game)
            if move is None:
                break
            game.apply(move)
        if got is not None:
            roots.append((seed, got))
        seed += 1
    if len(roots) != target:
        raise RuntimeError(f'got {len(roots)} roots')
    return roots


def simulate_world(view, move, actor, world_seed, use_spread):
    game = m1381.terminal.make_world(view, world_seed)
    game.apply(move)
    scores = m1381.terminal.finish(game, random.Random(world_seed ^ 0x4D313438))
    diff = int(scores[actor] - scores[1 - actor])
    if use_spread:
        return float(diff)
    return P.wdl_from_diff(diff)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--roots', type=int, default=12)
    ap.add_argument('--selection-worlds', type=int, default=8)
    ap.add_argument('--eval-worlds', type=int, default=8)
    ap.add_argument('--candidate-count', type=int, default=6)
    ap.add_argument('--min-bag', type=int, default=1)
    ap.add_argument('--max-bag', type=int, default=6)
    ap.add_argument('--min-total-tiles', type=int, default=0)
    ap.add_argument('--max-total-tiles', type=int, default=30)
    ap.add_argument('--seed-start', type=int, default=925500000)
    ap.add_argument('--sel-base', type=int, default=925510000)
    ap.add_argument('--eval-base', type=int, default=925520000)
    ap.add_argument('--agent-seed-base', type=int, default=925530000)
    ap.add_argument('--deadline-ms', type=float, default=1900.0)
    ap.add_argument('--out', type=Path, default=TEMP / 'terminal_rollout_probe.json')
    args = ap.parse_args()
    lex = Lexicon(default_lexicon_path().read_text(encoding='utf-8').splitlines(), name='NWL23', path=default_lexicon_path())
    m1381.LEXICON = lex; m1381.terminal.LEXICON = lex; m1381.terminal.native_topk_static_equity = native_topk_static_equity
    _ensure_trie(lex)
    warm = Game.new(lex, seed=args.seed_start - 1000)
    warm.apply(P.GreedyAgent().choose(warm.public_view()))
    P.make_champion(args.agent_seed_base - 1).choose(warm.public_view())
    t_all = time.perf_counter()
    roots = collect_roots_fast(lex, args.roots, args.seed_start, args.min_bag, args.max_bag, args.min_total_tiles, args.max_total_tiles)
    root_s = time.perf_counter() - t_all
    print(json.dumps({'roots_collected': len(roots), 'root_collect_s': round(root_s, 1)}), flush=True)
    rows = []
    overrun = 0
    for idx, (rseed, view) in enumerate(roots):
        actor = int(view.player)
        agent = P.make_champion(args.agent_seed_base + idx)
        t0 = time.perf_counter(); control = agent.choose(view); control_wall = (time.perf_counter() - t0) * 1000.0
        tsel = time.perf_counter()
        moves = list(native_rank_search_candidates(view, candidates=args.candidate_count, candidate_pool='equity'))
        if all(P.move_key(control) != P.move_key(m) for m in moves):
            moves.append(control)
        static_top_score = moves[0].score if moves else control.score
        ctrl_idx = next(i for i, m in enumerate(moves) if P.move_key(m) == P.move_key(control))
        n = len(moves)
        sel_spread = [[] for _ in range(n)]
        sel_mp = [[] for _ in range(n)]
        world_times = []
        complete_worlds = 0
        for wi in range(args.selection_worlds):
            if (time.perf_counter() - tsel) * 1000.0 >= args.deadline_ms:
                break
            wseed = args.sel_base + idx * args.selection_worlds + wi
            w_t0 = time.perf_counter()
            vals_spread = [0.0] * n
            vals_mp = [0.0] * n
            aborted = False
            for ci, mv in enumerate(moves):
                if (time.perf_counter() - tsel) * 1000.0 >= args.deadline_ms:
                    aborted = True
                    break
                g = m1381.terminal.make_world(view, wseed)
                g.apply(mv)
                sc = m1381.terminal.finish(g, random.Random(wseed ^ 0x4D313438))
                diff = int(sc[actor] - sc[1 - actor])
                vals_spread[ci] = float(diff)
                vals_mp[ci] = P.wdl_from_diff(diff)
            if aborted:
                break
            world_times.append((time.perf_counter() - w_t0) * 1000.0)
            for ci in range(n):
                sel_spread[ci].append(vals_spread[ci])
                sel_mp[ci].append(vals_mp[ci])
            complete_worlds += 1
        sel_wall = (time.perf_counter() - tsel) * 1000.0
        if sel_wall > 2000.0:
            overrun += 1
        # arms
        def pick(metric_lists, guard):
            means = [statistics.fmean(v) if v else 0.0 for v in metric_lists]
            allowed = [i for i, m in enumerate(moves) if (not guard or m.score >= static_top_score)]
            if not allowed or complete_worlds == 0:
                return ctrl_idx
            return max(allowed, key=lambda i: (means[i], -i))
        arms = {
            'spread_guard': pick(sel_spread, True),
            'spread_unguard': pick(sel_spread, False),
            'mp_guard': pick(sel_mp, True),
            'mp_unguard': pick(sel_mp, False),
        }
        # independent evaluation worlds, paired across candidates
        eval_mp = [[0.0] * args.eval_worlds for _ in range(n)]
        eval_spread = [[0.0] * args.eval_worlds for _ in range(n)]
        eval_t0 = time.perf_counter()
        for wi in range(args.eval_worlds):
            wseed = args.eval_base + idx * args.eval_worlds + wi
            for ci, mv in enumerate(moves):
                g = m1381.terminal.make_world(view, wseed); g.apply(mv)
                sc = m1381.terminal.finish(g, random.Random(wseed ^ 0x4D313438))
                diff = int(sc[actor] - sc[1 - actor])
                eval_mp[ci][wi] = P.wdl_from_diff(diff)
                eval_spread[ci][wi] = float(diff)
        eval_wall = (time.perf_counter() - eval_t0) * 1000.0
        eval_means_mp = [statistics.fmean(v) for v in eval_mp]
        eval_means_spread = [statistics.fmean(v) for v in eval_spread]
        arm_stats = {}
        for name, aidx in arms.items():
            arm_stats[name] = {
                'idx': int(aidx), 'changed': bool(P.move_key(moves[aidx]) != P.move_key(control)),
                'mp': float(eval_means_mp[aidx] - eval_means_mp[ctrl_idx]),
                'spread': float(eval_means_spread[aidx] - eval_means_spread[ctrl_idx]),
            }
        # model score diagnostics (spread_guard selection score vs eval)
        sel_means_spread = [statistics.fmean(v) if v else 0.0 for v in sel_spread]
        rows.append({
            'root_index': idx, 'seed': rseed, 'bag': int(view.bag_count),
            'margin': int(view.scores[actor] - view.scores[1 - actor]),
            'n_candidates': n, 'control_idx': int(ctrl_idx),
            'static_top_score': int(static_top_score),
            'control_wall_ms': round(control_wall, 2), 'selection_wall_ms': round(sel_wall, 2),
            'eval_wall_ms': round(eval_wall, 2),
            'selection_worlds_completed': int(complete_worlds),
            'selection_world_times_ms': [round(x, 2) for x in world_times],
            'selection_spread_means': [round(x, 3) for x in sel_means_spread],
            'candidate_scores': [int(m.score) for m in moves],
            'eval_mp_means': [round(x, 4) for x in eval_means_mp],
            'eval_spread_means': [round(x, 3) for x in eval_means_spread],
            'arms': arm_stats,
        })
        if (idx + 1) % 16 == 0:
            print(json.dumps({'progress': idx + 1, 'elapsed_s': round(time.perf_counter() - t_all, 1),
                              'mean_sel_wall_ms': round(statistics.fmean(r['selection_wall_ms'] for r in rows), 1),
                              'changed_guard': sum(r['arms']['spread_guard']['changed'] for r in rows)}), flush=True)
    def boot(vals, seed=925599999, draws=20000):
        rng = random.Random(seed); n = len(vals)
        arr = sorted(statistics.fmean(vals[rng.randrange(n)] for _ in range(n)) for _ in range(draws))
        return [arr[int(0.025 * draws)], arr[int(0.975 * draws)]]
    summary = {'roots': len(rows), 'min_bag': args.min_bag, 'max_bag': args.max_bag,
               'min_total_tiles': args.min_total_tiles, 'max_total_tiles': args.max_total_tiles,
               'root_prefix_policy': 'native_static_equity_prefix',
               'selection_worlds_requested': args.selection_worlds, 'eval_worlds': args.eval_worlds,
               'mean_selection_worlds_completed': statistics.fmean(r['selection_worlds_completed'] for r in rows),
               'selection_worlds_min': min(r['selection_worlds_completed'] for r in rows),
               'selection_worlds_max': max(r['selection_worlds_completed'] for r in rows),
               'control_wall_ms_mean': statistics.fmean(r['control_wall_ms'] for r in rows),
               'control_wall_ms_max': max(r['control_wall_ms'] for r in rows),
               'selection_wall_ms_mean': statistics.fmean(r['selection_wall_ms'] for r in rows),
               'selection_wall_ms_p95': sorted(r['selection_wall_ms'] for r in rows)[int(0.95 * (len(rows) - 1))],
               'selection_wall_ms_max': max(r['selection_wall_ms'] for r in rows),
               'eval_wall_ms_mean': statistics.fmean(r['eval_wall_ms'] for r in rows),
               'over_2000ms': int(overrun),
               'root_collect_s': round(root_s, 1), 'elapsed_s': round(time.perf_counter() - t_all, 1),
               'official_seeds_used': False, 'strength_inference_permitted': False}
    for arm in ['spread_guard', 'spread_unguard', 'mp_guard', 'mp_unguard']:
        mp = [r['arms'][arm]['mp'] for r in rows]
        sp = [r['arms'][arm]['spread'] for r in rows]
        summary[arm] = {
            'changed': sum(r['arms'][arm]['changed'] for r in rows),
            'mp_mean': statistics.fmean(mp), 'mp_ci95': boot(mp),
            'spread_mean': statistics.fmean(sp), 'spread_ci95': boot(sp),
        }
    out = {'schema': 'mitsake-terminal-rollout-action-probe/v1',
           'config': {k: getattr(args, k) for k in ['roots', 'selection_worlds', 'eval_worlds', 'candidate_count', 'min_bag', 'max_bag',
                                                     'seed_start', 'sel_base', 'eval_base', 'agent_seed_base', 'deadline_ms']},
           'summary': summary, 'rows': rows}
    args.out.write_text(json.dumps(out, indent=2), encoding='utf-8')
    print(json.dumps({'written': str(args.out), 'summary': summary}, indent=2), flush=True)


if __name__ == '__main__':
    main()
