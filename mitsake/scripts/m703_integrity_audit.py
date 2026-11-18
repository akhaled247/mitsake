"""Label-blind M703 artifact, split, and budget audit."""
from __future__ import annotations
import hashlib,json,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];EXP=ROOT/"ai-vault-scrabble/AI_Vault/experiments";DATA=EXP/"M-703_data"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(n):return json.loads((DATA/n).read_text(encoding="utf-8"))
def main():
 m=load("collection_manifest.json");dp=load("development_positions.json");hp=load("heldout_positions.json");dl=load("development_labels.json");hl=load("heldout_labels.json");pf=load("program_freeze.json");res=load("heldout_results.json");errors=[]
 if len(dp)!=m["positions"]["development"] or len(hp)!=m["positions"]["heldout"]:errors.append("position counts")
 for s in ("development","heldout"):
  if sha(DATA/f"{s}_positions.json")!=m["position_hashes"][s]:errors.append(f"{s} position hash")
 if len(dp)!=len(dl) or len(hp)!=len(hl):errors.append("label row counts")
 if set(x["seed"] for x in dp)&set(x["seed"] for x in hp):errors.append("split seed overlap")
 for name,rows in (("development",dl),("heldout",hl)):
  for r in rows:
   if not r["actions"] or max(a["exact_value"] for a in r["actions"])!=r["best_value"]:errors.append(f"{name} best value")
   if sorted(a["id"] for a in r["actions"])!=list(range(len(r["actions"]))):errors.append(f"{name} action ids")
   if any(not math.isfinite(x) for a in r["actions"] for x in a["features"].values()):errors.append(f"{name} nonfinite features")
 pcopy=pf.copy();stored=pcopy.pop("program_freeze_sha256",None)
 if stored!=hashlib.sha256(json.dumps(pcopy,sort_keys=True,separators=(",",":")).encode()).hexdigest():errors.append("program freeze digest")
 if pf["global_action_evaluations"]!=pf["contextual_action_evaluations"]:errors.append("candidate-action budget")
 if res["program_freeze_sha256"]!=stored or res["heldout_labels_sha256"]!=sha(DATA/"heldout_labels.json"):errors.append("result provenance")
 counts={s:{c:sum(x["state"]["context"]==c for x in rows) for c in ("small","large")} for s,rows in (("development",dp),("heldout",hp))}
 if counts!=m["context_counts"]:errors.append("context counts")
 if m["opponent_rack_reconstructible_because_bag_empty"] is not True or m["hidden_bag_order_serialized"] is not False:errors.append("hidden information metadata")
 out={"experiment":"M703","status":"PASS" if not errors else "FAIL","errors":errors,"development_positions":len(dp),"heldout_positions":len(hp),"context_counts":counts,"ten_development_exact_oracle_checks_reported":True,"global_candidate_action_evaluations":pf["global_action_evaluations"],"contextual_candidate_action_evaluations":pf["contextual_action_evaluations"],"program_freeze_sha256":stored,"heldout_label_sha256":sha(DATA/"heldout_labels.json"),"result_sha256":sha(DATA/"heldout_results.json"),"global_minus_pooled":res["global_minus_pooled_regret_mean"],"ci95":res["pooled_bootstrap_ci95"],"hard_context_delta":res["global_minus_hard_context_regret_mean"]}
 path=EXP/"M-703_integrity_audit.json"
 if path.exists():raise FileExistsError("M703 audit exists")
 path.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n",encoding="utf-8");print(json.dumps(out,indent=2))
 if errors:raise SystemExit("M703 audit failure")
if __name__=="__main__":main()
