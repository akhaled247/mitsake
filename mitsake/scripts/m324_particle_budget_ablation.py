from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path

from scripts.m314_live_reply_likelihood import audit
from scrabble_engine.lexicon import default_lexicon_path


def main() -> int:
    parser=argparse.ArgumentParser()
    parser.add_argument("--turn-jsonl",type=Path,required=True)
    parser.add_argument("--output-dir",type=Path,required=True)
    parser.add_argument("--lexicon",default=None)
    args=parser.parse_args()
    trace=args.turn_jsonl.resolve(); out=args.output_dir.resolve(); out.mkdir(parents=True,exist_ok=True)
    trace_hash=hashlib.sha256(trace.read_bytes()).hexdigest(); script_hash=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    started=time.perf_counter(); summaries=[]
    for budget in (8,16,32):
        if time.perf_counter()-started>4*3600:
            break
        target=out/f"M-324_worlds_{budget}.json"
        report=audit(trace,target,args.lexicon or str(default_lexicon_path()),budget,7200.0)
        report["experiment_id"]=f"M-324-worlds-{budget}"
        report["trace_sha256"]=trace_hash
        report["analysis_script_sha256"]=script_hash
        report["particle_budget"]=budget
        target.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
        summaries.append({"budget":budget,"complete":report["complete"],"wall_seconds":report["wall_seconds"],"replies":report["evaluated_replies"],"mean_delta_tau6":report["mean_delta_vs_tau6"],"ci_tau6":report["delta_vs_tau6_game_bootstrap_ci95"],"positive_folds":report["positive_folds_vs_tau6"],"tau_counts":{str(t):sum(1 for row in report["leave_one_game_out_folds"] if row["selected_temperature"]==t) for t in set(row["selected_temperature"] for row in report["leave_one_game_out_folds"])}})
        print(json.dumps(summaries[-1],indent=2),flush=True)
    aggregate={"experiment":"M-324","trace_sha256":trace_hash,"analysis_script_sha256":script_hash,"budgets":summaries,"total_wall_seconds":time.perf_counter()-started}
    (out/"M-324_summary.json").write_text(json.dumps(aggregate,indent=2)+"\n",encoding="utf-8")
    return 0 if len(summaries)==3 and all(x["complete"] for x in summaries) else 1

if __name__=="__main__": raise SystemExit(main())
