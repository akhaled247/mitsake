"""Outcome-blind full-game clock/work feasibility smoke for E4+S8 budget96."""
from __future__ import annotations
import hashlib, json, os, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
MACONDO_DIR = REPO / ".tools" / "macondo-v1.0.8" / "unpacked"
MACONDO_EXE = MACONDO_DIR / "macondo-zig.exe"
LEXICON_PATH = ROOT / "lexicons" / "nwl23.txt"
OUT = EXP / "M1293_budget96_clock_feasibility_smoke.json"
SEED = 12930001
DEADLINE_MS = 2000.0

sys.path.insert(0, str(ROOT))
from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.macondo_cgp import game_to_cgp
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.macondo_siu import MacondoSiuClient
from scrabble_engine.moves import notation

def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()

def move_key(move) -> dict:
    return {"kind": str(move.kind), "placements": [[p.row,p.col,p.letter,bool(p.is_blank)] for p in move.placements],
            "exchange": list(move.exchange)}

def play(game_index: int, lexicon) -> dict:
    arm = "control" if game_index == 0 else "budget96"
    game = Game.new(lexicon, seed=SEED)
    actor = game_index
    if actor:
        game.racks[0], game.racks[1] = game.racks[1], game.racks[0]
        game.assert_tile_invariant()
    initial = "|".join(("".join(t.token() for t in game.racks[actor]),
                        "".join(t.token() for t in game.racks[1-actor]),
                        "".join(t.token() for t in game.bag)))
    kwargs = dict(seed=12930011+game_index, rollout_depth_ms_cap=1200.0,
                  total_decision_deadline_ms=DEADLINE_MS, search_cooperative_movegen_deadline=True,
                  search_decision_deadline_reserve_ms=20.0, exact_endgame=True,
                  exact_endgame_tile_threshold=6, reject_score_sacrifice_override=True,
                  decision_trace=True)
    if arm == "control":
        agent = SearchAgent(candidates=6, trials=4, rollout_depth=1, candidate_pool="equity", **kwargs)
    else:
        agent = SearchAgent(candidates=12, trials=8, rollout_depth=2,
                            candidate_pool="equity4_score8_budget96", **kwargs)
    siu = MacondoSiuClient(MACONDO_EXE, data_path=MACONDO_DIR / "data", lexicon="NWL23",
                           threads=4, model="macondo-tf", onnx_threads=1)
    decisions = []
    turns = []
    opponent_ms = 0.0
    while not game.over:
        player = game.turn
        bag_before = len(game.bag)
        if player == actor:
            started = time.perf_counter()
            move = agent.choose(game.public_view(player))
            elapsed = (time.perf_counter()-started)*1000.0
            if elapsed > DEADLINE_MS + 50.0:
                raise RuntimeError(f"SearchAgent exceeded 2050ms: {elapsed:.3f}")
            stats = agent.last_stats
            diag = agent.last_decision_diagnostics or {}
            roots = len(diag.get("candidates", []))
            decisions.append({"bag_before": bag_before, "move": move_key(move), "notation": notation(game.board, move),
                              "elapsed_ms": elapsed, "roots": roots,
                              "depth2_full": int(stats.depth2_trials_full),
                              "depth2_fallback": int(stats.depth2_trials_fallback_depth1),
                              "depth2_cap_hit": bool(stats.depth2_cap_hit),
                              "requested_roots": int(agent.candidates), "requested_trials": int(agent.trials)})
            event = {"player": player, "agent": "search", "bag_before": bag_before,
                     "move": move_key(move), "elapsed_ms": elapsed}
        else:
            cgp = game_to_cgp(game, on_turn=player, lexicon="NWL23", hide_opponent_rack=True)
            started = time.perf_counter()
            response = siu.search(cgp, mode="auto", movetime_ms=2000, seed=12930021+len(decisions),
                                  hard_deadline_at=time.perf_counter()+2.0, stop_reserve_ms=20.0,
                                  stop_grace_ms=50.0)
            elapsed = (time.perf_counter()-started)*1000.0
            if elapsed > 2050.0:
                raise RuntimeError(f"Macondo opponent exceeded 2050ms: {elapsed:.3f}")
            move = parse_macondo_play_line(game.board, response.bestmove, lexicon)
            opponent_ms += elapsed
            event = {"player": player, "agent": "macondo-zig-auto", "bag_before": bag_before,
                     "move": move_key(move), "elapsed_ms": elapsed}
        turns.append(event)
        game.apply(move)
        if len(decisions) > 100:
            raise RuntimeError("smoke game decision limit exceeded")
    siu.close()
    return {"arm": arm, "game_index": game_index, "seed": SEED, "actor_seat": actor,
            "initial_deal_sha256": hashlib.sha256(initial.encode("ascii")).hexdigest(),
            "terminal": True, "opponent_game_total_ms": opponent_ms,
            "search_game_total_ms": sum(d["elapsed_ms"] for d in decisions),
            "search_decisions": decisions, "turns": turns}

def main() -> int:
    if OUT.exists():
        raise SystemExit("M1293 smoke output already exists")
    if not MACONDO_EXE.is_file() or not LEXICON_PATH.is_file():
        raise SystemExit("local Macondo v1.0.8 or NWL23 missing")
    os.environ["MITSAKE_SEARCH_PARALLEL_WORKERS"] = "4"
    lex = get_cached_lexicon(str(LEXICON_PATH))
    rows = [play(i, lex) for i in (0,1)]
    payload = {"experiment":"M1293", "status":"COMPLETE_OUTCOME_BLIND_FEASIBILITY_SMOKE",
               "seed":SEED, "worker_count":4, "deadline_ms":DEADLINE_MS,
               "candidate":"12 roots x 8 depth2, equity4_score8_budget96, 1200ms rollout cap",
               "macondo_exe_sha256":sha(MACONDO_EXE), "lexicon_sha256":sha(LEXICON_PATH), "rows":rows}
    OUT.write_text(json.dumps(payload, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({"status":payload["status"], "games":2,
                      "control_decisions":len(rows[0]["search_decisions"]),
                      "candidate_decisions":len(rows[1]["search_decisions"]),
                      "candidate_cap_hits":sum(d["depth2_cap_hit"] for d in rows[1]["search_decisions"]),
                      "candidate_fallback_trials":sum(d["depth2_fallback"] for d in rows[1]["search_decisions"]),
                      "candidate_full_depth2_trials":sum(d["depth2_full"] for d in rows[1]["search_decisions"]),
                      "candidate_search_game_total_ms":rows[1]["search_game_total_ms"]}, indent=2), flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
