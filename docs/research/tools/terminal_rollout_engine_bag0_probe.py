import argparse, json, math, random, statistics, sys, time
from pathlib import Path
import numpy as np

TEMP = Path(r"C:\Users\abdul\AppData\Local\Temp\opencode")
ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "mitsake"), str(ROOT / "mitsake" / "scripts"),
                str(ROOT / "training"), str(ROOT / "docs/research/tools")]
import premove_leaf_action_probe as P
import m1381_empirical_wdl_objective as m1381
from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon, default_lexicon_path
from scrabble_engine.native_bridge import _ensure_trie, native_topk_static_equity
from scrabble_engine.terminal_rollout import make_public_world, finish_terminal_world


def collect_bag0_roots(lex, target, seed_start, min_total=7, max_total=14):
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
            move = m1381.terminal.static_pick(game)
            if move is None:
                break
            game.apply(move)
        if got is not None:
            roots.append((seed, got))
        seed += 1
    if len(roots) != target:
        raise RuntimeError(f"got {len(roots)} roots")
    return roots


def make_agent(seed, *, terminal, args=None):
    kwargs = {}
    if args is not None:
        kwargs = dict(
            terminal_rollout_bagless_candidates=args.bagless_candidates,
            terminal_rollout_bagless_opponent_replies=args.opponent_replies,
            terminal_rollout_bagless_opponent_reply_aggregate=args.aggregate,
        )
    return SearchAgent(
        seed=seed, candidates=6, trials=4, rollout_depth=1,
        rollout_depth_ms_cap=2500.0, exact_endgame=True,
        exact_endgame_tile_threshold=6, candidate_pool="equity",
        reply_eval="max_score", rollout_utility="legacy",
        reject_score_sacrifice_override=True, total_decision_deadline_ms=2000.0,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
        terminal_rollout_eval=terminal,
        **kwargs,
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--roots', type=int, default=128)
    ap.add_argument('--seed-start', type=int, default=936000000)
    ap.add_argument('--eval-base', type=int, default=936100000)
    ap.add_argument('--agent-seed-base', type=int, default=936300000)
    ap.add_argument('--bagless-candidates', type=int, default=24)
    ap.add_argument('--opponent-replies', type=int, default=1)
    ap.add_argument('--aggregate', default='min')
    ap.add_argument('--out', type=Path, default=TEMP / 'terminal_rollout_engine_bag0.json')
    args = ap.parse_args()
    lex = Lexicon(default_lexicon_path().read_text(encoding='utf-8').splitlines(), name='NWL23', path=default_lexicon_path())
    m1381.LEXICON = lex; m1381.terminal.LEXICON = lex
    m1381.terminal.native_topk_static_equity = native_topk_static_equity
    _ensure_trie(lex)
    warm = Game.new(lex, seed=args.seed_start - 1000)
    warm.apply(P.GreedyAgent().choose(warm.public_view()))
    P.make_champion(args.agent_seed_base - 1).choose(warm.public_view())
    t0 = time.perf_counter()
    roots = collect_bag0_roots(lex, args.roots, args.seed_start)
    root_s = time.perf_counter() - t0
    print(json.dumps({'roots_collected': len(roots), 'root_collect_s': round(root_s, 1)}), flush=True)
    rows = []; changed = 0; over = 0; neg = 0
    for idx, (rseed, view) in enumerate(roots):
        actor = int(view.player)
        control = P.make_champion(args.agent_seed_base + idx).choose(view)
        t = time.perf_counter()
        agent = make_agent(args.agent_seed_base + idx, terminal=True, args=args)
        candidate = agent.choose(view)
        wall = (time.perf_counter() - t) * 1000.0
        stats = agent.last_stats
        assert stats is not None and stats.terminal_rollout_active
        assert stats.terminal_rollout_worlds_completed == 1
        assert agent.cumulative_terminal_rollout_decisions == 1
        ev_mp = []; ev_sp = []
        wseed = args.eval_base + idx
        for mv in (control, candidate):
            g = make_public_world(view, wseed); g.apply(mv)
            sc = finish_terminal_world(g)
            diff = int(sc[actor] - sc[1 - actor])
            ev_mp.append(P.wdl_from_diff(diff)); ev_sp.append(float(diff))
        dmp = ev_mp[1] - ev_mp[0]; dsp = ev_sp[1] - ev_sp[0]
        ch = P.move_key(candidate) != P.move_key(control)
        changed += int(ch); over += int(wall > 2000.0); neg += int(dsp < -1e-9)
        rows.append({
            'root_index': idx, 'seed': rseed, 'changed': bool(ch),
            'control_mp': ev_mp[0], 'candidate_mp': ev_mp[1], 'dmp': dmp,
            'control_spread': ev_sp[0], 'candidate_spread': ev_sp[1], 'dspread': dsp,
            'wall_ms': round(wall, 2), 'overrun_ms': round(stats.decision_deadline_overrun_ms, 3),
            'worlds_completed': int(stats.terminal_rollout_worlds_completed),
            'selected_index': stats.terminal_rollout_selected_index,
            'candidates': int(stats.terminal_rollout_candidates),
            'fallback': bool(stats.terminal_rollout_fallback),
        })
        if (idx + 1) % 32 == 0:
            print(json.dumps({'progress': idx + 1, 'changed': changed,
                              'wall_mean_ms': round(statistics.fmean(r['wall_ms'] for r in rows), 1)}), flush=True)

    def boot(vals, seed=936999999, draws=20000):
        rng = random.Random(seed); n = len(vals)
        arr = sorted(statistics.fmean(vals[rng.randrange(n)] for _ in range(n)) for _ in range(draws))
        return [arr[int(0.025 * draws)], arr[int(0.975 * draws)]]

    dmp = [r['dmp'] for r in rows]; dsp = [r['dspread'] for r in rows]
    walls = sorted(r['wall_ms'] for r in rows)
    summary = {
        'roots': len(rows), 'changed': changed,
        'delta_mp_mean': statistics.fmean(dmp), 'delta_mp_ci95': boot(dmp),
        'delta_spread_mean': statistics.fmean(dsp), 'delta_spread_ci95': boot(dsp),
        'negative_spread_changes': neg,
        'wall_ms_mean': statistics.fmean(walls), 'wall_ms_p95': walls[int(0.95 * (len(walls) - 1))],
        'wall_ms_max': max(walls), 'over_2000ms': over,
        'all_active': all(r['worlds_completed'] == 1 for r in rows),
        'fallbacks': sum(r['fallback'] for r in rows),
        'root_collect_s': round(root_s, 1), 'elapsed_s': round(time.perf_counter() - t0, 1),
        'official_seeds_used': False, 'strength_inference_permitted': False,
    }
    cfg = {k: (str(v) if isinstance(v, Path) else v) for k, v in vars(args).items()}
    args.out.write_text(json.dumps({'schema': 'mitsake-terminal-rollout-engine-bag0-probe/v1',
                                    'config': cfg, 'summary': summary, 'rows': rows}, indent=2), encoding='utf-8')
    print(json.dumps({'written': str(args.out), 'summary': summary}, indent=2), flush=True)


if __name__ == '__main__':
    main()
