import argparse, json, math, random, statistics, sys, time
from pathlib import Path

TEMP = Path(r"C:\Users\abdul\AppData\Local\Temp\opencode")
ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "mitsake"), str(ROOT / "mitsake" / "scripts"),
                str(ROOT / "training"), str(ROOT / "docs/research/tools")]
import premove_leaf_action_probe as P
import m1381_empirical_wdl_objective as m1381
from scrabble_engine.endgame import game_from_public_view
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon, default_lexicon_path
from scrabble_engine.native_bridge import (
    _ensure_trie, native_rank_search_candidates, native_prove_endgame_outcome_bounded,
    native_topk_static_equity,
)
from scrabble_engine.terminal_rollout import make_public_world, finish_terminal_world


def collect_roots(lex, target, seed_start):
    roots = []; seed = seed_start
    while len(roots) < target and seed < seed_start + 4000:
        game = Game.new(lex, seed=seed); got = None
        for _ in range(90):
            if game.over: break
            view = game.public_view(); bag = int(view.bag_count)
            total = len(view.rack) + int(view.opponent_rack_size)
            margin = int(view.scores[view.player] - view.scores[1-view.player])
            if bag == 0:
                if total < 7: break
                if total <= 10 and abs(margin) <= 30:
                    got = view
                break
            ranked = native_rank_search_candidates(view, candidates=1, candidate_pool="equity")
            if not ranked: break
            game.apply(ranked[0])
        if got is not None: roots.append((seed, got))
        seed += 1
    if len(roots) != target: raise RuntimeError(f"got {len(roots)} roots")
    return roots


def child_category(child, actor, budget_ms):
    if child.over:
        diff = int(child.scores[actor] - child.scores[1-actor])
        return (1 if diff > 0 else 0 if diff == 0 else -1), 0.0
    cat, nodes, complete, elapsed = native_prove_endgame_outcome_bounded(
        child, root_player=actor, time_budget_ms=budget_ms, max_rack_tiles=10
    )
    return (int(cat) if complete and cat is not None else None), float(elapsed)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--roots', type=int, default=32)
    ap.add_argument('--seed-start', type=int, default=952000000)
    ap.add_argument('--candidate-budget-ms', type=int, default=180)
    ap.add_argument('--reference-budget-ms', type=int, default=900)
    ap.add_argument('--out', type=Path, default=TEMP / 'bag0_exact_wdl_candidates.json')
    args = ap.parse_args()
    lex = Lexicon(default_lexicon_path().read_text(encoding='utf-8').splitlines(), name='NWL23', path=default_lexicon_path())
    m1381.LEXICON = lex; m1381.terminal.LEXICON = lex; m1381.terminal.native_topk_static_equity = native_topk_static_equity
    _ensure_trie(lex)
    t0 = time.perf_counter(); roots = collect_roots(lex, args.roots, args.seed_start)
    print(json.dumps({'roots': len(roots), 'root_s': round(time.perf_counter()-t0,1)}), flush=True)
    rows = []
    for idx, (rseed, view) in enumerate(roots):
        actor = int(view.player)
        control = P.make_champion(952300000 + idx).choose(view)
        moves = list(native_rank_search_candidates(view, candidates=6, candidate_pool='equity'))
        if all(P.move_key(control) != P.move_key(m) for m in moves): moves.append(control)
        ctrl_idx = next(i for i, m in enumerate(moves) if P.move_key(m) == P.move_key(control))
        tsel = time.perf_counter(); cats = []; proof_ms = []
        for mv in moves:
            ch = game_from_public_view(view); ch.apply(mv)
            cat, ms = child_category(ch, actor, args.candidate_budget_ms)
            cats.append(cat); proof_ms.append(ms)
        sel_wall = (time.perf_counter() - tsel) * 1000.0
        # choose best proven category if any, tie by earlier equity index; otherwise control
        best_idx = ctrl_idx; best_cat = cats[ctrl_idx]
        for i, cat in enumerate(cats):
            if cat is not None and (best_cat is None or cat > best_cat):
                best_idx, best_cat = i, cat
        # reference categories for control and selected action using generous budget
        refs = []
        for aidx in (ctrl_idx, best_idx):
            g = game_from_public_view(view); g.apply(moves[aidx])
            cat, _ = child_category(g, actor, args.reference_budget_ms)
            refs.append(cat)
        # static deterministic terminal proxy for completeness
        g0 = make_public_world(view, 952100000 + idx); g0.apply(moves[ctrl_idx]); s0 = finish_terminal_world(g0)
        g1 = make_public_world(view, 952100000 + idx); g1.apply(moves[best_idx]); s1 = finish_terminal_world(g1)
        d_sp = float((s1[actor]-s1[1-actor]) - (s0[actor]-s0[1-actor]))
        ref_delta = None if refs[0] is None or refs[1] is None else int(refs[1] - refs[0])
        rows.append({
            'root_index': idx, 'seed': rseed, 'margin': int(view.scores[actor]-view.scores[1-actor]),
            'n_candidates': len(moves), 'control_idx': ctrl_idx, 'selected_idx': best_idx,
            'changed': bool(P.move_key(moves[best_idx]) != P.move_key(control)),
            'candidate_categories': cats, 'proof_ms': proof_ms,
            'selected_cat': cats[best_idx], 'control_cat_candidate_budget': cats[ctrl_idx],
            'reference_control_cat': refs[0], 'reference_selected_cat': refs[1],
            'reference_wdl_delta': ref_delta, 'static_spread_delta': d_sp,
            'selection_wall_ms': round(sel_wall, 2),
        })
        if (idx+1) % 8 == 0:
            print(json.dumps({'progress': idx+1, 'elapsed_s': round(time.perf_counter()-t0,1)}), flush=True)

    def boot(vals, seed=952999999, draws=20000):
        if not vals: return None
        rng = random.Random(seed); n = len(vals)
        a = sorted(statistics.fmean(vals[rng.randrange(n)] for _ in range(n)) for _ in range(draws))
        return [a[int(0.025*draws)], a[int(0.975*draws)]]

    changed = sum(r['changed'] for r in rows)
    resolved = [r for r in rows if r['reference_wdl_delta'] is not None]
    deltas = [r['reference_wdl_delta'] for r in resolved]
    spread_deltas = [r['static_spread_delta'] for r in rows]
    walls = sorted(r['selection_wall_ms'] for r in rows)
    summary = {
        'roots': len(rows), 'changed': changed,
        'reference_wdl_resolved': len(resolved), 'reference_wdl_delta_mean': statistics.fmean(deltas) if deltas else None,
        'reference_wdl_delta_ci95': boot(deltas), 'reference_wdl_positive': sum(1 for x in deltas if x>0),
        'reference_wdl_negative': sum(1 for x in deltas if x<0),
        'static_spread_delta_mean': statistics.fmean(spread_deltas), 'static_spread_delta_ci95': boot(spread_deltas),
        'selection_wall_ms_mean': statistics.fmean(walls), 'selection_wall_ms_p95': walls[int(0.95*(len(walls)-1))],
        'selection_wall_ms_max': max(walls), 'over_2000ms': sum(w>2000 for w in walls),
        'complete_candidates_total': sum(sum(1 for c in r['candidate_categories'] if c is not None) for r in rows),
        'candidate_attempts_total': sum(len(r['candidate_categories']) for r in rows),
        'elapsed_s': round(time.perf_counter()-t0,1), 'official_seeds_used': False,
    }
    out = {'schema':'mitsake-bag0-exact-wdl-candidates-probe/v1',
           'config':{'roots':args.roots,'seed_start':args.seed_start,'candidate_budget_ms':args.candidate_budget_ms,'reference_budget_ms':args.reference_budget_ms},
           'summary':summary,'rows':rows}
    args.out.write_text(json.dumps(out,indent=2),encoding='utf-8')
    print(json.dumps({'written':str(args.out),'summary':summary},indent=2), flush=True)


if __name__ == '__main__':
    main()
