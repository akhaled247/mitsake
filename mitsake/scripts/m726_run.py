"""One-shot M726 target evaluation. A reserved-frame failure is terminal."""
from __future__ import annotations
import hashlib,json,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/"mitsake"));sys.path.insert(0,str(ROOT/"mitsake"/"scripts"))
EXP=ROOT/"ai-vault-scrabble"/"AI_Vault"/"experiments"
FREEZE=EXP/"M-726_implementation_freeze.json";RESERVE=EXP/"M-726_seed_reservation.json"
COHORT=EXP/"M-726_target_cohort.json";OUT=EXP/"M-726_target_results.json";ROWS=EXP/"M-726_target_rows.jsonl"
SPLIT_CAP=14400.0
from m726_eval_root import evaluate_root
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(v):return sha(json.dumps(v,sort_keys=True,separators=(",",":")).encode())
def checked(path,status,field):
 d=json.loads(path.read_text(encoding="utf-8"));b=dict(d);claim=b.pop(field,None)
 if d.get("status")!=status or claim!=canon(b):raise RuntimeError(f"M726 status/checksum failure: {path.name}")
 return d
def main():
 if OUT.exists() or ROWS.exists():raise FileExistsError("refusing to overwrite M726 target results")
 freeze=checked(FREEZE,"FROZEN_PRE_COLLECTION","freeze_sha256")
 reserve=checked(RESERVE,"RESERVED_PRE_COLLECTION","reservation_sha256")
 cohort=checked(COHORT,"COHORT_FROZEN","cohort_sha256")
 if (len(cohort.get("roots",[]))!=20 or cohort.get("root_count")!=20
  or cohort.get("implementation_freeze_sha256")!=sha(FREEZE.read_bytes())
  or cohort.get("seed_reservation_sha256")!=sha(RESERVE.read_bytes())
  or reserve.get("implementation_freeze_sha256")!=sha(FREEZE.read_bytes())
  or cohort.get("seed_frame")!=reserve.get("seed_frame")):
  raise RuntimeError("M726 freeze/reservation/cohort linkage failed")
 lexmod=__import__("scrabble_engine.lexicon",fromlist=["default_lexicon_path","get_cached_lexicon"])
 lexicon=lexmod.get_cached_lexicon(str(lexmod.default_lexicon_path()))
 start=time.monotonic();rows=[];tmp=ROWS.with_suffix(".jsonl.tmp")
 try:
  with tmp.open("x",encoding="utf-8",newline="\n") as stream:
   for i,root in enumerate(cohort["roots"],1):
    row=evaluate_root(root,lexicon);rows.append(row);stream.write(json.dumps(row,sort_keys=True,allow_nan=False)+"\n");stream.flush()
    print(f"M726 evaluated roots={i}/20 calls={sum(x['calls'] for x in rows)} elapsed={time.monotonic()-start:.1f}s",flush=True)
    if time.monotonic()-start>SPLIT_CAP:raise TimeoutError("M726 target split exceeded 14,400 seconds")
  if len(rows)!=20 or sum(x["calls"] for x in rows)!=12800:raise RuntimeError("M726 total target call/root count mismatch")
  payload={"experiment":"M726","status":"COMPLETE","implementation_freeze_sha256":sha(FREEZE.read_bytes()),
   "seed_reservation_sha256":sha(RESERVE.read_bytes()),"cohort_sha256":cohort["cohort_sha256"],
   "root_count":len(rows),"total_calls":sum(x["calls"] for x in rows),"elapsed_seconds":time.monotonic()-start,"roots":rows}
  payload["results_sha256"]=canon(payload);tmp.replace(ROWS)
  OUT.write_text(json.dumps(payload,indent=2,allow_nan=False)+"\n",encoding="utf-8")
  print(json.dumps({"status":payload["status"],"roots":len(rows),"total_calls":payload["total_calls"],
   "elapsed_seconds":payload["elapsed_seconds"],"results_sha256":payload["results_sha256"]},indent=2))
 except Exception as exc:
  failure={"experiment":"M726","status":"FAIL_STOP_RESERVED_FRAME","reason":str(exc),
   "roots_completed":len(rows),"total_calls_completed":sum(r.get("calls",0) for r in rows),
   "elapsed_seconds":time.monotonic()-start,"implementation_freeze_sha256":sha(FREEZE.read_bytes()),
   "seed_reservation_sha256":sha(RESERVE.read_bytes()),"cohort_sha256":cohort.get("cohort_sha256"),
   "no_replacements_or_frame_extension":True}
  failure["failure_sha256"]=canon(failure)
  if not OUT.exists():OUT.write_text(json.dumps(failure,indent=2)+"\n",encoding="utf-8")
  raise
if __name__=="__main__":main()
