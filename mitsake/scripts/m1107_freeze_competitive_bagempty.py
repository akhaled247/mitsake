"""Freeze four complete Quackle/SIMMING bag-empty views before exact proof calls."""
import hashlib, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M1107_bagempty_frozen_views.json"

def sha(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

def lines(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]

def main():
    if OUT.exists(): raise SystemExit(f"refusing to overwrite {OUT}")
    # Seed/game/turn keys were selected from complete panels before any solver run.
    targets = [("quackle",20301805,1,38),("quackle",20301823,1,46),
               ("simming",20301836,0,22),("simming",20301840,1,23)]
    rows = []
    for opponent, seed, game_index, turn_index in targets:
        if opponent == "quackle":
            summary=next(json.loads(p.read_text(encoding="utf-8")) for p in EXP.glob("M1094_panel_cluster*.summary.json")
                         if any(g.get("seed")==seed for g in json.loads(p.read_text(encoding="utf-8")).get("games",[])))
            game=summary["games"][game_index]; path=EXP/game["trace"]
            events=lines(path); i=turn_index
            start,done=events[i],events[i+1]
            if start.get("event")!="decision_start" or done.get("event")!="decision_complete" or not done.get("valid"):
                raise RuntimeError(f"invalid Quackle event pair {seed}/{game_index}/{turn_index}")
            raw=start["view"]; p=int(start["actor_seat"])
            view={"board":[[None if ch=="." else ch for ch in r] for r in raw["board"]],"bag_count":raw["bag_count"],
                  "rack":list(raw["rack"]),"opponent_rack_size":raw["opponent_rack_size"],
                  "player":0,"scores":[raw["scores"][p],raw["scores"][1-p]],"unseen":raw["unseen"],
                  "consecutive_zeros":raw.get("consecutive_zeros",0),"endgame_mode":"wespa_double"}
            action=done.get("action")
            historical_wall_ms=float(done["wall_ms"])
            historical_spread=int(game["game_summary"]["mitsake_spread"])
        else:
            path = EXP / "M1099_turn_progress.jsonl"
            events = lines(path)
            candidates = [e for e in events if e.get("event_type")=="completed_decision"
                          and e.get("arm")=="champion" and e.get("agent_id")=="search"
                          and e.get("seed")==seed and e.get("game_index")==game_index
                          and e.get("turn_index")==turn_index]
            if len(candidates)!=1: raise RuntimeError(f"expected one SIMMING row, got {len(candidates)} {seed}/{game_index}/{turn_index}")
            e=candidates[0]; raw=e["public_view_before"]; p=int(raw["player"])
            view={"board":raw["board"],"bag_count":raw["bag_count"],"rack":raw["rack"],
                  "opponent_rack_size":raw["opponent_rack_size"],"player":0,
                  "scores":[raw["scores"][p],raw["scores"][1-p]],"unseen":raw["unseen"],
                  "consecutive_zeros":raw.get("consecutive_zeros",0),"endgame_mode":raw.get("endgame_mode","wespa_double")}
            action=e["move_before"]
            done=e
            historical_wall_ms=float(e["decision_elapsed_ms"])
            summary=json.loads((EXP/"M1099_panel_summary.json").read_text(encoding="utf-8"))
            g=next(g for g in summary["game_records"] if g["seed"]==seed and g["search_seat"]==int(e["search_seat"]))
            historical_spread=int(g["spread_search"])
        if view["bag_count"] != 0 or not 7 <= len(view["rack"])+int(view["opponent_rack_size"]) <= 10:
            raise RuntimeError(f"target not bag-empty 7-10: {seed}/{game_index}/{turn_index}")
        actor= view["scores"][0]-view["scores"][1]
        rows.append({"opponent":opponent,"seed":seed,"game_index":game_index,"turn_index":turn_index,
                     "public_lead":actor,"rack_total":len(view["rack"])+int(view["opponent_rack_size"]),
                     "public_view":view,"view_sha256":sha(view),"recorded_action":action,
                     "historical_result":"W" if historical_spread>0 else "D" if historical_spread==0 else "L",
                     "historical_spread":historical_spread,"historical_decision_wall_ms":historical_wall_ms,
                     "source":str(path.relative_to(ROOT)),"source_sha256":hashlib.sha256(path.read_bytes()).hexdigest(),
                     "trace_event":done,"source_game_summary":str((EXP/next(p for p in EXP.glob("M1094_panel_cluster*.summary.json") if p.name in str(game))).relative_to(ROOT)) if False else None})
    OUT.write_text(json.dumps({"experiment_id":"M1107","status":"FROZEN_BEFORE_SEARCH",
                               "selection":"four preselected complete competitive traces; one loss and win control per opponent; bag empty; 7-10 tiles",
                               "positions":rows},indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"out":str(OUT),"positions":[{k:r[k] for k in ("opponent","seed","turn_index","rack_total","public_lead","view_sha256")} for r in rows]},indent=2))
if __name__=="__main__": main()
