"""Fresh local action probe for the pre-move residual WDL evaluator leaf."""
from __future__ import annotations

import argparse, copy, hashlib, json, math, os, random, statistics, sys, time
from collections import Counter
from pathlib import Path
import numpy as np
import torch
from torch import nn

ROOT = Path(r"C:\GitHub\scrabble")
sys.path[:0] = [str(ROOT / "mitsake"), str(ROOT / "training"), str(ROOT / "mitsake" / "scripts")]
os.environ.setdefault("SCRABBLE_ENGINE", "rust")
import m1243_spatial_value as base
import m1381_empirical_wdl_objective as m1381
from scrabble_engine.agents import GreedyAgent, SearchAgent, _rank_search_candidates
from scrabble_engine.evaluate import leave_value
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon, default_lexicon_path
from scrabble_engine.moves import generate_plays, pass_move
from scrabble_engine.native_bridge import (
    _ensure_trie,
    native_best_play,
    native_topk_static_equity,
)

TEMP = Path(r"C:\Users\abdul\AppData\Local\Temp\opencode")
MODEL_PATH = ROOT / "docs/research/discovery/premove_model/premove_mlp32.pt"
VALUES = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", [1,3,3,2,1,4,2,4,1,8,5,1,3,1,1,3,10,1,1,1,1,4,4,8,4,10]))
PREMIUMS = base.PREMIUMS_FLAT
SEED_START = 917000000
SEL_WORLD_BASE = 917300000
PROXY_WORLD_BASE = 917400000
AGENT_SEED_BASE = 917200000

class ResidNet(nn.Module):
    def __init__(self, d, h=32):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(d,h), nn.GELU(), nn.Linear(h,3))
    def forward(self, x): return self.net(x)

def cdf(z): return 0.5*(1+math.erf(z/math.sqrt(2)))
def base_probs(margin, bag):
    sigma = 25.0*math.sqrt(1.0+bag/8.0)
    loss = cdf((-0.5-margin)/sigma); dc = cdf((0.5-margin)/sigma)
    p = [max(0.0,loss), max(0.0,dc-loss), max(0.0,1-dc)]
    s = sum(p); return [v/s for v in p]

def features(prev_board, rack, actor, scores, bag):
    rack = sorted(str(x).upper() for x in rack)
    leavev = float(leave_value(rack, lexicon_name="nwl23"))
    margin = float(scores[actor] - scores[1-actor]); bag = float(bag)
    sigma = 25.0*math.sqrt(1.0+bag/8.0); z = margin/sigma
    face = sum(0 if ch == "?" else VALUES[ch] for ch in rack)
    blanks = rack.count("?"); s_count = rack.count("S"); vowels = sum(ch in "AEIOU" for ch in rack)
    empties = prev_board.count(".")
    anchors = 0
    for r in range(15):
        rbase = r*15
        for c in range(15):
            i = rbase+c
            if prev_board[i] != ".": continue
            if (r>0 and prev_board[i-15]!=".") or (r<14 and prev_board[i+15]!=".") or (c>0 and prev_board[i-1]!=".") or (c<14 and prev_board[i+1]!="."):
                anchors += 1
    empty_tw = 0; empty_dw = 0
    for i,ch in enumerate(prev_board):
        if ch == ".":
            if PREMIUMS[i] == 4: empty_tw += 1
            elif PREMIUMS[i] == 3: empty_dw += 1
    occ_rows = sum(any(prev_board[r*15+c]!="." for c in range(15)) for r in range(15))
    occ_cols = sum(any(prev_board[r*15+c]!="." for r in range(15)) for c in range(15))
    return [z, margin/100.0, bag/100.0, sigma/50.0, float(bag==0), float(bag<=6), float(bag<=14),
            empties/225.0, anchors/50.0, empty_tw/8.0, empty_dw/16.0, occ_rows/15.0, occ_cols/15.0,
            len(rack)/7.0, face/40.0, leavev/20.0, float(blanks), s_count/2.0, vowels/7.0,
            len(set(rack))/7.0, scores[actor]/500.0, scores[1-actor]/500.0]

def board_text(game):
    return "".join("." if tile is None else tile.token() for row in game.board.grid for tile in row)

def move_key(move):
    return (move.kind, tuple(sorted((p.row,p.col,p.letter,bool(p.is_blank)) for p in move.placements)), tuple(sorted(move.exchange)))

def load_model():
    obj = torch.load(MODEL_PATH, map_location="cpu", weights_only=True)
    model = ResidNet(len(obj["mu"]), 32)
    model.load_state_dict(obj["state_dict"]); model.eval()
    mu = np.asarray(obj["mu"], dtype=np.float32); sd = np.asarray(obj["sd"], dtype=np.float32)
    def predict(x):
        arr = np.asarray(x, dtype=np.float32)
        z = np.clip((arr-mu)/sd, -6, 6)
        with torch.no_grad(): return torch.softmax(torch.tensor(z), dim=-1).numpy()
    return model, predict, obj

def wdl_from_diff(diff):
    return 1.0 if diff > 0 else 0.5 if diff == 0 else 0.0

def make_champion(seed):
    return SearchAgent(seed=seed, candidates=6, trials=4, rollout_depth=1, rollout_depth_ms_cap=2500.0,
        exact_endgame=True, exact_endgame_tile_threshold=6, candidate_pool="equity", reply_eval="max_score",
        rollout_utility="legacy", reject_score_sacrifice_override=True, total_decision_deadline_ms=2000.0,
        search_decision_deadline_reserve_ms=20.0, search_cooperative_movegen_deadline=True)

def collect_roots(lex, target, seed_start, min_bag, max_bag):
    greedy = GreedyAgent(); roots = []; seed = seed_start
    while len(roots) < target and seed < seed_start + 3000:
        game = Game.new(lex, seed=seed)
        got = None
        for _ in range(90):
            if game.over: break
            view = game.public_view()
            if min_bag <= int(view.bag_count) <= max_bag:
                got = view; break
            move = greedy.choose(view)
            if move is None: break
            game.apply(move)
        if got is not None: roots.append((seed, got))
        seed += 1
    if len(roots) != target: raise RuntimeError(f"got {len(roots)} roots")
    return roots

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--roots", type=int, default=96)
    parser.add_argument("--leaf-worlds", type=int, default=4)
    parser.add_argument("--proxy-worlds", type=int, default=8)
    parser.add_argument("--min-bag", type=int, default=1)
    parser.add_argument("--max-bag", type=int, default=14)
    parser.add_argument("--seed-start", type=int, default=SEED_START)
    parser.add_argument("--sel-world-base", type=int, default=SEL_WORLD_BASE)
    parser.add_argument("--proxy-world-base", type=int, default=PROXY_WORLD_BASE)
    parser.add_argument("--agent-seed-base", type=int, default=AGENT_SEED_BASE)
    parser.add_argument("--out", type=Path, default=TEMP/"premove_leaf_action_probe.json")
    args = parser.parse_args()
    lex = Lexicon(default_lexicon_path().read_text(encoding="utf-8").splitlines(), name="NWL23", path=default_lexicon_path())
    m1381.LEXICON = lex; m1381.terminal.LEXICON = lex; m1381.terminal.native_topk_static_equity = native_topk_static_equity
    _ensure_trie(lex)
    model, predict, meta = load_model()
    roots = collect_roots(lex, args.roots, args.seed_start, args.min_bag, args.max_bag)
    print(json.dumps({"roots": len(roots), "seed_min": roots[0][0], "seed_max": roots[-1][0]}), flush=True)
    # warm native model once outside roots
    warm = Game.new(lex, seed=args.seed_start-1000); warm.apply(GreedyAgent().choose(warm.public_view()))
    make_champion(args.agent_seed_base-1).choose(warm.public_view())

    rows = []; changed_guarded = 0; changed_unguarded = 0
    for idx, (seed, view) in enumerate(roots):
        actor = int(view.player)
        agent = make_champion(args.agent_seed_base + idx)
        control = agent.choose(view)
        champion_stats = agent.last_stats
        t0 = time.perf_counter()
        plays = generate_plays(view.board, view.rack, lex)
        moves = list(_rank_search_candidates(plays, view, candidates=6, candidate_pool="equity"))
        if control is not None and all(move_key(control) != move_key(m) for m in moves):
            moves.append(control)
        # Evaluate each candidate with sampled worlds + one max-score opponent reply.
        cand_values = []
        all_features = []
        leaf_positions = []
        terminal_values = {}
        for ci, move in enumerate(moves):
            vals = [0.0]*args.leaf_worlds
            for wi in range(args.leaf_worlds):
                wseed = args.sel_world_base + idx*args.leaf_worlds + wi
                game = m1381.terminal.make_world(view, wseed)
                game.apply(move)
                if game.over:
                    vals[wi] = wdl_from_diff(int(game.scores[actor]-game.scores[1-actor]))
                    continue
                opp_view = game.public_view()
                reply = native_best_play(opp_view.board, opp_view.rack, lex).best
                if reply is None:
                    reply = m1381.terminal.static_pick(game)
                game.apply(reply)
                if game.over:
                    vals[wi] = wdl_from_diff(int(game.scores[actor]-game.scores[1-actor]))
                    continue
                board = board_text(game)
                rack = ["?" if t.is_blank else t.letter for t in game.racks[actor]]
                x = features(board, rack, actor, list(game.scores), len(game.bag))
                row_i = len(all_features); all_features.append(x)
                leaf_positions.append((ci, wi, row_i))
            cand_values.append(vals)
        if all_features:
            probs = predict(all_features)
            for ci, wi, ri in leaf_positions:
                cand_values[ci][wi] = float(probs[ri, 2] + 0.5*probs[ri, 1])
        means = [statistics.fmean(v) for v in cand_values]
        best_unguarded = max(range(len(moves)), key=lambda i: (means[i], -i))
        best_guarded = best_unguarded
        if moves[best_guarded].score < int(control.score):
            best_guarded = next(i for i,m in enumerate(moves) if move_key(m)==move_key(control))
        chosen_unguarded = moves[best_unguarded]
        chosen_guarded = moves[best_guarded]
        select_wall = (time.perf_counter()-t0)*1000.0
        # paired terminal continuation proxy for guarded and unguarded candidate
        proxy_mp_d = []; proxy_sp_d = []; proxy_mp_u = []; proxy_sp_u = []
        arms = [("control", control), ("candidate", chosen_guarded)]
        if move_key(chosen_unguarded) != move_key(chosen_guarded):
            arms.append(("unguarded", chosen_unguarded))
        for wi in range(args.proxy_worlds):
            pseed = args.proxy_world_base + idx*args.proxy_worlds + wi
            vals = {}
            for arm, mv in arms:
                game = m1381.terminal.make_world(view, pseed)
                game.apply(mv)
                scores = m1381.terminal.finish(game, random.Random(pseed ^ 0x4D313438))
                diff = int(scores[actor]-scores[1-actor])
                vals[arm] = (wdl_from_diff(diff), diff)
            proxy_mp_d.append(vals["candidate"][0]-vals["control"][0])
            proxy_sp_d.append(vals["candidate"][1]-vals["control"][1])
            cu_vals = vals.get("unguarded", vals["candidate"])
            proxy_mp_u.append(cu_vals[0]-vals["control"][0])
            proxy_sp_u.append(cu_vals[1]-vals["control"][1])
        cg = move_key(chosen_guarded) != move_key(control)
        cu = move_key(chosen_unguarded) != move_key(control)
        changed_guarded += int(cg); changed_unguarded += int(cu)
        row = {
            "root_index": idx, "seed": seed, "bag": int(view.bag_count),
            "margin": int(view.scores[actor]-view.scores[1-actor]),
            "actor": actor,
            "control_score": int(control.score), "champion_selected": move_key(control),
            "candidate_count": len(moves),
            "model_means": [round(x,6) for x in means],
            "unguarded_score": int(chosen_unguarded.score),
            "guarded_score": int(chosen_guarded.score),
            "changed_unguarded": cu, "changed_guarded": cg,
            "guard_override_kept_control": (not cg and cu),
            "select_wall_ms": round(select_wall,3),
            "proxy_mp_delta": statistics.fmean(proxy_mp_d),
            "proxy_spread_delta": statistics.fmean(proxy_sp_d),
            "proxy_mp_delta_unguarded": statistics.fmean(proxy_mp_u),
            "proxy_spread_delta_unguarded": statistics.fmean(proxy_sp_u),
            "champion_wall_ms": round(float(champion_stats.rollout_elapsed_ms),3),
        }
        rows.append(row)
        print(json.dumps({"idx":idx,"seed":seed,"bag":row["bag"],"changed_g":cg,"changed_u":cu,"wall_ms":row["select_wall_ms"],"mp_d":round(row["proxy_mp_delta"],4),"sp_d":round(row["proxy_spread_delta"],2)}), flush=True)
    mp = [r["proxy_mp_delta"] for r in rows]; sp = [r["proxy_spread_delta"] for r in rows]
    mpu = [r["proxy_mp_delta_unguarded"] for r in rows]; spu = [r["proxy_spread_delta_unguarded"] for r in rows]
    rng = random.Random(917499999)
    def boot(vals):
        n=len(vals); draws=sorted(statistics.fmean(vals[rng.randrange(n)] for _ in range(n)) for _ in range(20000))
        return [draws[499],draws[19499]]
    summary = {
        "roots":len(rows),"changed_unguarded":changed_unguarded,"changed_guarded":changed_guarded,
        "guard_kept_control_count":sum(1 for r in rows if r["guard_override_kept_control"]),
        "proxy_mp_delta_mean":statistics.fmean(mp),"proxy_mp_delta_ci95":boot(mp),
        "proxy_spread_delta_mean":statistics.fmean(sp),"proxy_spread_delta_ci95":boot(sp),
        "proxy_mp_delta_unguarded_mean":statistics.fmean(mpu),"proxy_mp_delta_unguarded_ci95":boot(mpu),
        "proxy_spread_delta_unguarded_mean":statistics.fmean(spu),"proxy_spread_delta_unguarded_ci95":boot(spu),
        "select_wall_ms":{
            "mean":statistics.fmean(r["select_wall_ms"] for r in rows),
            "p95":sorted(r["select_wall_ms"] for r in rows)[int(0.95*(len(rows)-1))],
            "max":max(r["select_wall_ms"] for r in rows),
        },
        "selection_worlds":args.leaf_worlds,"proxy_worlds":args.proxy_worlds,
        "official_seeds_used":False,"strength_inference_permitted":False,
    }
    meta_info = {k: meta[k] for k in ("feature_names", "seed", "epochs", "train_rows")}
    out = {"schema":"mitsake-premove-leaf-action-probe/v1","stage":"exploration_mechanism_development",
           "claim_scope":"local_proxy_development_no_official_seeds_no_strength_claim",
           "model":str(MODEL_PATH),"model_meta":meta_info,"config":{
               "roots":args.roots,"leaf_worlds":args.leaf_worlds,"proxy_worlds":args.proxy_worlds,
               "root_seed_start":args.seed_start,"min_bag":args.min_bag,"max_bag":args.max_bag,
               "selection_world_base":args.sel_world_base,"proxy_world_base":args.proxy_world_base,
               "agent_seed_base":args.agent_seed_base,
               "candidate_pool":"equity top6 plus control if absent",
               "opponent_reply":"native_best_play max immediate score; static_pick fallback",
               "guard":"chosen raw score >= champion control raw score else control",
           },
           "summary":summary,"rows":rows}
    args.out.write_text(json.dumps(out,indent=2),encoding="utf-8")
    print(json.dumps({"written":str(args.out),"summary":summary},indent=2))

if __name__ == "__main__":
    main()
