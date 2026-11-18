"""M704 profile-conditioned phase-temperature fitting and sealed confirmation scorer."""
from __future__ import annotations
import hashlib,importlib.util,json,math,sys
from collections import Counter
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2];ENGINE=ROOT/"mitsake";EXP=ROOT/"ai-vault-scrabble/AI_Vault/experiments"
SCORER=ENGINE/"scripts/m632_score_phase_policy.py";FREEZE=EXP/"M-704_implementation_freeze.json"
PROFILES=(("macondo-hasty",20296458),("macondo-simming",20296478));CONFIRM=(("macondo-hasty",20296498),("macondo-simming",20296518))
TEMPS=(2,3,4,6,8);BOOT_REPS=20000;BOOT_SEED=70420261117

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write_new(p,obj):
 if p.exists():raise FileExistsError(f"refusing to overwrite {p}")
 p.write_text(json.dumps(obj,sort_keys=True,indent=2)+"\n",encoding="utf-8")
def verify_sources():
 f=json.loads(FREEZE.read_text(encoding="utf-8"))
 if f.get("status")!="FROZEN_PRE_COLLECTION":raise RuntimeError("M704 source freeze inactive")
 for rel,h in f["source_sha256"].items():
  if sha(ROOT/rel)!=h:raise RuntimeError(f"M704 frozen source changed: {rel}")
 return f
def scorer_module():
 spec=importlib.util.spec_from_file_location("m704_m632_scorer",SCORER)
 if spec is None or spec.loader is None:raise RuntimeError("cannot load frozen M632 scorer")
 mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
def normalize(src:Path,dst:Path,profile:str):
 if dst.exists():raise FileExistsError(f"normalized stream exists: {dst}")
 with src.open("r",encoding="utf-8") as inp,dst.open("x",encoding="utf-8") as out:
  for line_no,line in enumerate(inp,1):
   row=json.loads(line);actor=row.get("agent_id")
   if actor==profile:row["agent_id"]="macondo-simming"
   elif actor!="search":raise AssertionError(("unexpected actor",profile,actor,line_no))
   out.write(json.dumps(row,separators=(",",":"))+"\n")
def panel_rows(stage,profile,base,manifest,mod):
 prefix=f"M-704_{stage}_{profile}_{base}_20games"
 panel_path=EXP/"bench-external"/f"{prefix}.json";turn_path=EXP/"bench-external"/f"{prefix}_turns.jsonl"
 record=next((x for x in manifest["profiles"] if x["opponent"]==profile),None)
 if not record or record.get("status")!="COMPLETE":raise AssertionError(("profile incomplete",profile))
 for key,path in (("panel",panel_path),("turns",turn_path)):
  rec=record[key]
  if rec["sha256"]!=sha(path) or rec["bytes"]!=path.stat().st_size:raise AssertionError(("artifact hash",profile,key))
 panel=json.loads(panel_path.read_text(encoding="utf-8"));lex=panel.get("lexicon_label",panel.get("lexicon",""))
 if panel.get("opponent_bot")!=profile or panel.get("opponent_version")!="v0.13.9+NWL23.kwg+cgp-bot" or str(lex).lower()!="nwl23" or panel.get("truncated_games",0)!=0 or not panel.get("turn_telemetry_includes_macondo_rack") or panel.get("turn_telemetry_includes_search_rack"):
  raise AssertionError(("panel identity/telemetry",profile))
 details=panel.get("games_detail",[]);seeds=list(range(base,base+20))
 if len(details)!=20 or [int(g["seed"]) for g in details]!=seeds or any(g.get("truncated") or not g.get("end_reason") for g in details):raise AssertionError(("seed/terminal coverage",profile))
 norm=EXP/"bench-external"/f"M-704_{stage}_{profile}_{base}_normalized_turns.jsonl";normalize(turn_path,norm,profile)
 rows,integrity=mod.extract_legal_action_rows(norm,seeds,20)
 if integrity["rack_leaks"]!=0 or integrity["legal_plays_replayed"]<200:raise AssertionError(("integrity/support",profile,integrity))
 return rows,integrity,{"panel_sha256":sha(panel_path),"turns_sha256":sha(turn_path),"normalized_turns_sha256":sha(norm)}
def phase_support(rows):
 result={}
 for phase in ("high_bag","low_bag"):
  x=[r for r in rows if r["phase"]==phase]
  result[phase]={"plays":len(x),"games":len({r["game_index"] for r in x})}
 return result
def fit_map(rows,mod,fallback=None):
 support=phase_support(rows);eligible={p:(v["plays"]>=30 and v["games"]>=10) for p,v in support.items()}
 high_grid=TEMPS if eligible["high_bag"] else (fallback[0] if fallback else 4,)
 low_grid=TEMPS if eligible["low_bag"] else (fallback[1] if fallback else 4,)
 best=None;score_rows=[]
 for th in high_grid:
  for tl in low_grid:
   score=mod.equal_game_score(mod.candidate_logp(rows,th,tl))
   deviation=abs(math.log(th/4))+abs(math.log(tl/4))
   candidate=(score,-deviation,-th,-tl)
   score_rows.append({"temperatures":[th,tl],"equal_game_log_likelihood":score})
   if best is None or candidate>best:best=candidate
 return (-best[2],-best[3]),{"support":support,"phase_fit_eligible":eligible,"candidate_scores":score_rows}
def offset_games(rows,offset):
 out=[]
 for r in rows:
  q=dict(r);q["game_index"]=int(r["game_index"])+offset;out.append(q)
 return out
def equal_profile_mean(profile_values):
 if not profile_values:raise ValueError("at least one profile is required")
 return float(np.mean([np.mean(np.asarray(profile_values[p],dtype=float)) for p in sorted(profile_values)]))
def dev_main():
 frozen=verify_sources();scorer=scorer_module();manifest_path=EXP/"M-704_development_collection_manifest.json"
 if (EXP/"M-704_development_analysis.json").exists() or (EXP/"M-704_selected_model_freeze.json").exists():raise SystemExit("M704 development analysis already started")
 manifest=json.loads(manifest_path.read_text(encoding="utf-8"))
 if manifest.get("status")!="COMPLETE":raise RuntimeError("development collection incomplete")
 data={};integrities={};artifact_hashes={}
 for profile,base in PROFILES:data[profile],integrities[profile],artifact_hashes[profile]=panel_rows("development",profile,base,manifest,scorer)
 supports={p:phase_support(rows) for p,rows in data.items()}
 for p,rows in data.items():
  if len(rows)<200 or len({r["game_index"] for r in rows})<15 or any(supports[p][ph]["plays"]<30 or supports[p][ph]["games"]<10 for ph in ("high_bag","low_bag")):
   raise RuntimeError(f"development support floor failed: {p} {supports[p]}")
 pooled_rows=offset_games(data["macondo-hasty"],0)+offset_games(data["macondo-simming"],100)
 shared_map,shared_fit=fit_map(pooled_rows,scorer)
 profiles={};selected_different=False
 for p,rows in data.items():
  m,fit=fit_map(rows,scorer,fallback=shared_map);diff={phase:m[i]!=shared_map[i] for i,phase in enumerate(("high_bag","low_bag"))}
  selected_different|=any(diff.values());profiles[p]={"temperatures":{"bag_count_before_ge_10":m[0],"bag_count_before_lt_10":m[1]},"deviation_from_shared":diff,"fit":fit,"training_games":20,"training_plays":len(rows)}
 if not selected_different:raise RuntimeError("profile maps collapse to shared control; do not collect confirmation")
 development={"experiment":"M704","stage":"development","status":"COMPLETE","shared_map":{"bag_count_before_ge_10":shared_map[0],"bag_count_before_lt_10":shared_map[1]},"shared_fit":shared_fit,"profile_models":profiles,"support":supports,"integrity":integrities,"artifacts":artifact_hashes,"frozen_collection_manifest_sha256":sha(manifest_path),"scorer_sha256":sha(Path(__file__)),"native_extension_sha256":frozen["native_extension_sha256"]}
 path=EXP/"M-704_development_analysis.json";write_new(path,development)
 models={"experiment":"M704","status":"FROZEN_BEFORE_CONFIRMATION_LABELS","shared_map":development["shared_map"],"profile_models":profiles,"development_analysis_sha256":sha(path),"development_manifest_sha256":sha(manifest_path),"scorer_sha256":sha(Path(__file__))}
 models["model_freeze_sha256"]=hashlib.sha256(json.dumps(models,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 write_new(EXP/"M-704_selected_model_freeze.json",models);print(json.dumps({"status":development["status"],"shared_map":models["shared_map"],"profile_maps":{p:v["temperatures"] for p,v in profiles.items()},"support":supports,"model_freeze_sha256":models["model_freeze_sha256"]},indent=2))
def _bootstrap(profile_deltas):
 rng=np.random.default_rng(BOOT_SEED);profiles=sorted(profile_deltas);arr={p:np.asarray(v,dtype=float) for p,v in profile_deltas.items()};samples=np.empty(BOOT_REPS)
 for i in range(BOOT_REPS):samples[i]=np.mean([np.mean(rng.choice(arr[p],size=len(arr[p]),replace=True)) for p in profiles])
 q=np.quantile(samples,[.025,.975]);return [float(q[0]),float(q[1])]
def confirm_main():
 frozen=verify_sources();models_path=EXP/"M-704_selected_model_freeze.json";models=json.loads(models_path.read_text(encoding="utf-8"));mcopy=models.copy();record=mcopy.pop("model_freeze_sha256",None)
 if record!=hashlib.sha256(json.dumps(mcopy,sort_keys=True,separators=(",",":")).encode()).hexdigest():raise RuntimeError("selected model freeze hash mismatch")
 manifest_path=EXP/"M-704_confirmation_collection_manifest.json";manifest=json.loads(manifest_path.read_text(encoding="utf-8"))
 if manifest.get("status")!="COMPLETE":raise RuntimeError("confirmation collection incomplete")
 scorer=scorer_module();per_profile={};support={};integrity={};artifacts={}
 for profile,base in CONFIRM:
  rows,integ,hashes=panel_rows("confirmation",profile,base,manifest,scorer);sup=phase_support(rows)
  if len(rows)<200 or len({r["game_index"] for r in rows})<15 or any(sup[ph]["plays"]<50 or sup[ph]["games"]<10 for ph in ("high_bag","low_bag")):
   raise RuntimeError(f"confirmation support floor failed: {profile} {sup}")
  temp=models["profile_models"][profile]["temperatures"];shared=models["shared_map"]
  tt=(temp["bag_count_before_ge_10"],temp["bag_count_before_lt_10"]);st=(shared["bag_count_before_ge_10"],shared["bag_count_before_lt_10"])
  base_log=scorer.candidate_logp(rows,*st);treat_log=scorer.candidate_logp(rows,*tt)
  ids=sorted(set(base_log)&set(treat_log));deltas=[float(np.mean(treat_log[g])-np.mean(base_log[g])) for g in ids]
  per_profile[profile]={"mean_gain_nats_per_play_equal_game":float(np.mean(deltas)),"game_deltas":deltas,"game_count":len(ids),"eligible_plays":len(rows),"temperatures":temp,"shared_temperatures":shared}
  support[profile]=sup;integrity[profile]=integ;artifacts[profile]=hashes
 all_deltas={p:v["game_deltas"] for p,v in per_profile.items()};primary=equal_profile_mean(all_deltas);ci=_bootstrap(all_deltas)
 for profile,vals in all_deltas.items():
  rng=np.random.default_rng(BOOT_SEED+(0 if profile=="macondo-hasty" else 1));a=np.asarray(vals);b=np.asarray([np.mean(rng.choice(a,size=len(a),replace=True)) for _ in range(BOOT_REPS)]);q=np.quantile(b,[.025,.975]);per_profile[profile]["bootstrap_ci95"]=[float(q[0]),float(q[1])]
 gate=primary>=.02 and ci[0]>0 and all(x["mean_gain_nats_per_play_equal_game"]>=-.02 for x in per_profile.values())
 result={"experiment":"M704","status":"COMPLETE","primary_family":"Data/opponent characterization","primary_equal_profile_gain_nats_per_play":primary,"stratified_game_bootstrap_ci95":ci,"profile_results":per_profile,"support":support,"integrity":integrity,"artifacts":artifacts,"model_freeze_sha256":record,"confirmation_manifest_sha256":sha(manifest_path),"confirmation_labels_used_once":True,"advancement_gate":gate,"interpretation":"action prediction only; no decision-value or strength inference"}
 result["analysis_elapsed_note"]="one-shot scorer; no refit or threshold change"
 write_new(EXP/"M-704_confirmation_analysis.json",result);print(json.dumps(result,indent=2))
def main():
 import argparse
 p=argparse.ArgumentParser();p.add_argument("stage",choices=("development","confirmation"));a=p.parse_args()
 if a.stage=="development":dev_main()
 else:confirm_main()
if __name__=="__main__":
 sys.path.insert(0,str(ENGINE));main()
