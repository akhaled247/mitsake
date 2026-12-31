"""M2b Step 0 D3: teacher split-half reliability + oracle headroom probe.

150 positions sampled deterministically (stride) from M1 TRAIN split.
Views reconstructed by replaying each source game with the frozen
generation logic (m1_generate._play_game with SNAP_P temporarily 1.0 in
this process is NOT used; instead we replay the game directly with the
same archetype choosers by importing the generation module and calling
its internal game loop pieces through _play_game with snapshots at the
needed plies -- see _replay_views).

Candidates per position (K_probe=8): static top-6 plays + best legal
exchange (bag>=7, else static rank-7) + pass. Teacher T2: apply candidate,
deterministic max-score opponent reply (native_best_play on the simulated
opponent rack), then static-equity continuation to terminal
(finish_terminal_world). W=8 worlds common across candidates (CRN);
split-half = worlds 0-3 vs 4-7 top-1 agreement. Oracle spread regret vs
tuned classical (M2 SPSA weights) with position bootstrap CI.
Train split only -- test split is never read.
"""
from __future__ import annotations

import importlib.util
import json
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "mitsake"))
spec = importlib.util.spec_from_file_location("gen", ROOT / "docs" / "research" / "architecture" / "tools" / "m1_generate.py")
gen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)

from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.native_bridge import _ensure_trie, native_best_play, native_rank_search_candidates  # noqa: E402
from scrabble_engine.moves import Move  # noqa: E402
from scrabble_engine.terminal_rollout import finish_terminal_world, make_public_world  # noqa: E402

ARCH = ROOT / "docs" / "research" / "architecture"
OUT = ARCH / "M2B_D3.json"
WORLD_BASE = 1879500001
N_POS = 150


def _lexicon():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    ensure_rust_klv2(lex.name)
    return lex


def _replay_views(seed, target_plies):
    """Replay generation for one seed; return {ply: view} at target plies (actor matches by construction of targets)."""
    gen.SNAP_P = 1.0  # capture every classical decision in this replay process
    r = gen._play_game((seed, gen._game_type(gen.random.Random(seed ^ 0x51))))
    by_ply = {}
    for s in r["snapshots"]:
        by_ply.setdefault(int(s["ply"]), s)
    lex = _lexicon()
    out = {}
    for ply in target_plies:
        if ply in by_ply:
            out[ply] = gen.deserialize_view(by_ply[ply]["view"], lex)
    return out


def _candidates8(view):
    ranked = [m for m in native_rank_search_candidates(view, candidates=50, candidate_pool="equity") if m.kind == "play"]
    seen, out = set(), []
    def add(m):
        k = gen._move_key(m)
        if k not in seen:
            seen.add(k); out.append(m)
    for m in ranked[:6]:
        add(m)
    exch = gen._best_exchange(view)
    if exch is not None:
        add(exch)
    add(Move(kind="pass"))
    for m in ranked[6:]:
        if len(out) >= 8:
            break
        add(m)
    return out[:8]


def _t2_spread(view, move, ws, actor):
    g = make_public_world(view, ws)
    g.apply(move)
    if not g.over:
        opp = g.public_view()
        rep = native_best_play(opp.board, opp.rack, opp.lexicon).best
        if rep is None:
            from scrabble_engine.terminal_rollout import static_equity_continuation
            rep = static_equity_continuation(g)
        g.apply(rep)
    sc = finish_terminal_world(g)
    return float(sc[actor] - sc[1 - actor])


def _task(args):
    pos_index, seed, ply, w_spsa = args
    lex = _lexicon()
    views = _replay_views(seed, [ply])
    view = views.get(ply)
    if view is None:
        return {"pos_index": pos_index, "invalid": True, "reason": "ply not in replayed snapshots"}
    actor = int(view.player)
    cands = _candidates8(view)
    if not cands:
        return {"pos_index": pos_index, "invalid": True, "reason": "no candidates"}
    worlds = [WORLD_BASE + pos_index * 8 + w for w in range(8)]
    per_cand = []  # list per candidate of 8 spreads
    for m in cands:
        per_cand.append([_t2_spread(view, m, ws, actor) for ws in worlds])
    means = [statistics.fmean(s) for s in per_cand]
    half1 = [statistics.fmean(s[:4]) for s in per_cand]
    half2 = [statistics.fmean(s[4:]) for s in per_cand]
    top1_h1 = int(np.argmax(half1)); top1_h2 = int(np.argmax(half2))
    # tuned classical pick: SPSA weights over [equity/50, score/50, leave_after/20, bias]
    idxmap = gen.ACTION_FEATURES.index("equity/50"), gen.ACTION_FEATURES.index("score/50"), gen.ACTION_FEATURES.index("leave_after/20")
    # ACTION_FEATURES in m1_generate differ from M2 feature order; use gen._action_features directly
    feats = [gen._action_features(view, m) for m in cands]
    # gen ACTION_FEATURES: [is_play,is_pass,is_exchange,equity/50,score/50,tiles,bingo,exch_size,leave_after/20,...]
    spsa_scores = []
    for f in feats:
        spsa_scores.append(float(w_spsa[0] * f[3] + w_spsa[1] * f[4] + w_spsa[2] * f[8] + w_spsa[3] * 1.0))
    tuned_pick = int(np.argmax(spsa_scores))
    oracle_pick = int(np.argmax(means))
    return {"pos_index": pos_index, "seed": seed, "ply": ply, "invalid": False,
            "k": len(cands), "agree": bool(top1_h1 == top1_h2),
            "oracle_spread": float(means[oracle_pick]), "tuned_spread": float(means[tuned_pick]),
            "regret_gain": float(means[oracle_pick] - means[tuned_pick])}


def main() -> None:
    cpu0 = time.process_time(); wall0 = time.perf_counter()
    z = np.load(ARCH / "m1_labels.npz", allow_pickle=False)
    tr_idx = np.where(z["split_code"] == 0)[0]
    stride = max(1, len(tr_idx) // N_POS)
    chosen = tr_idx[::stride][:N_POS]
    res = json.loads((ARCH / "M2_RESULTS.json").read_text(encoding="utf-8"))
    w_spsa = res["spsa_tuned_weights"]
    tasks = [(int(k), int(z["game_seed"][i]), int(z["ply"][i]), w_spsa) for k, i in enumerate(chosen)]
    rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_task, t) for t in tasks]):
            rows.append(f.result())
    rows.sort(key=lambda r: r["pos_index"])
    valid = [r for r in rows if not r.get("invalid")]
    agree = float(np.mean([1.0 if r["agree"] else 0.0 for r in valid])) if valid else None
    gains = np.array([r["regret_gain"] for r in valid])
    rng = np.random.default_rng(1879500009)
    boots = []
    for _ in range(2000):
        boots.append(float(np.mean(rng.choice(gains, size=len(gains), replace=True))))
    ci = [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))] if len(gains) else None
    mean_gain = float(np.mean(gains)) if len(gains) else None
    go = bool(agree is not None and agree >= 0.70 and mean_gain is not None and mean_gain >= 2.0 and ci and ci[0] > 0)
    out = {
        "schema": "mitsake-m2b-d3/v1",
        "positions_requested": N_POS, "positions_valid": len(valid),
        "invalid": [r for r in rows if r.get("invalid")],
        "split_half_top1_agreement": agree,
        "oracle_spread_regret_gain_mean": mean_gain,
        "oracle_spread_regret_gain_ci95_position_boot": ci,
        "go_threshold": {"agreement_ge_0.70": bool(agree is not None and agree >= 0.70),
                         "regret_ge_2_and_ci_lower_gt_0": bool(mean_gain is not None and mean_gain >= 2.0 and ci and ci[0] > 0)},
        "GO_to_step1_consideration": go,
        "cpu_seconds_process_time_parent": float(time.process_time() - cpu0),
        "wall_seconds": float(time.perf_counter() - wall0),
        "rows": valid,
    }
    (ARCH / "M2B_D3.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=2))


if __name__ == "__main__":
    main()
