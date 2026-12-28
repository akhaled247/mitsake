import json, math, random, statistics, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
TEMP = Path(r"C:\Users\abdul\AppData\Local\Temp\opencode")
sys.path[:0] = [str(ROOT / "mitsake"), str(ROOT / "mitsake" / "scripts"),
                str(ROOT / "training"), str(ROOT / "docs/research/tools"), str(TEMP)]

_LEX = None

def _init_worker():
    global _LEX
    if _LEX is not None:
        return
    from scrabble_engine.lexicon import Lexicon, default_lexicon_path
    from scrabble_engine.native_bridge import _ensure_trie
    lex = Lexicon(default_lexicon_path().read_text(encoding="utf-8").splitlines(), name="NWL23", path=default_lexicon_path())
    _ensure_trie(lex)
    _LEX = lex

def _collect_chunk(args):
    seed_start, seed_end, target, min_total, max_total, margin_limit = args
    _init_worker()
    from scrabble_engine.game import Game
    from scrabble_engine.native_bridge import native_rank_search_candidates
    from scrabble_engine.m692_public_data import serialize_view
    lex = _LEX
    roots = []
    seed = seed_start
    t0 = time.perf_counter()
    while seed < seed_end and len(roots) < target:
        game = Game.new(lex, seed=seed)
        got = None
        for _ in range(90):
            if game.over:
                break
            view = game.public_view()
            bag = int(view.bag_count)
            total = len(view.rack) + int(view.opponent_rack_size)
            margin = int(view.scores[view.player] - view.scores[1 - view.player])
            if bag == 0:
                if total < min_total:
                    break
                if total <= max_total and abs(margin) <= margin_limit:
                    got = view
                break
            ranked = native_rank_search_candidates(view, candidates=1, candidate_pool="equity")
            if not ranked:
                break
            game.apply(ranked[0])
        if got is not None:
            roots.append((seed, serialize_view(got)))
        seed += 1
    return roots, round(time.perf_counter() - t0, 1)

def _prove_category(view_data, move, actor, budget_ms):
    _init_worker()
    from scrabble_engine.endgame import game_from_public_view
    from scrabble_engine.native_bridge import native_prove_endgame_outcome_bounded
    g = game_from_public_view(_deserialize(view_data))
    g.apply(move)
    if g.over:
        diff = int(g.scores[actor] - g.scores[1 - actor])
        return (1 if diff > 0 else 0 if diff == 0 else -1), 0.0, 0, True
    cat, nodes, complete, elapsed = native_prove_endgame_outcome_bounded(
        g, root_player=actor, time_budget_ms=budget_ms, max_rack_tiles=10
    )
    return (int(cat) if complete and cat is not None else None), float(elapsed), int(nodes), False

def _deserialize(data):
    from scrabble_engine.m692_public_data import deserialize_view
    return deserialize_view(data, _LEX)

def _eval_root(args):
    idx, seed, view_data, cand_budget, ref_budget = args
    _init_worker()
    from scrabble_engine.endgame import game_from_public_view
    from scrabble_engine.native_bridge import native_rank_search_candidates
    from scrabble_engine.terminal_rollout import make_public_world, finish_terminal_world
    import premove_leaf_action_probe as P
    lex = _LEX
    view = _deserialize(view_data)
    actor = int(view.player)
    control = P.make_champion(964300000 + idx).choose(view)
    t0 = time.perf_counter()
    moves = list(native_rank_search_candidates(view, candidates=6, candidate_pool="equity"))
    if all(P.move_key(control) != P.move_key(m) for m in moves):
        moves.append(control)
    ctrl_idx = next(i for i, m in enumerate(moves) if P.move_key(m) == P.move_key(control))
    cats = []; proof_elapsed = []; proof_nodes = []; proof_complete = []
    for mv in moves:
        cat, elapsed, nodes, coarse = _prove_category(view_data, mv, actor, cand_budget)
        cats.append(cat); proof_elapsed.append(round(elapsed, 2)); proof_nodes.append(nodes)
        proof_complete.append(cat is not None)
    ctrl_cat = cats[ctrl_idx]
    sel_idx = ctrl_idx
    if ctrl_cat != 1:
        wins = [i for i, c in enumerate(cats) if c == 1]
        if wins:
            sel_idx = wins[0]
        elif ctrl_cat == -1:
            draws = [i for i, c in enumerate(cats) if c == 0]
            if draws:
                sel_idx = draws[0]
    sel_wall = (time.perf_counter() - t0) * 1000.0
    changed = bool(P.move_key(moves[sel_idx]) != P.move_key(control))
    # reference categories
    ref_ctrl, ref_ctrl_ms, ref_ctrl_nodes, _ = _prove_category(view_data, moves[ctrl_idx], actor, ref_budget)
    if sel_idx == ctrl_idx:
        ref_sel, ref_sel_ms = ref_ctrl, 0.0
    else:
        ref_sel, ref_sel_ms, ref_sel_nodes, _ = _prove_category(view_data, moves[sel_idx], actor, ref_budget)
    # static deterministic terminal proxy
    wseed = 964100000 + idx
    g0 = make_public_world(view, wseed); g0.apply(moves[ctrl_idx]); sc0 = finish_terminal_world(g0)
    g1 = make_public_world(view, wseed); g1.apply(moves[sel_idx]); sc1 = finish_terminal_world(g1)
    sp0 = float(sc0[actor] - sc0[1 - actor]); sp1 = float(sc1[actor] - sc1[1 - actor])
    dsp = float(sp1 - sp0)
    mp0 = 1.0 if sp0 > 0 else 0.5 if sp0 == 0 else 0.0
    mp1 = 1.0 if sp1 > 0 else 0.5 if sp1 == 0 else 0.0
    wdl_delta = None if ref_ctrl is None or ref_sel is None else int(ref_sel - ref_ctrl)
    return {
        "root_index": idx, "seed": seed, "margin": int(view.scores[actor] - view.scores[1 - actor]),
        "tiles": len(view.rack) + int(view.opponent_rack_size),
        "n_candidates": len(moves), "ctrl_idx": ctrl_idx, "selected_idx": sel_idx,
        "changed": changed, "candidate_categories": cats,
        "candidate_proofs_complete": sum(proof_complete), "candidate_attempts": len(moves),
        "candidate_proof_elapsed_ms": proof_elapsed, "candidate_proof_nodes": proof_nodes,
        "selected_cat": cats[sel_idx], "ctrl_cat": ctrl_cat,
        "reference_control_cat": ref_ctrl, "reference_selected_cat": ref_sel,
        "reference_control_elapsed_ms": round(ref_ctrl_ms, 2), "reference_selected_elapsed_ms": round(ref_sel_ms, 2),
        "reference_wdl_delta": wdl_delta,
        "static_mp_control": mp0, "static_mp_selected": mp1, "static_mp_delta": mp1 - mp0,
        "static_spread_control": sp0, "static_spread_selected": sp1, "static_spread_delta": dsp,
        "selection_wall_ms": round(sel_wall, 2),
        "root_wall_ms": round(sel_wall + ref_ctrl_ms + ref_sel_ms, 2),
    }

def _boot(vals, seed, draws=20000):
    if not vals:
        return None
    rng = random.Random(seed); n = len(vals)
    arr = sorted(statistics.fmean(vals[rng.randrange(n)] for _ in range(n)) for _ in range(draws))
    return [arr[int(0.025 * draws)], arr[int(0.975 * draws)]]

def main():
    total_roots = int(sys.argv[1]) if len(sys.argv) > 1 else 128
    seed_base = int(sys.argv[2]) if len(sys.argv) > 2 else 963000000
    cand_budget = int(sys.argv[3]) if len(sys.argv) > 3 else 2000
    ref_budget = int(sys.argv[4]) if len(sys.argv) > 4 else 3000
    n_workers_collect = 8
    n_workers_eval = int(sys.argv[5]) if len(sys.argv) > 5 else 8
    t0 = time.perf_counter()
    per_worker = math.ceil(total_roots / n_workers_collect)
    collect_args = []
    width = 5000
    for k in range(n_workers_collect):
        collect_args.append((seed_base + k * width, seed_base + (k + 1) * width, per_worker, 7, 10, 30))
    all_roots = []
    with ProcessPoolExecutor(max_workers=n_workers_collect, initializer=_init_worker) as ex:
        futs = [ex.submit(_collect_chunk, a) for a in collect_args]
        for k, fut in enumerate(as_completed(futs)):
            roots, elapsed = fut.result()
            all_roots.extend(roots)
            print(json.dumps({"phase": "collect", "worker_done": k + 1, "roots": len(roots), "worker_s": elapsed,
                              "total_roots": len(all_roots)}), flush=True)
    all_roots.sort(key=lambda x: x[0])
    if len(all_roots) < total_roots:
        raise RuntimeError(f"only collected {len(all_roots)} roots, wanted {total_roots}")
    all_roots = all_roots[:total_roots]
    print(json.dumps({"phase": "collected", "roots": len(all_roots), "elapsed_s": round(time.perf_counter() - t0, 1),
                      "seed_min": all_roots[0][0], "seed_max": all_roots[-1][0]}), flush=True)
    eval_args = [(i, seed, view_data, cand_budget, ref_budget) for i, (seed, view_data) in enumerate(all_roots)]
    rows = []
    with ProcessPoolExecutor(max_workers=n_workers_eval, initializer=_init_worker) as ex:
        futs = [ex.submit(_eval_root, a) for a in eval_args]
        for k, fut in enumerate(as_completed(futs)):
            rows.append(fut.result())
            if (k + 1) % 16 == 0:
                print(json.dumps({"phase": "eval", "done": k + 1, "elapsed_s": round(time.perf_counter() - t0, 1)}), flush=True)
    rows.sort(key=lambda r: r["root_index"])
    attempts = sum(r["candidate_attempts"] for r in rows)
    completed = sum(r["candidate_proofs_complete"] for r in rows)
    resolved = [r for r in rows if r["reference_wdl_delta"] is not None]
    wdl = [r["reference_wdl_delta"] for r in resolved]
    static_mp = [r["static_mp_delta"] for r in rows]
    static_sp = [r["static_spread_delta"] for r in rows]
    walls = sorted(r["selection_wall_ms"] for r in rows)
    root_walls = sorted(r["root_wall_ms"] for r in rows)
    proof_times = sorted(x for r in rows for x in r["candidate_proof_elapsed_ms"])
    summary = {
        "roots": len(rows),
        "candidate_proofs_completed": completed,
        "candidate_proof_attempts": attempts,
        "candidate_proof_coverage": completed / attempts if attempts else None,
        "reference_wdl_resolved": len(resolved),
        "reference_wdl_resolution_rate": len(resolved) / len(rows),
        "reference_wdl_unresolved": len(rows) - len(resolved),
        "changed": sum(1 for r in rows if r["changed"]),
        "reference_wdl_delta_mean": statistics.fmean(wdl) if wdl else None,
        "reference_wdl_delta_ci95": _boot(wdl, 964999999),
        "reference_wdl_positive": sum(1 for x in wdl if x > 0),
        "reference_wdl_negative": sum(1 for x in wdl if x < 0),
        "static_mp_delta_mean": statistics.fmean(static_mp),
        "static_mp_delta_ci95": _boot(static_mp, 964999998),
        "static_spread_delta_mean": statistics.fmean(static_sp),
        "static_spread_delta_ci95": _boot(static_sp, 964999997),
        "selection_wall_ms_mean": statistics.fmean(walls),
        "selection_wall_ms_p95": walls[int(0.95 * (len(walls) - 1))],
        "selection_wall_ms_max": max(walls),
        "root_wall_ms_p95": root_walls[int(0.95 * (len(root_walls) - 1))],
        "root_wall_ms_max": max(root_walls),
        "candidate_proof_ms_mean": statistics.fmean(proof_times),
        "candidate_proof_ms_max": max(proof_times),
        "elapsed_s": round(time.perf_counter() - t0, 1),
        "official_seeds_used": False,
        "strength_inference_permitted": False,
    }
    out = {"schema": "mitsake-bag0-exact-wdl-retry/v1",
           "config": {"roots": total_roots, "seed_base": seed_base, "candidate_budget_ms": cand_budget,
                      "reference_budget_ms": ref_budget, "collect_workers": n_workers_collect,
                      "eval_workers": n_workers_eval, "concurrency": "multiprocessing"},
           "summary": summary, "rows": rows}
    out_path = TEMP / f"bag0_wdl_retry_{total_roots}.json"
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps({"written": str(out_path), "summary": summary}, indent=2), flush=True)

if __name__ == "__main__":
    main()
