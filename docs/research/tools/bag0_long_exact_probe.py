import json, math, random, statistics, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TEMP = Path(r"C:\Users\abdul\AppData\Local\Temp\opencode")
sys.path[:0] = [str(ROOT / "mitsake"), str(ROOT / "mitsake" / "scripts"),
                str(ROOT / "training"), str(ROOT / "docs/research/tools")]
import premove_leaf_action_probe as P
from scrabble_engine.endgame import game_from_public_view
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon, default_lexicon_path
from scrabble_engine.moves import pass_move
from scrabble_engine.native_bridge import (
    _ensure_trie, native_rank_search_candidates, native_solve_exact_fast_bounded,
    native_solve_exact_bounded, native_topk_static_equity,
)


def collect_roots(lex, target, seed_start, min_total=7, max_total=10):
    roots = []; seed = seed_start
    while len(roots) < target and seed < seed_start + 5000:
        game = Game.new(lex, seed=seed); got = None
        for _ in range(90):
            if game.over: break
            view = game.public_view(); b = int(view.bag_count)
            total = len(view.rack) + int(view.opponent_rack_size)
            if b == 0:
                if total < min_total: break
                if total <= max_total: got = view
                break
            r = native_rank_search_candidates(view, candidates=1, candidate_pool='equity')
            if not r: break
            game.apply(r[0])
        if got is not None: roots.append((seed, got))
        seed += 1
    if len(roots) != target: raise RuntimeError(f"got {len(roots)}")
    return roots


def sign(x):
    return (x > 0) - (x < 0)


def main():
    roots_n = int(sys.argv[1]) if len(sys.argv) > 1 else 24
    seed_start = int(sys.argv[2]) if len(sys.argv) > 2 else 959000000
    budget_ms = int(sys.argv[3]) if len(sys.argv) > 3 else 5000
    min_total = int(sys.argv[4]) if len(sys.argv) > 4 else 7
    max_total = int(sys.argv[5]) if len(sys.argv) > 5 else 10
    lex = Lexicon(default_lexicon_path().read_text(encoding='utf-8').splitlines(), name='NWL23', path=default_lexicon_path())
    _ensure_trie(lex)
    warm = Game.new(lex, seed=seed_start-1000)
    warm.apply(P.GreedyAgent().choose(warm.public_view()))
    P.make_champion(seed_start-1).choose(warm.public_view())
    t0 = time.perf_counter(); roots = collect_roots(lex, roots_n, seed_start, min_total, max_total); root_s = time.perf_counter()-t0
    print(json.dumps({'roots': len(roots), 'root_s': round(root_s,1), 'budget_ms': budget_ms, 'tile_range':[min_total,max_total]}), flush=True)
    rows = []
    for idx, (rseed, view) in enumerate(roots):
        actor = int(view.player)
        # champion action
        tc = time.perf_counter(); control = P.make_champion(959300000 + idx).choose(view); control_wall = (time.perf_counter()-tc)*1000.0
        root_game = game_from_public_view(view)
        # long exact root solve
        tr = time.perf_counter()
        result, complete, solver_ms = native_solve_exact_fast_bounded(
            root_game, time_budget_ms=budget_ms, root_player=actor,
            max_rack_tiles=14, preserve_completed_root_action=False, root_order=0
        )
        root_wall = (time.perf_counter()-tr)*1000.0
        if not complete or result.move is None:
            rows.append({'root_index': idx, 'seed': rseed, 'complete': False, 'root_wall_ms': round(root_wall,2)})
            continue
        opt_move = result.move; opt_diff = int(result.score_diff)
        # champion child exact value (actor perspective)
        child = game_from_public_view(view); child.apply(control)
        if child.over:
            champ_diff = int(child.scores[actor] - child.scores[1-actor]); champ_complete = True; champ_ms = 0.0; champ_terminal = True
        else:
            cres, ccomplete, cms = native_solve_exact_fast_bounded(
                child, time_budget_ms=budget_ms, root_player=actor,
                max_rack_tiles=14, preserve_completed_root_action=False, root_order=0
            )
            champ_diff = int(cres.score_diff) if ccomplete else None
            champ_complete = bool(ccomplete); champ_ms = float(cms); champ_terminal = False
        changed = P.move_key(opt_move) != P.move_key(control)
        row = {'root_index': idx, 'seed': rseed, 'complete': True,
               'changed': bool(changed), 'opt_diff': opt_diff, 'opt_sign': sign(opt_diff),
               'root_wall_ms': round(root_wall,2), 'solver_ms': round(float(solver_ms),2),
               'control_wall_ms': round(control_wall,2),
               'champion_complete': champ_complete, 'champion_diff': champ_diff,
               'champion_sign': sign(champ_diff) if champ_diff is not None else None,
               'champion_terminal': champ_terminal, 'champion_solve_ms': round(champ_ms,2)}
        if champ_diff is not None:
            row['exact_regret'] = opt_diff - champ_diff
            row['wdl_crossing'] = bool(sign(opt_diff) != sign(champ_diff))
            row['wdl_delta'] = sign(opt_diff) - sign(champ_diff)
        rows.append(row)
        if (idx+1) % 4 == 0:
            print(json.dumps({'progress': idx+1, 'complete': sum(1 for r in rows if r.get('complete')), 'elapsed_s': round(time.perf_counter()-t0,1)}), flush=True)
    resolved = [r for r in rows if r.get('complete') and r.get('champion_diff') is not None]
    changed_res = [r for r in resolved if r['changed']]
    summary = {
        'roots_requested': roots_n, 'budget_ms': budget_ms,
        'root_exact_complete': sum(1 for r in rows if r.get('complete')),
        'was_timeout_or_fallback': sum(1 for r in rows if not r.get('complete')),
        'changed': sum(1 for r in rows if r.get('changed')),
        'resolved_both': len(resolved),
        'wdl_crossings': sum(1 for r in resolved if r['wdl_crossing']),
        'wdl_positive': sum(1 for r in resolved if r['wdl_delta']>0),
        'wdl_negative': sum(1 for r in resolved if r['wdl_delta']<0),
        'mean_exact_regret': statistics.fmean(r['exact_regret'] for r in resolved) if resolved else None,
        'changed_mean_exact_regret': statistics.fmean(r['exact_regret'] for r in changed_res) if changed_res else None,
        'root_wall_ms_mean_complete': statistics.fmean(r['root_wall_ms'] for r in rows if r.get('complete')),
        'root_wall_ms_max': max(r['root_wall_ms'] for r in rows),
        'root_wall_ms_over_2000': sum(1 for r in rows if r['root_wall_ms']>2000),
        'elapsed_s': round(time.perf_counter()-t0,1),
        'official_seeds_used': False, 'strength_inference_permitted': False,
    }
    (TEMP/'bag0_long_exact_probe.json').write_text(json.dumps({'schema':'mitsake-bag0-long-exact-probe/v1','config':{'roots':roots_n,'seed_start':seed_start,'budget_ms':budget_ms,'min_total':min_total,'max_total':max_total},'summary':summary,'rows':rows},indent=2), encoding='utf-8')
    print(json.dumps({'written':str(TEMP/'bag0_long_exact_probe.json'),'summary':summary},indent=2), flush=True)

if __name__ == '__main__':
    main()
