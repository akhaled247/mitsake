"""M1227 inclusive whole-decision clock screen for paired racks plus parallel movegen."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import random
import statistics
import sys
import time
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]
REPO = PKG.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXP / "M1227_inclusive-decision-deadline_crn_parallel_screen_preregistration.md"
SMOKE = EXP / "M1227_smoke_12270001.json"
ROWS = EXP / "M1227_positions.jsonl"
SUMMARY = EXP / "M1227_summary.json"
ERROR = EXP / "M1227_error.json"
LEXICON = PKG / "lexicons" / "nwl23.txt"
SEEDS = tuple(12270007 + 10 * i for i in range(12))
SMOKE_SEED = 12270001
SEARCH_XOR = 0x1227A000
HOLDOUT_XOR = 0x1227B000
HOLDOUTS = 32


def digest(x: object) -> str:
    return hashlib.sha256(repr(x).encode()).hexdigest()


def game_at(lex, seed):
    from scrabble_engine.agents import GreedyAgent
    from scrabble_engine.game import Game
    g = Game.new(lex, seed=seed)
    a = GreedyAgent()
    for _ in range(4):
        g.apply(a.choose(g.public_view()))
    return g


def court(treatment=False):
    kw = dict(candidates=12, trials=64, rollout_depth=2,
              rollout_depth_ms_cap=6000.0, total_decision_deadline_ms=6000.0,
              search_decision_deadline_reserve_ms=15.0,
              search_cooperative_movegen_deadline=True, exact_endgame=True,
              exact_endgame_tile_threshold=6, candidate_pool="equity_score_union",
              depth2_inner_eval="score", depth2_objective="spread",
              reply_eval="max_score", rollout_utility="legacy",
              depth2_transition="legacy", reject_score_sacrifice_override=True,
              search_depth2_allocator="uniform")
    if treatment:
        kw.update(pair_trial_samples=True, search_native_partial_opponent_rack=True,
                  search_depth2_parallel_inner_movegen=True)
    return kw


def run(g, seed, treatment):
    from scrabble_engine.agents import SearchAgent
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.agents import _rank_search_candidates
    os.environ["SCRABBLE_ENGINE"] = "rust"
    view = g.public_view(g.turn)
    agent = SearchAgent(seed=seed, **court(treatment))
    t0, c0 = time.perf_counter(), time.process_time()
    move = agent.choose(view)
    wall, cpu = time.perf_counter() - t0, time.process_time() - c0
    stats = agent.last_stats
    if stats is None:
        raise RuntimeError("missing search stats")
    plays = _rank_search_candidates(generate_plays(view.board, view.rack, view.lexicon),
                                    view, candidates=12, candidate_pool="equity_score_union")
    candidates = sorted(digest(m) for m in plays)
    legal = any(digest(m) == digest(move) for m in generate_plays(view.board, view.rack, view.lexicon))
    return dict(move=move, action=digest(move), legal=legal, wall=wall, cpu=cpu,
                full=int(stats.depth2_trials_full), fallback=int(stats.depth2_trials_fallback_depth1),
                cap=bool(stats.depth2_cap_hit), candidates=candidates,
                candidate_count=len(candidates),
                pair=bool(getattr(agent, "pair_trial_samples", False)),
                parallel=bool(getattr(agent, "search_depth2_parallel_inner_movegen", False)),
                partial=bool(getattr(stats, "native_partial_opponent_rack_active", treatment)))


def regret(g, selected, seed):
    from scrabble_engine.agents import _rank_search_candidates, diagnostic_shared_trial_racks
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value
    v = g.public_view(g.turn)
    moves = _rank_search_candidates(generate_plays(v.board, v.rack, v.lexicon), v,
                                    candidates=12, candidate_pool="equity_score_union")
    selected_id = digest(selected)
    racks = diagnostic_shared_trial_racks(dict(v.unseen), v.opponent_rack_size,
                                           HOLDOUTS, seed ^ HOLDOUT_XOR)
    means = []
    for ci, move in enumerate(moves):
        vals = []
        for ri, rack in enumerate(racks):
            h = hashlib.sha256(f"M1227:{seed}:{ri}:{ci}".encode()).digest()
            rs = int.from_bytes(h[:8], "little")
            vals.append(native_diagnostic_depth2_trial_value(v, move, rack, seed=rs,
                                                               transition="legacy"))
        means.append(statistics.mean(vals))
    idx = next(i for i, m in enumerate(moves) if digest(m) == selected_id)
    return max(means) - means[idx]


def execute_one(lex, seed):
    g = game_at(lex, seed)
    if len(g.bag) < 7:
        raise RuntimeError(f"bag below seven at {seed}")
    s = seed ^ SEARCH_XOR
    treatment_first = ((seed - SEEDS[0]) // 10) % 2 == 1
    if treatment_first:
        b, b2, a, a2 = run(g, s, True), run(g, s, True), run(g, s, False), run(g, s, False)
    else:
        a, a2, b, b2 = run(g, s, False), run(g, s, False), run(g, s, True), run(g, s, True)
    if not all(x["legal"] for x in (a, a2, b, b2)):
        raise RuntimeError(f"illegal action at {seed}")
    if not (a["action"] == a2["action"] and b["action"] == b2["action"]):
        raise RuntimeError(f"unstable action at {seed}")
    if not (a["candidates"] == b["candidates"] == a2["candidates"] == b2["candidates"]):
        raise RuntimeError(f"root candidate mismatch at {seed}")
    if a["candidate_count"] != b["candidate_count"] or not 1 <= a["candidate_count"] <= 32:
        raise RuntimeError(f"root cardinality mismatch at {seed}")
    view = g.public_view(g.turn)
    return dict(seed=seed, search_seed=s, bag=len(g.bag),
                position=digest((g.board.render(), tuple(t.letter for t in view.rack), view.scores,
                                 view.player, view.bag_count)),
                root_count=a["candidate_count"], root_set_digest=digest(a["candidates"]), repeatable=True,
                treatment_first=treatment_first,
                control_action=a["action"], treatment_action=b["action"], changed=a["action"] != b["action"],
                control_wall=[a["wall"], a2["wall"]], treatment_wall=[b["wall"], b2["wall"]],
                control_cpu=[a["cpu"], a2["cpu"]], treatment_cpu=[b["cpu"], b2["cpu"]],
                control_full=[a["full"], a2["full"]], treatment_full=[b["full"], b2["full"]],
                control_fallback=[a["fallback"], a2["fallback"]],
                treatment_fallback=[b["fallback"], b2["fallback"]],
                control_cap=[a["cap"], a2["cap"]], treatment_cap=[b["cap"], b2["cap"]],
                treatment_flags=[b["pair"], b["partial"], b["parallel"]],
                wall_ratio=statistics.mean([b["wall"], b2["wall"]]) /
                           max(statistics.mean([a["wall"], a2["wall"]]), 1e-9),
                control_regret=regret(g, a["move"], seed), treatment_regret=regret(g, b["move"], seed))


def main():
    if str(PKG) not in sys.path:
        sys.path.insert(0, str(PKG))
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=("smoke", "diagnose", "screen"))
    args = p.parse_args()
    if not PREREG.is_file():
        raise SystemExit("missing preregistration")
    from scrabble_engine.lexicon import get_cached_lexicon
    lex = get_cached_lexicon(str(LEXICON.resolve()))
    if args.mode == "diagnose":
        if ERROR.exists():
            raise SystemExit("diagnostic artifact exists; refusing overwrite")
        g = game_at(lex, SMOKE_SEED)
        rows = [run(g, SMOKE_SEED ^ SEARCH_XOR, False), run(g, SMOKE_SEED ^ SEARCH_XOR, True)]
        out = [dict(control={k: v for k, v in rows[0].items() if k != "move"},
                    treatment={k: v for k, v in rows[1].items() if k != "move"},
                    candidates=rows[0]["candidate_count"], bag=len(g.bag))]
        ERROR.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(out, indent=2))
        return
    if args.mode == "smoke":
        if SMOKE.exists():
            raise SystemExit("smoke artifact exists; refusing overwrite")
        g = game_at(lex, SMOKE_SEED)
        c1, c2 = run(g, SMOKE_SEED ^ SEARCH_XOR, False), run(g, SMOKE_SEED ^ SEARCH_XOR, False)
        t1, t2 = run(g, SMOKE_SEED ^ SEARCH_XOR, True), run(g, SMOKE_SEED ^ SEARCH_XOR, True)
        root_parity = c1["candidates"] == c2["candidates"] == t1["candidates"] == t2["candidates"]
        legal = all(x["legal"] for x in (c1, c2, t1, t2))
        repeatable = c1["action"] == c2["action"] and t1["action"] == t2["action"]
        flags_active = all(x["pair"] and x["partial"] and x["parallel"] for x in (t1, t2))
        passed = (repeatable and legal and root_parity
                  and 1 <= c1["candidate_count"] <= 32
                  and max(c1["wall"], c2["wall"], t1["wall"], t2["wall"]) <= 6.25
                  and flags_active)
        result = dict(experiment="M1227", phase="preflight", host=platform.platform(), smoke=True,
                      preflight_pass=passed, control_repeatable=c1["action"] == c2["action"],
                      treatment_repeatable=t1["action"] == t2["action"], root_parity=root_parity,
                      legal=legal, control_trials=c1["full"],
                      treatment_trials=t1["full"], treatment_wall=t1["wall"],
                      root_count=c1["candidate_count"], control_cap=c1["cap"], treatment_cap=t1["cap"],
                      flags_active=flags_active)
        SMOKE.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({k: v for k, v in result.items() if k not in ("control_action", "treatment_action")}, indent=2))
        if not passed:
            raise SystemExit("M1227 smoke failed; screen stopped")
        return
    if ERROR.exists():
        raise SystemExit("M1227 error artifact exists; screen cannot proceed")
    if not SMOKE.is_file() or not json.loads(SMOKE.read_text()).get("preflight_pass", False):
        raise SystemExit("passing M1227 smoke artifact required")
    if ROWS.exists() or SUMMARY.exists():
        raise SystemExit("screen outputs exist; refusing overwrite")
    rows = []
    with ROWS.open("x", encoding="utf-8") as f:
        for seed in SEEDS:
            try:
                row = execute_one(lex, seed)
            except Exception as exc:
                ERROR.write_text(json.dumps({"experiment": "M1227", "seed": seed,
                    "completed_positions": len(rows), "error_type": type(exc).__name__,
                    "error": str(exc)}, indent=2) + "\n", encoding="utf-8")
                raise
            rows.append(row)
            f.write(json.dumps(row) + "\n"); f.flush(); os.fsync(f.fileno())
            print(json.dumps({"completed": len(rows), "seed": seed, "changed": row["changed"],
                              "wall_ratio": row["wall_ratio"]}), flush=True)
    reductions = [x["control_regret"] - x["treatment_regret"] for x in rows]
    ratios = [x["wall_ratio"] for x in rows]
    rng = random.Random(1227)
    boot = sorted(statistics.mean(rng.choice(reductions) for _ in rows) for _ in range(10000))
    early = statistics.mean(reductions[:6]); middle = statistics.mean(reductions[6:])
    control_trials = sum(sum(x["control_full"]) for x in rows)
    treatment_trials = sum(sum(x["treatment_full"]) for x in rows)
    control_wall = sum(sum(x["control_wall"]) for x in rows)
    treatment_wall = sum(sum(x["treatment_wall"]) for x in rows)
    speedup = (treatment_trials / treatment_wall) / max(control_trials / control_wall, 1e-9)
    all_walls = sorted(w for x in rows for w in x["control_wall"] + x["treatment_wall"])
    wall_p90 = all_walls[math.ceil(.90 * len(all_walls)) - 1]
    summary = dict(experiment="M1227", status="SCREEN_COMPLETE", rows=len(rows),
        mean_regret_reduction=statistics.mean(reductions), bootstrap95=[boot[250], boot[9749]],
        action_changes=sum(x["changed"] for x in rows), wall_median=statistics.median(ratios),
        wall_p90=wall_p90, full_trials_control=control_trials, full_trials_treatment=treatment_trials,
        full_trials_per_second_ratio=speedup, control_fallbacks=sum(sum(x["control_fallback"]) for x in rows),
        treatment_fallbacks=sum(sum(x["treatment_fallback"]) for x in rows),
        control_cap_hits=sum(sum(x["control_cap"]) for x in rows),
        treatment_cap_hits=sum(sum(x["treatment_cap"]) for x in rows),
        early_mean=early, middle_mean=middle, host=platform.platform(), rows_path=str(ROWS))
    summary["advance"] = (summary["action_changes"] >= 3 and summary["mean_regret_reduction"] >= .5
        and summary["bootstrap95"][0] > 0 and early >= 0 and middle >= 0
        and speedup >= 1.50 and wall_p90 <= 6.25)
    SUMMARY.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
