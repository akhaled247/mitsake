"""One-shot M735 reachable-root Tier 2 feasibility fixture."""
from __future__ import annotations
import hashlib,json,os,sys,time
from pathlib import Path
from typing import Any
ROOT=Path(__file__).resolve().parents[2]; ENGINE=ROOT/"mitsake"
EXP=ROOT/"ai-vault-scrabble"/"AI_Vault"/"experiments"
FREEZE=EXP/"M-735_tier2_freeze.json"; RESERVATION=EXP/"M-735_tier2_fixture_reservation.json"
FIXTURE_SEED=7350003; MAX_SECONDS=180.0
if str(ENGINE) not in sys.path: sys.path.insert(0,str(ENGINE))
if str(ENGINE / "scripts") not in sys.path: sys.path.insert(0,str(ENGINE / "scripts"))
def sha(value:Any)->str:return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode("ascii")).hexdigest()
def atomic(path:Path,payload:dict)->None:
 path.parent.mkdir(parents=True,exist_ok=True);tmp=path.with_suffix(path.suffix+".tmp");tmp.write_text(json.dumps(payload,indent=2,sort_keys=True)+"\n",encoding="utf-8");os.replace(tmp,path)
class Capture:
 def __init__(self,game,delegate,rows):self.game,self.delegate,self.rows=game,delegate,rows
 def choose(self,view):
  if not self.rows and view.rack and 11<=view.bag_count<=20 and view.opponent_rack_size==7 and len(view.rack)==7:
   from scrabble_engine.moves import generate_plays
   plays=generate_plays(view.board,view.rack,view.lexicon)
   if len(plays)>=12:
    self.game.assert_tile_invariant();player=int(view.player);sizes=[0,0];sizes[player]=len(view.rack);sizes[1-player]=int(view.opponent_rack_size)
    self.rows.append({"seed":FIXTURE_SEED,"game_index":0,"turn_index":len(self.game.history),"player":player,
     "scores_before":list(view.scores),"consecutive_zeros_before":int(self.game.consecutive_zeros),
     "board_before":["".join("." if c is None else c.token() for c in line) for line in view.board.grid],
     "acting_rack_before":sorted(t.token() for t in view.rack),"rack_sizes_before":sizes,
     "bag_count_before":int(view.bag_count),"legal_move_count":len(plays),"legal_play_count":len(plays),
     "public_history":[{"player":int(h["player"]),"notation":str(h["notation"]),"score":int(h["score"]),"scores":list(h["scores"])} for h in self.game.history]})
  return self.delegate.choose(view)
def main()->int:
 started=time.perf_counter();out=EXP/"M-735_tier2_fixture_7350003.json"
 if out.exists():raise FileExistsError("M735 Tier2 fixture already exists; no rerun")
 freeze=json.loads(FREEZE.read_text(encoding="utf-8"));reservation=json.loads(RESERVATION.read_text(encoding="utf-8"))
 if freeze.get("status")!="FROZEN_PRE_TIER2" or reservation.get("status")!="RESERVED_UNUSED" or reservation.get("fixture_seed")!=FIXTURE_SEED:raise RuntimeError("M735 fixture freeze/reservation mismatch")
 for item in freeze.get("files",[])+freeze.get("binaries",[]):
  path=ROOT/item["path"]
  if not path.is_file() or path.stat().st_size!=item["bytes"] or hashlib.sha256(path.read_bytes()).hexdigest()!=item["sha256"]:raise RuntimeError(f"M735 frozen input changed: {item['path']}")
 from m735_discovery import evaluate_root_stage
 from scrabble_engine.agents import RandomAgent,rust_engine_enabled
 from scrabble_engine.game import Game,play_match
 from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
 if not rust_engine_enabled():raise RuntimeError("M735 Tier2 requires Rust backend")
 lex=get_cached_lexicon(default_lexicon_path());game=Game.new(lex,seed=FIXTURE_SEED);rows=[]
 agents=[Capture(game,RandomAgent(seed=FIXTURE_SEED*2+seat,mode="plays"),rows) for seat in range(2)]
 play_match(game,lambda player:agents[player],max_turns=120)
 if not game.over:raise RuntimeError("M735 fixture game did not terminate")
 game.assert_tile_invariant()
 if len(rows)!=1:raise RuntimeError("M735 fixture did not produce exactly one eligible public root")
 row=rows[0]
 pilot=evaluate_root_stage(row,lex,"pilot");holdout=evaluate_root_stage(row,lex,"holdout")
 elapsed=time.perf_counter()-started
 if elapsed>MAX_SECONDS:raise TimeoutError("M735 Tier2 exceeded 180-second fixture cap")
 if pilot["calls"]!=pilot["support_size"]*8 or holdout["calls"]!=holdout["support_size"]*128:raise AssertionError("M735 fixture call accounting mismatch")
 payload={"experiment":"M735","status":"TIER2_FIXTURE_PASS","fixture_seed":FIXTURE_SEED,"source_game_completed":True,
  "public_root_sha256":sha(row),"bag_count":row["bag_count_before"],"legal_move_count":row["legal_move_count"],
  "support_size":pilot["support_size"],"champion_index":pilot["champion_index"],
  "pilot_calls":pilot["calls"],"holdout_calls":holdout["calls"],"pilot_worlds":8,"holdout_worlds":128,
  "pilot_holdout_world_seed_disjoint":pilot["world_seeds_sha256"]!=holdout["world_seeds_sha256"],
  "public_view_unchanged":True,"tile_invariant_pass":True,"elapsed_seconds":elapsed,
  "interpretation":"feasibility only; matrices/regrets intentionally omitted; no strength or discovery inference"}
 if not payload["pilot_holdout_world_seed_disjoint"]:raise AssertionError("pilot and holdout world streams match")
 atomic(out,payload);return 0
if __name__=="__main__":raise SystemExit(main())
