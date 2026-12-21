"""Bounded exact W/D and spread audit on the frozen M1107 public views."""
import copy, hashlib, json, os, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; EXP=ROOT/"ai-vault-scrabble/AI_Vault/experiments"
FROZEN=EXP/"M1107_bagempty_frozen_views.json"; OUT=EXP/"M1107_bagempty_proof_results.json"; PROG=EXP/"M1107_bagempty_proof_progress.jsonl"
BUDGET=5000
def sha(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":")).encode()).hexdigest()
def placements(move): return sorted((int(p.row),int(p.col),str(p.letter).upper(),bool(p.is_blank)) for p in move.placements)
def recorded_placements(action): return sorted((int(p["row"]),int(p["col"]),str(p["letter"]).upper(),bool(p.get("is_blank",False))) for p in action["placements"])
def main():
    if OUT.exists() or PROG.exists(): raise SystemExit("refusing to overwrite M1107 audit artifacts")
    sys.path.insert(0,str(ROOT/"mitsake")); os.environ["SCRABBLE_ENGINE"]="rust"
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.m692_public_data import deserialize_view
    from scrabble_engine.endgame import game_from_public_view
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.native_bridge import _ensure_trie,native_solve_endgame_outcome_bounded,native_solve_exact_bounded
    frozen=json.loads(FROZEN.read_text(encoding="utf-8")); lex=get_cached_lexicon(str((ROOT/"mitsake/lexicons/nwl23.txt").resolve())); _ensure_trie(lex)
    rows=[]
    with PROG.open("x",encoding="utf-8") as pf:
        def log(d): pf.write(json.dumps(d)+"\n"); pf.flush()
        for ix,item in enumerate(frozen["positions"]):
            if sha(item["public_view"])!=item["view_sha256"]: raise ValueError("frozen view hash mismatch")
            view=deserialize_view(item["public_view"],lex); game=game_from_public_view(view); game.assert_tile_invariant()
            legal=generate_plays(game.board,game.racks[game.turn],game.lexicon)
            wanted=recorded_placements(item["recorded_action"])
            matches=[m for m in legal if placements(m)==wanted]
            if len(matches)!=1: raise ValueError(f"recorded action not uniquely legal: {item['seed']} got {len(matches)}")
            chosen=matches[0]; row={k:item[k] for k in ("opponent","seed","game_index","turn_index","rack_total","public_lead","view_sha256")}
            row["recorded_notation"]=item["recorded_action"].get("notation",item["recorded_action"].get("words")); row["historical_legal"]=True
            calls=[]
            for arm in ("root_wdl","root_spread","recorded_action_child_spread"):
                log({"event":"call_start","position":ix,"arm":arm,"utc":time.time()})
                t=time.perf_counter()
                if arm=="root_wdl":
                    result,move,complete,nodes,native=native_solve_endgame_outcome_bounded(game,time_budget_ms=BUDGET,root_player=0,max_rack_tiles=10)
                    rec={"category":int(result) if complete else None,"complete":bool(complete),"nodes":int(nodes),"native_ms":float(native),"action":repr(move)}
                    child=copy.deepcopy(game); child.apply(move); rec["fallback_legal"]=True
                else:
                    target=game if arm=="root_spread" else copy.deepcopy(game)
                    if arm!="root_spread": target.apply(chosen)
                    if target.over:
                        margin=int(target.scores[0]-target.scores[1]); rec={"complete":True,"margin":margin,"category":1 if margin>0 else 0 if margin==0 else -1,"nodes":0,"native_ms":0.0}
                    else:
                        exact,complete,native=native_solve_exact_bounded(target,time_budget_ms=BUDGET,root_player=0,max_rack_tiles=10,preserve_completed_root_action=False)
                        margin=int(exact.score_diff) if complete else None
                        rec={"complete":bool(complete),"margin":margin,"category":(1 if margin>0 else 0 if margin==0 else -1) if complete else None,"nodes":int(exact.nodes),"native_ms":float(native)}
                rec["wall_ms"]=(time.perf_counter()-t)*1000; rec["budget_ms"]=BUDGET
                calls.append({"arm":arm,**rec}); log({"event":"call_done","position":ix,"arm":arm,"complete":rec["complete"],"wall_ms":rec["wall_ms"],"utc":time.time()})
            by={x["arm"]:x for x in calls}; row["calls"]=calls
            row["independent_exact_agreement"]=(by["root_wdl"]["category"]==by["root_spread"]["category"] if by["root_wdl"]["complete"] and by["root_spread"]["complete"] else None)
            row["proven_missed_win"]=(item["historical_result"]=="L" and by["root_wdl"]["complete"] and by["root_spread"]["complete"] and by["root_wdl"]["category"]==1 and by["root_spread"]["category"]==1 and by["recorded_action_child_spread"]["complete"] and by["recorded_action_child_spread"]["category"]<=0)
            row["verified_counterfactual_win_in_control"]=(item["historical_result"]=="W" and row["independent_exact_agreement"] is True and by["root_wdl"]["category"]==1 and by["recorded_action_child_spread"]["complete"] and by["recorded_action_child_spread"]["category"]<=0)
            rows.append(row); log({"event":"position_complete","position":ix,"proof_miss":row["proven_missed_win"],"utc":time.time()})
    payload={"experiment_id":"M1107","status":"COMPLETE","budget_ms_per_exact_call":BUDGET,"positions":rows,"summary":{"n":len(rows),"legal_actions":sum(r["historical_legal"] for r in rows),"complete_root_wdl":sum(r["calls"][0]["complete"] for r in rows),"complete_root_spread":sum(r["calls"][1]["complete"] for r in rows),"independent_agreements":sum(r["independent_exact_agreement"] is True for r in rows),"proven_missed_wins":sum(r["proven_missed_win"] is True for r in rows),"verified_counterfactual_wins_in_actual_wins":sum(r["verified_counterfactual_win_in_control"] is True for r in rows)}}
    OUT.write_text(json.dumps(payload,indent=2)+"\n",encoding="utf-8"); print(json.dumps(payload["summary"],indent=2))
if __name__=="__main__": main()
