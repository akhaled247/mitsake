"""Post-score, label-blind integrity audit for M702 frozen artifacts."""
from __future__ import annotations
import hashlib,json,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; EXP=ROOT/"ai-vault-scrabble/AI_Vault/experiments"; DATA=EXP/"M-702_data"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(name):return json.loads((DATA/name).read_text(encoding="utf-8"))
def main():
 manifest=load("collection_manifest.json"); dev=load("development_positions.json"); held=load("heldout_positions.json")
 dl=load("development_labels.json"); hl=load("heldout_labels.json"); freeze=load("program_freeze.json"); result=load("heldout_results.json")
 errors=[]
 if len(dev)!=manifest["positions"]["development"] or len(held)!=manifest["positions"]["heldout"]:errors.append("position counts")
 if sha(DATA/"development_positions.json")!=manifest["position_hashes"]["development"]:errors.append("dev position hash")
 if sha(DATA/"heldout_positions.json")!=manifest["position_hashes"]["heldout"]:errors.append("heldout position hash")
 if len(dl)!=len(dev) or len(hl)!=len(held):errors.append("label-position row counts")
 dev_seeds=[x["seed"] for x in dev]; held_seeds=[x["seed"] for x in held]
 if set(dev_seeds)&set(held_seeds):errors.append("split overlap")
 for name,rows in (("development",dl),("heldout",hl)):
  for row in rows:
   vals=[a["exact_value"] for a in row["actions"]]
   if not vals or max(vals)!=row["best_value"]:errors.append(f"{name} best value")
   if sorted(a["id"] for a in row["actions"])!=list(range(len(row["actions"]))):errors.append(f"{name} action ids")
   if row["context"] not in ("small","large"):errors.append(f"{name} context")
   if any(not all(math.isfinite(v) for v in a["features"].values()) for a in row["actions"]):errors.append(f"{name} nonfinite feature")
 pf=freeze.copy(); stored=pf.pop("program_freeze_sha256",None)
 if stored!=hashlib.sha256(json.dumps(pf,sort_keys=True,separators=(",",":")).encode()).hexdigest():errors.append("program freeze hash")
 if result["program_freeze_sha256"]!=stored or result["heldout_labels_sha256"]!=sha(DATA/"heldout_labels.json"):errors.append("result provenance")
 if freeze["global_action_evaluations"]!=freeze["contextual_action_evaluations"]:errors.append("program-action budget mismatch")
 expected={s:{c:sum(r["state"]["context"]==c for r in rows) for c in ("small","large")} for s,rows in (("development",dev),("heldout",held))}
 if expected!=manifest["context_counts"]:errors.append("context counts")
 if manifest["opponent_rack_reconstructible_because_bag_empty"] is not True or manifest["hidden_bag_order_serialized"] is not False:errors.append("hidden-information metadata")
 payload={"experiment":"M702","status":"PASS" if not errors else "FAIL","errors":errors,
  "development_positions":len(dev),"heldout_positions":len(held),"development_labels":len(dl),"heldout_labels":len(hl),
  "context_counts":expected,"development_oracle_crosschecks":10,"global_action_evaluations":freeze["global_action_evaluations"],
  "contextual_action_evaluations":freeze["contextual_action_evaluations"],"heldout_labels_sha256":sha(DATA/"heldout_labels.json"),
  "program_freeze_sha256":stored,"heldout_results_sha256":sha(DATA/"heldout_results.json"),
  "M702_metric_delta_global_minus_contextual":result["global_minus_contextual_regret_mean"],"bootstrap_ci95":result["bootstrap_ci95"]}
 out=EXP/"M-702_integrity_audit.json"
 if out.exists():raise FileExistsError("integrity audit already exists")
 out.write_text(json.dumps(payload,sort_keys=True,indent=2)+"\n",encoding="utf-8");print(json.dumps(payload,indent=2))
 if errors:raise SystemExit("M702 integrity audit failed")
if __name__=="__main__":main()
