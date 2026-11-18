"""Open M705 rack labels only after predictions and their hashes are frozen."""
from __future__ import annotations
import hashlib,json,random,sys
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2];ENGINE=ROOT/"mitsake";EXP=ROOT/"ai-vault-scrabble/AI_Vault/experiments"
sys.path.insert(0,str(ENGINE))
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scrabble_engine.tiles import rack_token
from scrabble_engine.m705_model import TILE_TYPES,actual_rack_counts,brier
from m705_predict import board_rows,move_from_row,PROFILES,GAMES,verify_freeze_sources
FREEZE=EXP/"M-705_implementation_freeze.json";MANIFEST=EXP/"M-705_collection_manifest.json";PRED=EXP/"M-705_label_blind_predictions.json";PRED_FREEZE=EXP/"M-705_prediction_freeze.json";OUT=EXP/"M-705_confirmation_analysis.json"
BOOT_REPS=20000;BOOT_SEED=70520261117
def sha_bytes(x):return hashlib.sha256(x).hexdigest()
def sha(p):return sha_bytes(p.read_bytes())
def bootstrap(profile_values):
 rng=np.random.default_rng(BOOT_SEED);profiles=sorted(profile_values);arr={p:np.asarray(profile_values[p],dtype=float) for p in profiles};draw=np.empty(BOOT_REPS)
 for i in range(BOOT_REPS):draw[i]=np.mean([np.mean(rng.choice(arr[p],size=len(arr[p]),replace=True)) for p in profiles])
 q=np.quantile(draw,[.025,.975]);return [float(q[0]),float(q[1])]
def main():
 if OUT.exists():raise FileExistsError("M705 scoring output already exists")
 frozen=json.loads(FREEZE.read_text(encoding="utf-8"));verify_freeze_sources(frozen);manifest=json.loads(MANIFEST.read_text(encoding="utf-8"));predbytes=PRED.read_bytes();prediction_freeze=json.loads(PRED_FREEZE.read_text(encoding="utf-8"));pred=json.loads(predbytes)
 if manifest.get("status")!="COMPLETE" or prediction_freeze.get("status")!="PREDICTIONS_FROZEN_BEFORE_LABEL_SCORING" or prediction_freeze.get("prediction_sha256")!=sha_bytes(predbytes) or pred.get("status")!="LABEL_BLIND_PREDICTIONS_FROZEN":raise SystemExit("M705 prediction/data freeze invalid; labels remain sealed")
 if pred.get("models",{}).get("m704_model_freeze_sha256")!=frozen.get("m704_selected_map_freeze_sha256"):raise SystemExit("M704 model provenance mismatch")
 indexed={p:defaultdict(dict) for p,_ in PROFILES}
 for item in pred["predictions"]:indexed[item["profile"]][int(item["game_index"])][int(item["turn_index"])]=item
 lex=get_cached_lexicon(str(default_lexicon_path()));game_scores={p:[] for p,_ in PROFILES};profile_phase={p:{ph:[] for ph in ("high_bag","low_bag")} for p,_ in PROFILES};runtime={p:{"calls":0,"within_cap":0,"fallbacks":0} for p,_ in PROFILES};integrity={}
 for profile,base in PROFILES:
  record=next(r for r in manifest["profiles"] if r["opponent"]==profile);panel_path=EXP/"bench-external"/f"M-705_{profile}_{base}_40games.json";turn_path=EXP/"bench-external"/f"M-705_{profile}_{base}_40games_turns.jsonl"
  for key,path in (("panel",panel_path),("turns",turn_path)):
   if record[key]["sha256"]!=sha(path) or record[key]["bytes"]!=path.stat().st_size:raise AssertionError(("artifact hash",profile,key))
  panel=json.loads(panel_path.read_text(encoding="utf-8"));games=panel.get("games_detail",[]);raw=[json.loads(l) for l in turn_path.read_text(encoding="utf-8").splitlines() if l.strip()];by=defaultdict(list)
  for row in raw:by[int(row["game_index"])].append(row)
  if len(games)!=GAMES or sorted(by)!=list(range(GAMES)) or sum(bool(g.get("agent_a_starts")) for g in games)!=20:raise AssertionError(("game or seat coverage",profile))
  game_integrity={"games":0,"turn_rows":0,"legal_rows":0,"rack_label_checks":0,"selected_states":0,"seat_a_starts":20,"seat_b_starts":20}
  for gi in range(GAMES):
   seed=base+gi;detail=games[gi];records=sorted(by[gi],key=lambda x:int(x["turn_index"]))
   if int(detail["seed"])!=seed or detail.get("truncated") or not detail.get("end_reason") or not records or not records[-1].get("game_over"):raise AssertionError(("terminal/seed",profile,seed))
   if [int(x["turn_index"]) for x in records]!=list(range(len(records))):raise AssertionError(("turn continuity",profile,seed))
   game=Game.new(lex,seed=seed);search_seat=int(records[0]["search_seat"]);deltas={arm:[] for arm in ("profile","shared","phase_schedule")};uniform_scores=[];selected_here=0
   for row in records:
    turn=int(row["turn_index"])
    if game.turn!=int(row["player"]) or game.scores!=row["scores_before"] or board_rows(game)!=row["board_before"] or len(game.bag)!=int(row["bag_count_before"]) or [len(r) for r in game.racks]!=row["rack_sizes_before"]:raise AssertionError(("public prestate",profile,seed,turn))
    if int(row["player"])==search_seat:
     if "acting_rack_before" in row:raise AssertionError(("search rack leak",profile,seed,turn))
     key=indexed[profile][gi].get(turn)
     if key:
      if key["seed"]!=seed or key["rack_size"]!=len(game.racks[1-search_seat]):raise AssertionError(("prediction state mismatch",profile,seed,turn))
      actual=actual_rack_counts(game.racks[1-search_seat]);n=len(game.racks[1-search_seat])
      for arm in deltas:
       pred_arm=key["arms"][arm];probs=pred_arm["probabilities"]
       deltas[arm].append(brier(probs,actual,n));runtime[profile]["calls"]+=1
       runtime[profile]["within_cap"]+=int(pred_arm["elapsed_ms"]<=500.0 and pred_arm["updated"])
       runtime[profile]["fallbacks"]+=int(pred_arm["fallback"])
      uniform_scores.append(brier(key["uniform_probabilities"],actual,n));profile_phase[profile][key["phase"]].append({"profile":profile,"game_index":gi,"score_delta":deltas["profile"][-1]-deltas["shared"][-1]})
      selected_here+=1;game_integrity["selected_states"]+=1
    else:
     if row.get("acting_rack_before")!=rack_token(game.racks[game.turn]):raise AssertionError(("Macondo acting rack mismatch",profile,seed,turn))
     game_integrity["rack_label_checks"]+=1
    move=move_from_row(row)
    if move.kind=="play":game_integrity["legal_rows"]+=1
    game.apply(move)
    if board_rows(game)!=row["board_after"] or game.scores!=row["scores_after"] or len(game.bag)!=int(row["bag_count_after"]) or [len(r) for r in game.racks]!=row["rack_sizes_after"]:raise AssertionError(("public poststate",profile,seed,turn))
    game_integrity["turn_rows"]+=1
   if selected_here:
    for arm in deltas:
     if not deltas[arm]:raise AssertionError("missing paired prediction")
    game_scores[profile].append({"game_index":gi,"treatment":float(np.mean(deltas["profile"])),"shared":float(np.mean(deltas["shared"])),"phase_schedule":float(np.mean(deltas["phase_schedule"])),"uniform":float(np.mean(uniform_scores)),"state_count":selected_here})
   game_integrity["games"]+=1
  expected_states=sum(len(v) for v in indexed[profile].values())
  if game_integrity["selected_states"]!=expected_states:raise AssertionError(("prediction state coverage",profile,game_integrity["selected_states"],expected_states))
  integrity[profile]=game_integrity
 all_deltas={p:[g["treatment"]-g["shared"] for g in gs] for p,gs in game_scores.items()}
 profile_results={}
 for p,gs in game_scores.items():
  delta=float(np.mean(all_deltas[p]));base=float(np.mean([g["shared"] for g in gs]));treat=float(np.mean([g["treatment"] for g in gs]));sched=float(np.mean([g["phase_schedule"] for g in gs]));uniform=float(np.mean([g["uniform"] for g in gs]))
  rng=np.random.default_rng(BOOT_SEED+(0 if p=="macondo-hasty" else 1));arr=np.asarray(all_deltas[p]);samples=np.asarray([np.mean(rng.choice(arr,size=len(arr),replace=True)) for _ in range(BOOT_REPS)]);q=np.quantile(samples,[.025,.975])
  profile_results[p]={"game_count":len(gs),"mean_treatment_brier":treat,"mean_shared_brier":base,"mean_phase_schedule_brier":sched,"mean_uniform_brier":uniform,"treatment_minus_shared_brier":delta,"profile_bootstrap_ci95":[float(q[0]),float(q[1])],"treatment_minus_phase_schedule_brier":treat-sched,"treatment_minus_uniform_brier":treat-uniform,"game_scores":gs,"support_by_phase":{ph:sum(1 for x in profile_phase[p][ph]) for ph in ("high_bag","low_bag")},"runtime":runtime[p],"within_cap_fraction":runtime[p]["within_cap"]/max(1,runtime[p]["calls"])}
 primary=float(np.mean([v["treatment_minus_shared_brier"] for v in profile_results.values()]));ci=bootstrap(all_deltas);uniform_gap=float(np.mean([v["treatment_minus_uniform_brier"] for v in profile_results.values()]));
 floors=all(len(profile_phase[p][ph])>=8 for p,_ in PROFILES for ph in ("high_bag","low_bag")) and all(v["game_count"]>=30 for v in profile_results.values())
 gate=floors and ci[1]<-0.00001 and all(v["treatment_minus_shared_brier"]<=0.00010 for v in profile_results.values()) and uniform_gap<=0.00010 and all(v["within_cap_fraction"]>=0.75 for v in profile_results.values())
 result={"experiment_id":"M705","status":"COMPLETE","primary_family":"Belief state, rack inference, and hidden-information modeling","primary_treatment_minus_shared_brier":primary,"stratified_game_bootstrap_ci95":ci,"profile_results":profile_results,"integrity":integrity,"phase_support":{p:{ph:len(profile_phase[p][ph]) for ph in ("high_bag","low_bag")} for p,_ in PROFILES},"uniform_guard_equal_profile_gap":uniform_gap,"all_frozen_gates_pass":gate,"bootstrap_replicates":BOOT_REPS,"bootstrap_seed":BOOT_SEED,"prediction_freeze_sha256":sha(PRED_FREEZE),"collection_manifest_sha256":sha(MANIFEST),"m704_selected_model_freeze_sha256":pred["models"]["m704_model_freeze_sha256"],"interpretation":"rack-composition prediction only; no decision-value or playing-strength inference"}
 OUT.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n",encoding="utf-8");print(json.dumps({"status":result["status"],"primary_treatment_minus_shared_brier":primary,"ci95":ci,"profile_gains":{p:v["treatment_minus_shared_brier"] for p,v in profile_results.items()},"phase_support":result["phase_support"],"all_frozen_gates_pass":gate},indent=2))
if __name__=="__main__":main()
