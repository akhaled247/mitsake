"""Replay M705 public histories and freeze rack predictions before labels are read."""
from __future__ import annotations
import hashlib,json,random,sys,time
from collections import Counter,defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];ENGINE=ROOT/"mitsake";EXP=ROOT/"ai-vault-scrabble/AI_Vault/experiments"
sys.path.insert(0,str(ENGINE))
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scrabble_engine.moves import Move
from scrabble_engine.opponent_belief import update_rack_posterior,phase_conditioned_action_temperature,observed_action_bag_before
from scrabble_engine.rules import Placement
from scrabble_engine.m705_model import TILE_TYPES,arm_temperatures,rack_distribution,uniform_distribution,expected_search_seat
FREEZE=EXP/"M-705_implementation_freeze.json";COLLECTION=EXP/"M-705_collection_manifest.json"
MODEL_FREEZE=EXP/"M-704_selected_model_freeze.json";PREDICTIONS=EXP/"M-705_label_blind_predictions.json";PREDICTION_FREEZE=EXP/"M-705_prediction_freeze.json"
PROFILES=(("macondo-hasty",20296538),("macondo-simming",20296578));GAMES=40
def sha_bytes(data:bytes)->str:return hashlib.sha256(data).hexdigest()
def sha(path:Path)->str:return sha_bytes(path.read_bytes())
def verify_freeze_sources(frozen):
 for rel,digest in frozen["source_sha256"].items():
  if sha(ROOT/rel)!=digest:raise RuntimeError(f"frozen M705 source changed: {rel}")
 for rel,digest in frozen["binary_sha256"].items():
  if sha(ROOT/rel)!=digest:raise RuntimeError(f"frozen M705 binary changed: {rel}")
def board_rows(game):
 return ["".join("." if t is None else t.letter.lower() if t.is_blank else t.letter for t in row) for row in game.board.grid]
def move_from_row(row):
 kind=row["move_kind"]
 if kind=="pass":return Move(kind="pass")
 if kind=="exchange":
  note=row["move_notation"]
  if not note.startswith("EXCH "):raise AssertionError(("bad exchange notation",note))
  return Move(kind="exchange",exchange=tuple(note[5:].replace(" ","")))
 if kind!="play":raise AssertionError(("unknown move kind",kind))
 placements=[]
 for r,(before,after) in enumerate(zip(row["board_before"],row["board_after"])):
  if len(before)!=15 or len(after)!=15:raise AssertionError("board width mismatch")
  for c,(old,new) in enumerate(zip(before,after)):
   if old=="." and new!=".":placements.append(Placement(r,c,new.upper(),new.islower()))
   elif old!=new:raise AssertionError(("board overwritten",r,c,old,new))
 if not placements:raise AssertionError(("play without placements",row["seed"],row["turn_index"]))
 return Move(kind="play",placements=tuple(placements))
def predict_arm(state,temperature):
 started=time.perf_counter();posterior=update_rack_posterior(state["previous_view"],state["previous_move"],state["current_view"],rng=random.Random(state["proposal_seed"]),particle_budget=64,temperature=temperature,normalized_softmax=True,batch_normalized_softmax=True,max_inference_seconds=.500,inference_batch_size=64,deadline_aware_batch=True,leave_coefficient=1.0)
 probs=rack_distribution(posterior.particles,state["current_view"].opponent_rack_size)
 fallback=not posterior.updated or not probs
 if fallback:probs=uniform_distribution(state["current_view"].unseen)
 return {"temperature":temperature,"probabilities":probs,"updated":bool(posterior.updated),"fallback_reason":posterior.fallback_reason,"particle_count":int(posterior.particle_count),"effective_sample_size":float(posterior.effective_sample_size),"elapsed_ms":(time.perf_counter()-started)*1000.0,"fallback":fallback}
def replay_select(profile,base,turns,panel,lexicon):
 by_game=defaultdict(list)
 for row in turns:by_game[int(row["game_index"])].append(row)
 expected_seeds=list(range(base,base+GAMES));games=panel["games_detail"]
 if sorted(by_game)!=list(range(GAMES)) or len(games)!=GAMES or [int(g["seed"]) for g in games]!=expected_seeds:raise AssertionError(("game/seed coverage",profile))
 seats=sum(bool(g["agent_a_starts"]) for g in games)
 if seats!=20:raise AssertionError(("seat balance",profile,seats))
 selected=[];coverage=[];replay_count=0
 for gi,seed in enumerate(expected_seeds):
  records=sorted(by_game[gi],key=lambda r:int(r["turn_index"]))
  if [int(r["turn_index"]) for r in records]!=list(range(len(records))) or not records or len(records)>100:raise AssertionError(("turn sequence",profile,seed))
  detail=games[gi]
  expected_seat=expected_search_seat(gi)
  if detail.get("truncated") or not detail.get("end_reason") or not records[-1].get("game_over"):raise AssertionError(("nonterminal game",profile,seed))
  if int(records[0]["search_seat"])!=expected_seat or any(int(r["search_seat"])!=expected_seat for r in records) or bool(detail["agent_a_starts"])!=(expected_seat==0):raise AssertionError(("seat schedule mismatch",profile,seed))
  game=Game.new(lexicon,seed=seed);search_seat=int(records[0]["search_seat"]);search_plays=0;prev_search_view=prev_search_move=None;prev_row=None;phases=set()
  for row in records:
   turn=int(row["turn_index"])
   if int(row.get("seed",seed))!=seed:raise AssertionError(("turn seed mismatch",profile,seed,turn))
   if game.turn!=int(row["player"]) or game.scores!=row["scores_before"] or board_rows(game)!=row["board_before"] or len(game.bag)!=int(row["bag_count_before"]) or [len(r) for r in game.racks]!=row["rack_sizes_before"]:raise AssertionError(("public prestate",profile,seed,turn))
   expected_actor="search" if int(row["player"])==search_seat else profile
   if row.get("agent_id")!=expected_actor:raise AssertionError(("actor/profile mismatch",profile,seed,turn,row.get("agent_id")))
   if int(row["player"])==search_seat and "acting_rack_before" in row:raise AssertionError(("search rack leak",profile,seed,turn))
   view=game.public_view()
   if (game.turn==search_seat and search_plays>=5 and prev_row is not None and int(prev_row["player"])!=search_seat and prev_row["move_kind"]=="play" and prev_search_view is not None and prev_search_move is not None and prev_search_move.kind=="play" and 1<=len(prev_search_move.placements)<=6):
    bag_before=observed_action_bag_before(prev_search_view,prev_search_move,view)
    phase="high_bag" if bag_before is not None and bag_before>=10 else "low_bag"
    if bag_before is not None and bag_before>0 and len(game.bag)>0 and phase not in phases:
     phases.add(phase);selected.append({"profile":profile,"game_index":gi,"seed":seed,"turn_index":turn,"phase":phase,"bag_before":int(bag_before),"current_bag":len(game.bag),"previous_view":prev_search_view,"previous_move":prev_search_move,"current_view":view,"proposal_seed":seed*1009+turn})
   move=move_from_row(row);game.apply(move)
   if board_rows(game)!=row["board_after"] or game.scores!=row["scores_after"] or len(game.bag)!=int(row["bag_count_after"]) or [len(r) for r in game.racks]!=row["rack_sizes_after"]:raise AssertionError(("public poststate",profile,seed,turn))
   if int(row["player"])==search_seat:
    if move.kind=="play":search_plays+=1
    prev_search_view,prev_search_move=view,move
   prev_row=row;replay_count+=1
  coverage.append({"profile":profile,"game_index":gi,"seed":seed,"selected_phases":sorted(phases),"turn_rows":len(records)})
 support={phase:len({s["game_index"] for s in selected if s["phase"]==phase}) for phase in ("high_bag","low_bag")}
 return {"games":GAMES,"game_groups_with_state":len({s["game_index"] for s in selected}),"selected_state_count":len(selected),"distinct_games_by_phase":support,"seat_a_starts":seats,"seat_b_starts":GAMES-seats,"public_turn_rows_replayed":replay_count,"coverage":coverage},selected
def main():
 if PREDICTIONS.exists() or PREDICTION_FREEZE.exists():raise SystemExit("M705 predictions already started")
 frozen=json.loads(FREEZE.read_text(encoding="utf-8"));verify_freeze_sources(frozen);models=json.loads(MODEL_FREEZE.read_text(encoding="utf-8"));copy=models.copy();model_hash=copy.pop("model_freeze_sha256",None)
 if model_hash!=hashlib.sha256(json.dumps(copy,sort_keys=True,separators=(",",":")).encode()).hexdigest() or models.get("status")!="FROZEN_BEFORE_CONFIRMATION_LABELS":raise SystemExit("M704 selected map freeze invalid")
 if model_hash!=frozen.get("m704_selected_map_freeze_sha256"):raise SystemExit("M704 selected map does not match M705 freeze")
 collection=json.loads(COLLECTION.read_text(encoding="utf-8"))
 if collection.get("status")!="COMPLETE":raise SystemExit("M705 collection incomplete")
 lex=get_cached_lexicon(str(default_lexicon_path()));selected=[];replays={};data_hashes={}
 for profile,base in PROFILES:
  row=next(x for x in collection["profiles"] if x["opponent"]==profile)
  panel_path=EXP/"bench-external"/f"M-705_{profile}_{base}_40games.json";turn_path=EXP/"bench-external"/f"M-705_{profile}_{base}_40games_turns.jsonl"
  for key,path in (("panel",panel_path),("turns",turn_path)):
   item=row[key]
   if item["sha256"]!=sha(path) or item["bytes"]!=path.stat().st_size:raise AssertionError(("artifact hash",profile,key))
  panel=json.loads(panel_path.read_text(encoding="utf-8"));lex_label=str(panel.get("lexicon_label",panel.get("lexicon",""))).lower()
  if panel.get("opponent_bot")!=profile or panel.get("opponent_version")!="v0.13.9+NWL23.kwg+cgp-bot" or lex_label!="nwl23" or panel.get("truncated_games",0)!=0 or not panel.get("turn_telemetry_includes_macondo_rack") or panel.get("turn_telemetry_includes_search_rack"):raise AssertionError(("panel identity",profile))
  raw=turn_path.read_bytes();records=[json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
  # Rack labels are removed before any state selection or posterior computation.
  blind=[{k:v for k,v in item.items() if k!="acting_rack_before"} for item in records]
  summary,states=replay_select(profile,base,blind,panel,lex);replays[profile]=summary;data_hashes[profile]={"panel_sha256":sha(panel_path),"turns_sha256":sha(turn_path)}
  if summary["game_groups_with_state"]<30 or any(summary["distinct_games_by_phase"][p]<8 for p in ("high_bag","low_bag")):raise SystemExit(f"M705 cohort support infeasible for {profile}: {summary['distinct_games_by_phase']}; labels unopened")
  for state in states:
   temps=arm_temperatures(profile,state["bag_before"],models);temps["phase_schedule"]=phase_conditioned_action_temperature(state["previous_view"],state["previous_move"],state["current_view"])
   arms={name:predict_arm(state,temp) for name,temp in temps.items()}
   selected.append({"profile":profile,"game_index":state["game_index"],"seed":state["seed"],"turn_index":state["turn_index"],"phase":state["phase"],"bag_before":state["bag_before"],"current_bag":state["current_bag"],"rack_size":state["current_view"].opponent_rack_size,"proposal_seed":state["proposal_seed"],"uniform_probabilities":uniform_distribution(state["current_view"].unseen),"arms":arms})
 predictions={"experiment_id":"M705","status":"LABEL_BLIND_PREDICTIONS_FROZEN","primary_family":"Belief state, rack inference, and hidden-information modeling","models":{"m704_model_freeze_sha256":model_hash,"profile_maps":{p:models["profile_models"][p]["temperatures"] for p,_ in PROFILES},"shared_map":models["shared_map"]},"particle_budget":64,"inference_deadline_ms":500,"inference_batch_size":64,"leave_coefficient":1.0,"replay":replays,"data_artifacts":data_hashes,"tile_type_order":list(TILE_TYPES),"predictions":selected}
 payload=(json.dumps(predictions,sort_keys=True,indent=2)+"\n").encode("utf-8");PREDICTIONS.write_bytes(payload)
 freeze_record={"experiment_id":"M705","status":"PREDICTIONS_FROZEN_BEFORE_LABEL_SCORING","prediction_sha256":sha_bytes(payload),"prediction_bytes":len(payload),"data_hashes":data_hashes,"state_count":len(selected),"m704_model_freeze_sha256":model_hash}
 PREDICTION_FREEZE.write_text(json.dumps(freeze_record,sort_keys=True,indent=2)+"\n",encoding="utf-8");print(json.dumps({"status":predictions["status"],"states":len(selected),"replay":{p:{"states":r["selected_state_count"],"phase_games":r["distinct_games_by_phase"]} for p,r in replays.items()},"prediction_sha256":freeze_record["prediction_sha256"]},indent=2))
if __name__=="__main__":main()
