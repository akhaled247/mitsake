from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m320_seeded_macondo_helper import direct_helper, sha_seed


def main() -> int:
    parser=argparse.ArgumentParser()
    parser.add_argument("--json-out",type=Path,required=True)
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[2]
    raw=json.loads((root/"ai-vault-scrabble/AI_Vault/experiments/M-318_identical_snapshot_diagnostic.json").read_text(encoding="utf-8"))
    cgp=raw["cgp"]; helper=root/".tools"/"macondo-cgp-bot-seeded.exe"; data=root/".tools"/"macondo-v0.13.8"
    result={"experiment":"M-322","cgp_sha256":hashlib.sha256(cgp.encode()).hexdigest(),"helper_sha256":hashlib.sha256(helper.read_bytes()).hexdigest(),"sim_threads":1,"seed_rule":"SHA256(M320-distinct-seed-v1:<index>)","repetitions_per_seed":5,"results":[],"failures":[]}
    started=time.perf_counter()
    for index in range(20):
        seed=sha_seed(f"M320-distinct-seed-v1:{index}"); row={"seed_index":index,"seed_hex":seed.hex(),"moves":[],"elapsed_seconds":[]}
        for _ in range(5):
            if time.perf_counter()-started>300:
                result["status"]="stopped_at_five_minute_bound"; args.json_out.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
                print(json.dumps({"status":result["status"],"seeds_completed":len(result["results"])},indent=2)); return 0
            try:
                move,elapsed=direct_helper(cgp,helper,data,seed,20,sim_threads=1)
            except Exception as exc:
                result["failures"].append(f"seed={index}: {type(exc).__name__}: {exc}")
                if len(result["failures"])>=3: result["status"]="stopped_after_three_failures"; break
                continue
            row["moves"].append(move); row["elapsed_seconds"].append(elapsed)
            result["in_progress"]=row; args.json_out.parent.mkdir(parents=True,exist_ok=True); args.json_out.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
        if len(row["moves"])==5:
            row["distinct_moves"]=len(set(row["moves"])); result["results"].append(row); result.pop("in_progress",None); args.json_out.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
        if result.get("status")=="stopped_after_three_failures": break
    result["agreement_seeds"]=sum(x["distinct_moves"]==1 for x in result["results"])
    result["status"]="pass" if result["agreement_seeds"]==20 and len(result["results"])==20 else "failed_or_incomplete"
    args.json_out.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"status":result["status"],"agreement_seeds":result["agreement_seeds"],"seeds_completed":len(result["results"])},indent=2)); return 0

if __name__=="__main__": raise SystemExit(main())
