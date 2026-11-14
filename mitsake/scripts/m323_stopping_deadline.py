from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from m320_seeded_macondo_helper import direct_helper,sha_seed

def main() -> int:
 parser=argparse.ArgumentParser(); parser.add_argument("--json-out",type=Path,required=True); args=parser.parse_args()
 root=Path(__file__).resolve().parents[2]
 raw=json.loads((root/"ai-vault-scrabble/AI_Vault/experiments/M-318_identical_snapshot_diagnostic.json").read_text(encoding="utf-8"))
 cgp=raw["cgp"]; helper=root/".tools"/"macondo-cgp-bot-seeded.exe"; data=root/".tools"/"macondo-v0.13.8"
 result={"experiment":"M-323","cgp_sha256":hashlib.sha256(cgp.encode()).hexdigest(),"helper_sha256":hashlib.sha256(helper.read_bytes()).hexdigest(),"timeout_seconds":45,"sim_threads":1,"seed_indices":[10,14],"repetitions_per_seed":10,"results":[],"failures":[]}
 start=time.perf_counter()
 for rep in range(10):
  for idx in (10,14):
   if time.perf_counter()-start>300:
    result["status"]="stopped_at_five_minute_bound"; args.json_out.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8"); print(json.dumps({"status":result["status"],"calls":sum(len(r["moves"]) for r in result["results"])})); return 0
   row=next((x for x in result["results"] if x["seed_index"]==idx),None)
   if row is None: row={"seed_index":idx,"seed_hex":sha_seed(f"M320-distinct-seed-v1:{idx}").hex(),"moves":[],"elapsed_seconds":[]}; result["results"].append(row)
   try: move,elapsed=direct_helper(cgp,helper,data,bytes.fromhex(row["seed_hex"]),45,sim_threads=1)
   except Exception as exc:
    result["failures"].append(f"seed={idx}: {type(exc).__name__}: {exc}")
    if len(result["failures"])>=3: result["status"]="stopped_after_three_failures"; break
    continue
   row["moves"].append(move); row["elapsed_seconds"].append(elapsed); row["distinct_moves"]=len(set(row["moves"]))
   args.json_out.parent.mkdir(parents=True,exist_ok=True); args.json_out.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
  if result.get("status")=="stopped_after_three_failures": break
 result["status"]="stable" if len(result["results"])==2 and all(x["distinct_moves"]==1 and len(x["moves"])==10 for x in result["results"]) else "variable_or_incomplete"
 args.json_out.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({"status":result["status"],"results":[{"seed":x["seed_index"],"moves":x["moves"],"elapsed":x["elapsed_seconds"]} for x in result["results"]]},indent=2)); return 0
if __name__=="__main__": raise SystemExit(main())
