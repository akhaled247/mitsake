"""Run the preregistered M760 cells sequentially, recording invocation before launch."""
from __future__ import annotations
import argparse, json, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT.parent
EXP=REPO/"ai-vault-scrabble"/"AI_Vault"/"experiments"
RES=EXP/"M-760_seed_reservation.json"
PY=ROOT/".venv"/"Scripts"/"python.exe"
def save(obj):
 tmp=RES.with_suffix(".tmp"); tmp.write_text(json.dumps(obj,indent=2)+"\n",encoding="utf-8"); tmp.replace(RES)
def main():
 ap=argparse.ArgumentParser(); ap.add_argument("--resume",action="store_true"); a=ap.parse_args()
 state=json.loads(RES.read_text(encoding="utf-8")); invoked=set(state["invoked_arm_seed_cells"]); complete=set(state["completed_arm_seed_cells"]); failures=[]
 if invoked and not a.resume: ap.error("cells already invoked; pass --resume to run only never-invoked cells")
 state["status"]="RUNNING"; save(state)
 for cell in state["scheduled_arm_seed_cells"]:
  if cell in invoked: continue
  arm,seed=cell.rsplit("/",1); state["invoked_arm_seed_cells"].append(cell); invoked.add(cell); save(state)
  cmd=[str(PY),str(ROOT/"scripts"/"m760_run_cluster.py"),"--arm",arm,"--seed",seed]
  print(f"INVOKE {cell}",flush=True)
  result=subprocess.run(cmd,cwd=ROOT)
  record=EXP/"M-760_data"/arm/seed/"process_record.json"
  status=json.loads(record.read_text(encoding="utf-8")).get("status") if record.exists() else "NO_PROCESS_RECORD"
  if result.returncode==0 and status=="COMPLETE":
   state["completed_arm_seed_cells"].append(cell); complete.add(cell)
  else:
   failures.append({"cell":cell,"exit_code":result.returncode,"collector_status":status})
  save(state); print(f"FINISH {cell} exit={result.returncode} collector={status}",flush=True)
 state["retired_seed_values"]=state["cluster_seeds"]
 state["status"]="ALL_CELLS_INVOKED" if len(invoked)==len(state["scheduled_arm_seed_cells"]) else "PARTIAL_BLOCK_INVOKED"
 state["execution_failures"]=failures; save(state)
 print(json.dumps({"status":state["status"],"invoked":len(invoked),"completed":len(complete),"failures":failures},indent=2))
 return 0 if not failures and len(complete)==len(state["scheduled_arm_seed_cells"]) else 1
if __name__=="__main__": raise SystemExit(main())
