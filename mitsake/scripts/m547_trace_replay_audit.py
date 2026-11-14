"""Exact replay audit for the frozen M547 public turn cohort."""
from __future__ import annotations
import json,sys,time
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; REPO=ROOT.parent; EXP=REPO/"ai-vault-scrabble"/"AI_Vault"/"experiments"
sys.path.insert(0,str(ROOT)); from scrabble_engine.game import Game; from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon; from scripts.m530_fresh_rack_posterior_calibration import board_rows,move_from_trace
PANEL=EXP/"M-547_panel.json"; TRACE=EXP/"M-547_panel.jsonl"; OUT=EXP/"M-547_trace_replay_audit.json"; SEEDS=list(range(20269718,20269728)); VERSION="v0.13.9+NWL23.kwg+cgp-bot+cgo-1p2+M547-6s"
def main():
 panel=json.loads(PANEL.read_text(encoding="utf-8")); assert panel["experiment_id"]=="M-547"; assert panel["opponent_version"]==VERSION; assert panel["scheduled_games"]==10 and panel["truncated_games"]==0
 games=panel["games_detail"]; assert sorted(int(g["seed"]) for g in games)==SEEDS and len(games)==10; assert all(not g.get("truncated") for g in games)
 diag=panel.get("search_diagnostics",{}); assert int(diag.get("decision_deadline_overrun_count",-1))==0
 traces=[json.loads(x) for x in TRACE.read_text(encoding="utf-8").splitlines() if x.strip()]; by=defaultdict(list)
 for r in traces: by[int(r["game_index"])].append(r)
 assert sorted(by)==list(range(10)); lex=get_cached_lexicon(str(default_lexicon_path())); detail={int(g["index"]):g for g in games}; reports=[]
 for idx,seed in enumerate(SEEDS):
  rows=sorted(by[idx],key=lambda r:int(r["turn_index"])); assert rows and all(int(r["seed"])==seed for r in rows); assert [int(r["turn_index"]) for r in rows]==list(range(len(rows)))
  game=Game.new(lex,seed=seed); search_seat=int(rows[0]["search_seat"]);
  for row in rows:
   assert game.turn==int(row["player"]),(seed,row["turn_index"],"player")
   assert board_rows(game)==row["board_before"] and game.scores==row["scores_before"],(seed,row["turn_index"],"before board/score")
   assert len(game.bag)==int(row["bag_count_before"]),(seed,row["turn_index"],"bag before")
   assert [len(r) for r in game.racks]==row["rack_sizes_before"],(seed,row["turn_index"],"rack sizes before")
   if game.turn==search_seat: assert row.get("acting_rack_before") is not None,(seed,row["turn_index"],"missing search rack")
   game.apply(move_from_trace(row))
   assert board_rows(game)==row["board_after"] and game.scores==row["scores_after"],(seed,row["turn_index"],"after board/score")
   assert len(game.bag)==int(row["bag_count_after"]),(seed,row["turn_index"],"bag after")
   assert [len(r) for r in game.racks]==row["rack_sizes_after"],(seed,row["turn_index"],"rack sizes after")
  assert game.over,(seed,"not terminal")
  final=detail[idx]; assert game.scores==final["scores"] and game.end_reason==final["end_reason"],(seed,"panel terminal mismatch")
  reports.append({"seed":seed,"turns":len(rows),"terminal":True,"scores":game.scores,"end_reason":game.end_reason})
 result={"experiment_id":"M-547","status":"PASS_EXACT_REPLAY","seeds":SEEDS,"games":len(reports),"turn_rows":len(traces),"truncated_games":0,"decision_deadline_overruns":0,"replayed":reports}; OUT.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8"); print(json.dumps(result,indent=2))
if __name__=="__main__": main()
