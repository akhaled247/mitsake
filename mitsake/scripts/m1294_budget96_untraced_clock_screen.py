"""M1294: warmed, outcome-free current-clock feasibility for budget96."""
from __future__ import annotations
import hashlib, json, os, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
LEX = ROOT / "lexicons" / "nwl23.txt"
OUT = EXP / "M1294_budget96_untraced_clock_screen.json"
SEEDS = tuple(range(12940001, 12940009))
DEADLINE = 2000.0

sys.path.insert(0, str(ROOT))
from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.native_bridge import _ensure_trie, native_rank_search_candidates
from scrabble_engine.moves import generate_exchanges, generate_plays, notation, pass_move

def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def key(move) -> list:
    return [str(move.kind), sorted([[p.row,p.col,p.letter,bool(p.is_blank)] for p in move.placements]), list(move.exchange)]

def run_arm(view, seed: int, candidate: bool) -> dict:
    config = {"candidates": 12, "trials": 8, "rollout_depth": 2,
              "candidate_pool": "equity4_score8_budget96"} if candidate else {
              "candidates": 6, "trials": 4, "rollout_depth": 1, "candidate_pool": "equity"}
    agent = SearchAgent(seed=seed + (1 if candidate else 0), **config,
                        rollout_depth_ms_cap=1200.0, total_decision_deadline_ms=DEADLINE,
                        search_cooperative_movegen_deadline=True,
                        search_decision_deadline_reserve_ms=20.0, exact_endgame=True,
                        exact_endgame_tile_threshold=6, reject_score_sacrifice_override=True,
                        decision_trace=False)
    started = time.perf_counter()
    move = agent.choose(view)
    elapsed = (time.perf_counter()-started)*1000.0
    stats = agent.last_stats
    support = native_rank_search_candidates(view, candidates=config["candidates"],
                                            candidate_pool=config["candidate_pool"])
    legal = generate_plays(view.board, view.rack, view.lexicon)
    legal.extend(generate_exchanges(view.rack, view.bag_count))
    legal.append(pass_move())
    if not any(key(m) == key(move) for m in legal):
        raise RuntimeError("SearchAgent returned an illegal smoke action")
    return {"seed": seed, "arm": "budget96" if candidate else "champion",
            "decision_trace": False, "requested_roots": config["candidates"],
            "ranked_root_count": len(support), "ranked_root_ids": [key(m) for m in support],
            "selected_move": key(move), "selected_notation": notation(view.board, move),
            "elapsed_ms": elapsed, "depth2_full": int(stats.depth2_trials_full),
            "depth2_fallback": int(stats.depth2_trials_fallback_depth1),
            "depth2_cap_hit": bool(stats.depth2_cap_hit),
            "depth2_effective_cap_ms": float(stats.depth2_effective_cap_ms),
            "root_legal_moves": int(stats.root_legal_moves),
            "native_search_call_ms": float(stats.native_search_call_ms)}

def main() -> int:
    if OUT.exists():
        raise SystemExit("M1294 output already exists; no retries")
    if not LEX.is_file():
        raise SystemExit("NWL23 lexicon missing")
    os.environ["MITSAKE_SEARCH_PARALLEL_WORKERS"] = "4"
    lex = get_cached_lexicon(str(LEX))
    warm_started = time.perf_counter()
    _ensure_trie(lex)
    warm_ms = (time.perf_counter()-warm_started)*1000.0
    rows = []
    for seed in SEEDS:
        view = Game.new(lex, seed=seed).public_view(0)
        for treatment in (False, True):
            row = run_arm(view, seed, treatment)
            rows.append(row)
            print(json.dumps({"seed":seed,"arm":row["arm"],"elapsed_ms":round(row["elapsed_ms"],3),
                              "roots":row["ranked_root_count"],"full":row["depth2_full"],
                              "fallback":row["depth2_fallback"],"cap":row["depth2_cap_hit"]},separators=(",",":")),flush=True)
    payload = {"experiment":"M1294","status":"COMPLETE_OUTCOME_FREE_DECISION_SCREEN",
               "seeds":list(SEEDS),"warmup_ms":warm_ms,"worker_count":4,
               "deadline_ms":DEADLINE,"lexicon_sha256":sha(LEX),"runner_sha256":sha(Path(__file__)),
               "rows":rows}
    OUT.write_text(json.dumps(payload,indent=2)+"\n",encoding="utf-8")
    candidate = [r for r in rows if r["arm"] == "budget96"]
    passed = all(r["elapsed_ms"] <= 2050.0 and not r["depth2_cap_hit"] and
                 r["depth2_fallback"] == 0 and r["ranked_root_count"] >= 2 and
                 r["depth2_full"] >= 48 for r in candidate)
    print(json.dumps({"candidate_positions":len(candidate),
                      "all_within_2050ms":all(r["elapsed_ms"]<=2050.0 for r in candidate),
                      "cap_hits":sum(r["depth2_cap_hit"] for r in candidate),
                      "fallback_trials":sum(r["depth2_fallback"] for r in candidate),
                      "full_depth2_trials_total":sum(r["depth2_full"] for r in candidate),
                      "feasibility_gate_passed":passed},indent=2),flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
