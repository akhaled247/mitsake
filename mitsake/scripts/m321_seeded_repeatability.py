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
    parser = argparse.ArgumentParser()
    parser.add_argument("--json-out", type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    raw = json.loads((root / "ai-vault-scrabble/AI_Vault/experiments/M-318_identical_snapshot_diagnostic.json").read_text(encoding="utf-8"))
    cgp = raw["cgp"]
    helper = root / ".tools" / "macondo-cgp-bot-seeded.exe"
    data_dir = root / ".tools" / "macondo-v0.13.8"
    artifact = {"experiment":"M-321", "cgp_sha256":hashlib.sha256(cgp.encode()).hexdigest(), "helper_sha256":hashlib.sha256(helper.read_bytes()).hexdigest(), "seed_rule":"SHA256(M320-distinct-seed-v1:<index>)", "repetitions_per_seed":5, "results":[], "failures":[]}
    started=time.perf_counter()
    for index in range(20):
        seed=sha_seed(f"M320-distinct-seed-v1:{index}")
        row={"seed_index":index,"seed_hex":seed.hex(),"moves":[],"elapsed_seconds":[]}
        for _ in range(5):
            if time.perf_counter()-started > 300:
                artifact["status"]="stopped_at_five_minute_bound"
                args.json_out.write_text(json.dumps(artifact,indent=2)+"\n",encoding="utf-8")
                print(json.dumps({"status":artifact["status"],"seeds_completed":len(artifact["results"])},indent=2))
                return 0
            try:
                move,elapsed=direct_helper(cgp,helper,data_dir,seed,20)
            except Exception as exc:
                artifact["failures"].append(f"seed={index}: {type(exc).__name__}: {exc}")
                if len(artifact["failures"])>=3:
                    artifact["status"]="stopped_after_three_failures"
                    break
                continue
            row["moves"].append(move); row["elapsed_seconds"].append(elapsed)
            args.json_out.parent.mkdir(parents=True,exist_ok=True)
            artifact["in_progress"]=row
            args.json_out.write_text(json.dumps(artifact,indent=2)+"\n",encoding="utf-8")
        if len(row["moves"])==5:
            row["distinct_moves"]=len(set(row["moves"]))
            artifact["results"].append(row)
            artifact.pop("in_progress",None)
            args.json_out.write_text(json.dumps(artifact,indent=2)+"\n",encoding="utf-8")
        if artifact.get("status")=="stopped_after_three_failures": break
    agreements=sum(row["distinct_moves"]==1 for row in artifact["results"])
    artifact["agreement_seeds"]=agreements
    artifact["status"]="pass" if agreements==20 and len(artifact["results"])==20 else "failed_or_incomplete"
    args.json_out.write_text(json.dumps(artifact,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"status":artifact["status"],"agreement_seeds":agreements,"seeds_completed":len(artifact["results"]),"seed_1":next((r["moves"] for r in artifact["results"] if r["seed_index"]==1),None)},indent=2))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
