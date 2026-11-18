"""Reserve M726's fresh target frame after all pre-reservation gates pass."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/"mitsake"))
EXP=ROOT/"ai-vault-scrabble"/"AI_Vault"/"experiments"
FREEZE=EXP/"M-726_implementation_freeze.json";TIER=EXP/"M-726_tier1_validation.json"
PROBE=EXP/"M-726_retry1_runtime_probe.json";PREREG=EXP/"M-726_fill12_root_support_preregistration.md"
AMEND=EXP/"M-726_preregistration_amendment_runtime_retry.md";SLATE=EXP/"M-725_post_disposition_three_family_slate.md"
OUT=EXP/"M-726_seed_reservation.json";FRAME=(7260201,7260500)
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(v):return sha(json.dumps(v,sort_keys=True,separators=(",",":")).encode())
def main():
 if OUT.exists():raise FileExistsError("refusing to overwrite M726 reservation")
 f=json.loads(FREEZE.read_text(encoding="utf-8"));fb=dict(f);fh=fb.pop("freeze_sha256",None)
 if f.get("status")!="FROZEN_PRE_COLLECTION" or fh!=canon(fb) or f.get("target_seed_frame")!=list(FRAME):raise RuntimeError("M726 source freeze invalid")
 for p,k in ((TIER,"tier1_sha256"),(PROBE,"probe_sha256")):
  d=json.loads(p.read_text(encoding="utf-8"));body=dict(d);claimed=body.pop(k,None)
  if claimed!=canon(body):raise RuntimeError(f"M726 checksum invalid: {p.name}")
  expected=f["tier1_sha256"] if p==TIER else f["runtime_probe_sha256"]
  if claimed!=expected:raise RuntimeError(f"M726 frozen linkage invalid: {p.name}")
 if f["preregistration_sha256"]!=sha(PREREG.read_bytes()) or f["runtime_retry_amendment_sha256"]!=sha(AMEND.read_bytes()) or f["three_family_slate_sha256"]!=sha(SLATE.read_bytes()):raise RuntimeError("M726 protocol linkage mismatch")
 from scrabble_engine.benchmark_seeds import validate_panel_seeds
 err=validate_panel_seeds(FRAME[0],FRAME[1]-FRAME[0]+1)
 if err:raise RuntimeError(err)
 doc={"experiment":"M726","status":"RESERVED_PRE_COLLECTION","seed_frame":list(FRAME),
  "root_quota":20,"minimum_roots":16,"max_source_games":300,
  "implementation_freeze_sha256":sha(FREEZE.read_bytes()),"tier1_validation_sha256":f["tier1_sha256"],
  "runtime_probe_sha256":f["runtime_probe_sha256"],"preregistration":PREREG.name,
  "runtime_retry_amendment":AMEND.name,"three_family_slate":SLATE.name,
  "discovery_calls_per_arm":192,"validation_calls":256,"total_calls_per_root":640,
  "seedfree_values_used_for_selection_or_tuning":False,"prior_experiment_roots_or_seeds_reused":False}
 doc["reservation_sha256"]=canon(doc);OUT.write_text(json.dumps(doc,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({"status":doc["status"],"seed_frame":FRAME,"reservation_sha256":doc["reservation_sha256"]},indent=2))
if __name__=="__main__":main()
