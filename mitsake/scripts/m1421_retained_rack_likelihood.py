"""M1421: test a frozen observed-action likelihood in draw-conditioned rack inference."""
from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "mitsake"), str(ROOT / "mitsake" / "scripts")]
import m1385_macondo_reply_choice_prediction as choice  # noqa: E402
import m1386_replay_verified_reply_model as replay  # noqa: E402
from scrabble_engine.agents import rust_engine_enabled  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.m692_public_data import serialize_view  # noqa: E402
from scrabble_engine.moves import generate_exchanges, generate_plays, notation, pass_move  # noqa: E402
from scrabble_engine.native_bridge import native_list_plays, native_topk_static_equity  # noqa: E402
from scrabble_engine.opponent_belief import (  # noqa: E402
    _conditional_hypergeom_draw,
    _counter_rack,
    _counter_tiles,
    _difference,
    _placement_counter,
    _sample_tokens,
    _subtract,
    _move_likelihood,
)

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCE = EXP / "M1372_main.turns.jsonl"
PREREG = EXP / "M1421_retained_rack_likelihood_preregistration.md"
FREEZE = EXP / "M1421_source_freeze_v2.json"
SMOKE = EXP / "M1421_smoke_v2.json"
RESULT = EXP / "M1421_screen.json"
RESULT_MD = EXP / "M1421_screen.md"
VALID_SEEDS = [20303241,20303157,20303268,20303262,20303164,20303331,20303319,20303294,
               20303314,20303362,20303352,20303238,20303298,20303250,20303254,20303356,
               20303176,20303255,20303342,20303354,20303285,20303170,20303195,20303325]
SMOKE_SEED = 20303367
PARTICLES = 128
PER_CLUSTER = 16
EPSILON = 0.02
LETTERS = tuple("ABCDEFGHIJKLMNOPQRSTUVWXYZ?")
BOOTSTRAP_SEED = 142150001


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def digest(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def source_freeze() -> dict:
    files = [Path(__file__), PREREG, SOURCE,
             ROOT / "mitsake/scripts/m1385_macondo_reply_choice_prediction.py",
             ROOT / "mitsake/scripts/m1386_replay_verified_reply_model.py",
             ROOT / "mitsake/scrabble_engine/opponent_belief.py",
             ROOT / "mitsake/scrabble_engine/game.py",
             ROOT / "mitsake/scrabble_engine/moves.py",
             ROOT / "mitsake/scrabble_engine/lexicon.py",
             default_lexicon_path(),
             ROOT / "mitsake/scrabble_engine/native_bridge.py"]
    if rust_engine_enabled():
        import importlib
        files.append(Path(importlib.import_module("scrabble_native.scrabble_native").__file__).resolve())
    record = {str(p.relative_to(ROOT)): sha(p) for p in files}
    FREEZE.write_text(json.dumps({"experiment":"M1421","source_sha256":record},indent=2)+"\n",encoding="utf-8")
    return record


def verify_freeze() -> None:
    x = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
    for rel, expected in x["source_sha256"].items():
        p = ROOT / rel
        if not p.is_file() or sha(p) != expected:
            raise RuntimeError(f"M1421 frozen input changed: {rel}")


def selected_targets(cluster_games: dict, seed: int) -> set[tuple[int,int]]:
    possible = []
    for (s, game_index), turns in cluster_games.items():
        if s != seed:
            continue
        for row in turns:
            if row.get("agent_id") == "macondo-zig-auto" and row.get("move_kind") == "play":
                possible.append((game_index, int(row["turn_index"])))
    possible.sort(key=lambda x: digest(f"M1421|decision|M1372|{seed}|{x[0]}|{x[1]}"))
    return set(possible[:PER_CLUSTER])


def target_rows(clusters: dict, seed: int) -> list[dict]:
    wanted = selected_targets(clusters[seed], seed)
    return [r for (s, _), rows in clusters[seed].items() if s == seed for r in rows
            if (int(r["game_index"]), int(r["turn_index"])) in wanted]


def replay_cases(clusters: dict, seed: int) -> tuple[list[dict], dict[str,int]]:
    integrity = {"games":0,"search_views_matched":0,"legal_moves_resolved":0,
                 "targets_selected":0,"targets_eligible":0}
    cases = []
    selected = selected_targets(clusters[seed], seed)
    integrity["targets_selected"] = len(selected)
    games = [(key, rows) for key, rows in clusters[seed].items() if key[0] == seed]
    for (game_seed, game_index), turns in sorted(games):
        turns.sort(key=lambda r: int(r["turn_index"]))
        game = Game.new(choice.LEXICON, seed=game_seed)
        if game_index % 2:
            game.racks[0], game.racks[1] = game.racks[1], game.racks[0]
            game.assert_tile_invariant()
        search_seat = int(turns[0].get("search_seat", 0 if game_index % 2 == 0 else 1))
        if search_seat != (0 if game_index % 2 == 0 else 1):
            raise RuntimeError("seat-swap mapping mismatch")
        previous_view = None
        previous_move = None
        for row in turns:
            player = int(row["player"])
            if game.turn != player:
                raise RuntimeError("turn sequence mismatch")
            view = game.public_view(player)
            if player == search_seat and isinstance(row.get("public_view_before"), dict):
                if serialize_view(view) != row["public_view_before"]:
                    raise RuntimeError("public-view replay mismatch")
                integrity["search_views_matched"] += 1
            kind = row.get("move_kind")
            if kind == "play":
                legal = generate_plays(game.board, game.racks[player], choice.LEXICON)
            elif kind == "exchange":
                legal = generate_exchanges(game.racks[player], len(game.bag))
            elif kind == "pass":
                legal = [pass_move()]
            else:
                raise RuntimeError(f"unknown move kind: {kind}")
            matches = [m for m in legal if notation(game.board,m) == row.get("move_notation")]
            if len(matches) != 1:
                raise RuntimeError("logged action did not resolve uniquely")
            move = matches[0]
            integrity["legal_moves_resolved"] += 1
            target = player != search_seat and kind == "play" and (game_index,int(row["turn_index"])) in selected
            if player == search_seat:
                previous_view, previous_move = view, move
            if target:
                game.apply(move)
                if game.turn == search_seat and previous_view is not None and previous_move is not None:
                    current_view = game.public_view(search_seat)
                    observed_bag = int(previous_view.bag_count) - max(
                        0, len(current_view.rack) - (len(previous_view.rack)-len(previous_move.placements)))
                    retained_before_refill = int(previous_view.opponent_rack_size)-len(move.placements)
                    if 7 <= observed_bag <= 20 and retained_before_refill >= 3:
                        cases.append({"seed":seed,"game_index":game_index,"turn_index":int(row["turn_index"]),
                            "previous_view":previous_view,"previous_move":previous_move,
                            "current_view":current_view,"observed_move":move,
                            "actual_rack":tuple(sorted(t.token() for t in game.racks[player]))})
                        integrity["targets_eligible"] += 1
                continue
            game.apply(move)
        integrity["games"] += 1
    return cases, integrity


def likelihoods(board, rack_tokens: tuple[str,...], observed_move) -> tuple[dict[str,float], dict[str,float]]:
    rack = _counter_tiles(Counter(rack_tokens))
    started = time.perf_counter_ns()
    cpu_started = time.process_time_ns()
    legal = native_list_plays(board, rack, choice.LEXICON)
    legal_ms = (time.perf_counter_ns()-started)/1e6
    legal_cpu_ms = (time.process_time_ns()-cpu_started)/1e6
    if not legal:
        return {}, {"uniform_ms":legal_ms,"uniform_cpu_ms":legal_cpu_ms,
                    "level5_ms":0.0,"level5_cpu_ms":0.0,"t3_ms":0.0,"t3_cpu_ms":0.0}
    actual = choice.move_id(observed_move)
    legal_ids = {choice.move_id(m) for m in legal}
    if actual not in legal_ids:
        raise RuntimeError("conditioned proposal cannot legally make the observed play")
    uniform = 1.0/len(legal)
    started = time.perf_counter_ns()
    cpu_started = time.process_time_ns()
    top = native_topk_static_equity(board,rack,choice.LEXICON,k=3)
    top_ids = [choice.move_id(m) for _,m in top]
    weights = [0.5,0.3,0.2][:len(top_ids)]
    z = sum(weights)
    if z:
        weights = [w/z for w in weights]
    ranked = weights[top_ids.index(actual)] if actual in top_ids else 0.0
    level5 = (1-EPSILON)*ranked + EPSILON*uniform
    level5_ms = (time.perf_counter_ns()-started)/1e6 + legal_ms
    level5_cpu_ms = (time.process_time_ns()-cpu_started)/1e6 + legal_cpu_ms
    started = time.perf_counter_ns()
    cpu_started = time.process_time_ns()
    t3 = _move_likelihood(board,rack,observed_move,lexicon=choice.LEXICON,
                          temperature=3.0,normalized_softmax=True)
    t3_ms = (time.perf_counter_ns()-started)/1e6
    t3_cpu_ms = (time.process_time_ns()-cpu_started)/1e6
    return {"uniform":uniform,"t3":t3,"level5":level5}, {
        "uniform_ms":legal_ms,"uniform_cpu_ms":legal_cpu_ms,
        "level5_ms":level5_ms,"level5_cpu_ms":level5_cpu_ms,
        "t3_ms":t3_ms,"t3_cpu_ms":t3_cpu_ms}


def prepare(case: dict) -> dict:
    prev, move, current = case["previous_view"],case["previous_move"],case["current_view"]
    board = prev.board.copy()
    for p in move.placements:
        from scrabble_engine.tiles import Tile
        board.place(p.row,p.col,Tile(p.letter,p.is_blank))
    played = _placement_counter(case["observed_move"].placements)
    own_left = _subtract(_counter_rack(prev.rack),_placement_counter(move.placements))
    if own_left is None:
        raise RuntimeError("own play rack transition invalid")
    own_draw = _difference(_counter_rack(current.rack),own_left)
    if own_draw is None:
        raise RuntimeError("own draw could not be reconstructed")
    unseen = Counter(prev.unseen)
    unseen_after_own = _subtract(unseen,own_draw)
    if unseen_after_own is None or _subtract(unseen_after_own,played) != Counter(current.unseen):
        raise RuntimeError("public unseen transition mismatch")
    op_draw_count = min(sum(played.values()),max(0,prev.bag_count-sum(own_draw.values())))
    expected_bag = prev.bag_count-sum(own_draw.values())-op_draw_count
    expected_rack = prev.opponent_rack_size-sum(played.values())+op_draw_count
    if current.bag_count != expected_bag or current.opponent_rack_size != expected_rack:
        raise RuntimeError("public bag/rack transition mismatch")
    return {"board":board,"played":played,"own_draw":own_draw,"unseen":unseen,
            "op_draw_count":op_draw_count,"current_unseen":Counter(current.unseen)}


def score_case(case: dict, particles: int = PARTICLES) -> dict:
    prep = prepare(case)
    started = time.perf_counter()
    proposal_rng = random.Random(int(digest(f"M1421|proposal|{case['seed']}|{case['game_index']}|{case['turn_index']}")[:16],16))
    samples = {name:[] for name in ("uniform","t3","level5")}
    timing = {name:[] for name in samples}
    cpu_timing = {name:[] for name in samples}
    actual = Counter(case["actual_rack"])
    for i in range(particles):
        old_rack, _ = _conditional_hypergeom_draw(
            prep["unseen"],prep["played"],case["previous_view"].opponent_rack_size,
            proposal_rng,followup_draw=prep["own_draw"])
        if old_rack is None:
            continue
        residual_bag = _subtract(prep["unseen"],old_rack)
        if residual_bag is None:
            continue
        bag_after_own = _subtract(residual_bag,prep["own_draw"])
        if bag_after_own is None:
            continue
        transition_rng = random.Random(int(digest(
            f"M1421|refill|{case['seed']}|{case['game_index']}|{case['turn_index']}|{i}")[:16],16))
        refill = _sample_tokens(bag_after_own,prep["op_draw_count"],transition_rng)
        if refill is None:
            continue
        current_rack = _subtract(old_rack,prep["played"])
        if current_rack is None:
            continue
        current_rack.update(refill)
        if sum(current_rack.values()) != case["current_view"].opponent_rack_size:
            continue
        if _subtract(prep["current_unseen"],current_rack) is None:
            continue
        token_rack = tuple(sorted(current_rack.elements()))
        probs, costs = likelihoods(prep["board"],tuple(sorted(old_rack.elements())),case["observed_move"])
        for name in samples:
            if probs.get(name,0.0)>0 and math.isfinite(probs[name]):
                samples[name].append((token_rack,probs[name]))
                timing[name].append(costs[f"{name}_ms"])
                cpu_timing[name].append(costs[f"{name}_cpu_ms"])
    result = {"sha":digest(f"{case['seed']}|{case['game_index']}|{case['turn_index']}")[:16],
              "seed":case["seed"],"proposal_count":particles,"valid_proposals":min(map(len,samples.values())),
              "inference_wall_ms":(time.perf_counter()-started)*1000,"scores":{},"count_mae":{},
              "unique_support":{},"ess":{},"timing_ms":{}}
    for name, weighted in samples.items():
        total = sum(w for _,w in weighted)
        if not weighted or total <= 0:
            result["scores"][name]=None; result["count_mae"][name]=None
            result["unique_support"][name]=0; result["ess"][name]=0.0; continue
        normalized=[(rack,w/total) for rack,w in weighted]
        result["ess"][name]=1.0/sum(w*w for _,w in normalized)
        brier=[]
        for token in LETTERS:
            p=sum(w for rack,w in normalized if token in rack)
            y=float(actual[token]>0)
            brier.append((p-y)**2)
        result["scores"][name]=statistics.fmean(brier)
        count_errors=[]
        for token in LETTERS:
            predicted=sum(w*rack.count(token) for rack,w in normalized)
            count_errors.append(abs(predicted-actual[token]))
        result["count_mae"][name]=statistics.fmean(count_errors)
        result["unique_support"][name]=len({rack for rack,_ in normalized})
        result["timing_ms"][name]={"p50":float(np.percentile(timing[name],50)),
                                    "p95":float(np.percentile(timing[name],95)),
                                    "cpu_p50":float(np.percentile(cpu_timing[name],50)),
                                    "cpu_p95":float(np.percentile(cpu_timing[name],95))}
    return result


def bootstrap(values: list[float], seed: int) -> list[float]:
    rng=random.Random(seed)
    draws=sorted(statistics.fmean(values[rng.randrange(len(values))] for _ in values) for _ in range(20_000))
    return [draws[499],draws[19_499]]


def run_smoke() -> None:
    if SMOKE.exists(): raise FileExistsError(SMOKE)
    clusters,_=replay.collect(SOURCE,"M1372")
    if SMOKE_SEED not in clusters: raise RuntimeError("reserved smoke cluster missing")
    cases,audit=replay_cases(clusters,SMOKE_SEED)
    if not cases: raise RuntimeError("smoke cluster has no eligible transition")
    x=score_case(cases[0],particles=32)
    if any(x["scores"].get(k) is None for k in ("uniform","t3","level5")):
        raise RuntimeError("smoke posterior failed")
    if not all(math.isfinite(v) for v in x["scores"].values()): raise RuntimeError("nonfinite smoke score")
    out={"experiment":"M1421","stage":"smoke_passed","cluster":SMOKE_SEED,
         "selected":audit["targets_selected"],"eligible":audit["targets_eligible"],
         "replay":{"games":audit["games"],"views":audit["search_views_matched"],
                   "moves":audit["legal_moves_resolved"]},
         "proposal_count":32,"valid_proposals":x["valid_proposals"],"brier":x["scores"],
         "ess":x["ess"],"source_sha256":sha(SOURCE)}
    SMOKE.write_text(json.dumps(out,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps(out,indent=2),flush=True)


def run_screen() -> None:
    verify_freeze()
    smoke=json.loads(SMOKE.read_text(encoding="utf-8-sig"))
    if smoke.get("stage")!="smoke_passed": raise RuntimeError("M1421 smoke is not passed")
    clusters,source_hash=replay.collect(SOURCE,"M1372")
    m_smoke,m_valid=replay.choose_clusters(clusters,"M1372",48)
    excluded={m_smoke,*m_valid,SMOKE_SEED}
    if excluded.intersection(VALID_SEEDS): raise RuntimeError("M1421 cohort overlaps excluded validation data")
    if any(seed not in clusters for seed in VALID_SEEDS): raise RuntimeError("M1421 fixed cohort unavailable")
    grouped=[]; integrity={"games":0,"search_views_matched":0,"legal_moves_resolved":0,
                           "targets_selected":0,"targets_eligible":0}
    for seed in VALID_SEEDS:
        cases,audit=replay_cases(clusters,seed)
        grouped.extend(cases)
        for key,val in audit.items(): integrity[key]+=val
    results=[score_case(case) for case in grouped]
    rows_by_cluster=defaultdict(list)
    for row in results: rows_by_cluster[int(row["seed"])].append(row)
    scores={name:{seed:statistics.fmean(r["scores"][name] for r in rows if r["scores"][name] is not None)
                  for seed,rows in rows_by_cluster.items()}
            for name in ("uniform","t3","level5")}
    reductions={name:{seed:scores[name][seed]-scores["level5"][seed] for seed in scores["level5"]}
                for name in ("uniform","t3")}
    ci={name:bootstrap(list(reductions[name].values()),BOOTSTRAP_SEED+i)
        for i,name in enumerate(("uniform","t3"))} if scores["level5"] else {"uniform":[0.0,0.0],"t3":[0.0,0.0]}
    timing_summary={}
    for name in ("uniform","t3","level5"):
        cases_t=[r["timing_ms"].get(name,{}) for r in results if r["timing_ms"].get(name)]
        timing_summary[name]={
            "wall_median_case_p50_ms":float(np.median([x["p50"] for x in cases_t])) if cases_t else None,
            "wall_p95_case_p95_ms":float(np.percentile([x["p95"] for x in cases_t],95)) if cases_t else None,
            "cpu_median_case_p50_ms":float(np.median([x["cpu_p50"] for x in cases_t])) if cases_t else None,
            "cpu_p95_case_p95_ms":float(np.percentile([x["cpu_p95"] for x in cases_t],95)) if cases_t else None}
    level5_p95=timing_summary["level5"]["wall_p95_case_p95_ms"] or float("inf")
    eligible=len(results); eligible_clusters=len(rows_by_cluster)
    pass_accuracy=all(ci[name][0]>0 for name in ci)
    pass_cost=level5_p95<=100.0
    advance=eligible>=60 and eligible_clusters>=20 and pass_accuracy and pass_cost
    out={"experiment":"M1421","stage":"screen_complete","clusters_selected":VALID_SEEDS,
         "eligible_observations":eligible,"eligible_clusters":eligible_clusters,
         "eligibility_rate":integrity["targets_eligible"]/max(1,integrity["targets_selected"]),
         "integrity":integrity,"brier_by_cluster":scores,"brier_reduction_level5_vs_baseline":reductions,
         "brier_reduction_cluster_bootstrap_ci95":ci,"level5_per_sample_eval_p95_ms":level5_p95,
         "count_mae_by_model":{name:statistics.fmean(r["count_mae"][name] for r in results if r["count_mae"][name] is not None) if results else None for name in ("uniform","t3","level5")},
         "unique_current_rack_support_mean":{name:statistics.fmean(r["unique_support"][name] for r in results) if results else 0.0 for name in ("uniform","t3","level5")},
         "timing_summary_by_likelihood":timing_summary,
         "median_level5_ess":float(np.median([r["ess"]["level5"] for r in results])) if results else 0.0,
         "mean_level5_ess":statistics.fmean([r["ess"]["level5"] for r in results]) if results else 0.0,
         "source_sha256":source_hash,"advance":advance,
         "advance_rule":">=60 eligible observations in >=20 clusters; both Brier-reduction CI lower bounds >0; level5 per-sample p95 <=100ms"}
    RESULT.write_text(json.dumps(out,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    RESULT_MD.write_text("# M1421 predictive screen\n\n"+json.dumps({k:v for k,v in out.items() if k!="brier_by_cluster"},indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in out.items() if k!="brier_by_cluster"},indent=2),flush=True)


def main() -> None:
    if len(sys.argv)!=2 or sys.argv[1] not in {"freeze","verify","smoke","screen"}:
        raise SystemExit("usage: m1421_retained_rack_likelihood.py freeze|verify|smoke|screen")
    mode=sys.argv[1]
    lex_path = default_lexicon_path()
    choice.LEXICON = Lexicon(lex_path.read_text(encoding="utf-8").splitlines(),
                             name="NWL23", path=lex_path)
    replay.LEXICON = choice.LEXICON
    if mode=="freeze":
        if FREEZE.exists(): raise FileExistsError(FREEZE)
        source_freeze(); verify_freeze(); print("M1421 freeze verified")
    elif mode=="verify":
        verify_freeze(); print("M1421 freeze verified")
    elif mode=="smoke":
        verify_freeze(); run_smoke()
    else:
        run_screen()


if __name__=="__main__":
    main()
