"""Independent legal/support/clock audit for the M1294 decision screen."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
RESULT = EXP / "M1294_budget96_untraced_clock_screen.json"
AUDIT = EXP / "M1294_budget96_untraced_clock_screen_audit.json"
sys.path.insert(0,str(ROOT))
from scrabble_engine.game import Game
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.native_bridge import native_rank_search_candidates
from scrabble_engine.moves import generate_exchanges, generate_plays, pass_move

def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()

def key(move) -> list:
    return [str(move.kind),sorted([[p.row,p.col,p.letter,bool(p.is_blank)] for p in move.placements]),list(move.exchange)]

def main() -> int:
    if AUDIT.exists(): raise SystemExit("M1294 audit already exists")
    payload=json.loads(RESULT.read_text(encoding="utf-8-sig"))
    if payload.get("status")!="COMPLETE_OUTCOME_FREE_DECISION_SCREEN" or len(payload["rows"])!=16:
        raise RuntimeError("M1294 result shape/status mismatch")
    lex=get_cached_lexicon(str(ROOT/"lexicons"/"nwl23.txt"))
    seen=set()
    for row in payload["rows"]:
        seed=int(row["seed"]); arm=row["arm"]
        if seed not in range(12940001,12940009) or arm not in ("champion","budget96") or (seed,arm) in seen:
            raise RuntimeError("M1294 seed/arm coverage mismatch")
        seen.add((seed,arm))
        view=Game.new(lex,seed=seed).public_view(0)
        legal=generate_plays(view.board,view.rack,lex)
        legal.extend(generate_exchanges(view.rack,view.bag_count)); legal.append(pass_move())
        if not any(key(m)==row["selected_move"] for m in legal): raise RuntimeError("illegal selected move")
        count=int(row["requested_roots"] if "requested_roots" in row else (6 if arm=="champion" else 12))
        pool="equity" if arm=="champion" else "equity4_score8_budget96"
        roots=native_rank_search_candidates(view,candidates=count,candidate_pool=pool)
        if [key(m) for m in roots]!=row["ranked_root_ids"] or len(roots)!=int(row["ranked_root_count"]):
            raise RuntimeError("ranked root support mismatch")
        if row["selected_move"] not in [key(m) for m in roots]:
            raise RuntimeError("selected move is outside the registered root support")
        if row["decision_trace"] is not False or float(row["elapsed_ms"])<0:
            raise RuntimeError("timing/config telemetry invalid")
        if arm=="budget96" and (float(row["elapsed_ms"])>2050 or row["depth2_cap_hit"] or
                                int(row["depth2_fallback"])!=0 or len(roots)<2 or int(row["depth2_full"])<48):
            raise RuntimeError("registered M1294 candidate feasibility gate failed")
    if len(seen)!=16: raise RuntimeError("M1294 incomplete paired coverage")
    candidates=[r for r in payload["rows"] if r["arm"]=="budget96"]
    report={"experiment":"M1294","status":"PASS_INDEPENDENT_FEASIBILITY_AUDIT",
            "result_sha256":sha(RESULT),"runner_sha256":payload["runner_sha256"],
            "lexicon_sha256":payload["lexicon_sha256"],"pairs":8,
            "all_selected_moves_legal":True,"all_candidate_root_support_replayed":True,
            "all_candidate_clocks_pass":True,"candidate_cap_hits":sum(bool(r["depth2_cap_hit"]) for r in candidates),
            "candidate_fallback_trials":sum(int(r["depth2_fallback"]) for r in candidates),
            "candidate_full_depth2_trials":sum(int(r["depth2_full"]) for r in candidates),
            "candidate_max_elapsed_ms":max(float(r["elapsed_ms"]) for r in candidates),
            "candidate_mean_elapsed_ms":sum(float(r["elapsed_ms"]) for r in candidates)/len(candidates)}
    AUDIT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))
    return 0

if __name__=="__main__": raise SystemExit(main())
