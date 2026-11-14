"""One-shot deadline propagation probe for isolated Macondo source variant."""
from __future__ import annotations
import hashlib, json, os, subprocess, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; REPO=ROOT.parent
EXP=REPO/"ai-vault-scrabble"/"AI_Vault"/"experiments"; FIX=EXP/"M-539_fixtures"
OUT=EXP/"M-540_context_bound_inference_diagnostic.json"
HELPER=REPO/".tools"/"macondo-cgp-bot-v0.13.9-context-bound.exe"
MACONDO=REPO/".tools"/"macondo-v0.13.9"
ORT=REPO/".tools"/"onnxruntime-v1.29.1"/"onnxruntime-win-x64-1.29.1"/"lib"/"onnxruntime.dll"
DEADLINES=(3,6,12); TIMEOUT=20.0; CAP=75.0
SEED=hashlib.sha256(b"M532-inference-leaf-budget-fixed-seed-v1").digest()[:32].hex()
def main():
 if OUT.exists(): raise FileExistsError(OUT)
 stem="seed20269678_game0"; cgp=FIX/(stem+".cgp"); gcg=FIX/(stem+".gcg")
 manifest=json.loads((FIX/"fixture_manifest.json").read_text()); fixture=next(x for x in manifest if x["seed"]==20269678 and x["game_index"]==0)
 truth=json.loads((FIX/"true_leaves.json").read_text())[stem]
 env=os.environ.copy(); env.update({"MACONDO_BOT_SIM_THREADS":"1","MACONDO_DEFAULT_LEXICON":"NWL23","MACONDO_DATA_PATH":str((MACONDO/"data").resolve()),"MACONDO_ONNXRUNTIME_LIB":str(ORT.resolve()),"MACONDO_BOT_SEED":SEED,"MACONDO_BOT_INFERENCE_BUDGET":"10","MACONDO_BOT_TRUE_LEAVE":truth})
 env.pop("MACONDO_BOT_MASTER_SEED",None); rows=[]; start=time.monotonic()
 for deadline in DEADLINES:
  if time.monotonic()-start>=CAP: break
  preenv=dict(env,MACONDO_BOT_VALIDATE_ONLY="true",MACONDO_BOT_DECISION_TIMEOUT_SEC=str(deadline))
  pre=subprocess.run([str(HELPER),str(cgp),"SIMMING_INFER_BOT",str(gcg)],cwd=MACONDO,env=preenv,capture_output=True,text=True,timeout=TIMEOUT)
  parity=next((z for z in pre.stdout.splitlines() if z.startswith("HISTORY_PARITY:")),None)
  expected=f"HISTORY_PARITY: PASS events={fixture['turn_index']} onturn=0 bag={fixture['bag_count']+7}"
  row={"deadline_seconds":deadline,"preflight_parity":parity,"parity_exact":parity==expected,"preflight_rc":pre.returncode}
  if parity!=expected or pre.returncode!=0:
   row["skipped_reason"]="preflight parity failed"; rows.append(row); break
  callenv=dict(env,MACONDO_BOT_DECISION_TIMEOUT_SEC=str(deadline)); t=time.monotonic()
  try:
   proc=subprocess.run([str(HELPER),str(cgp),"SIMMING_INFER_BOT",str(gcg)],cwd=MACONDO,env=callenv,capture_output=True,text=True,timeout=TIMEOUT)
   stdout,stderr,rc,to=proc.stdout,proc.stderr,proc.returncode,False
  except subprocess.TimeoutExpired as e:
   stdout=e.stdout.decode(errors="replace") if isinstance(e.stdout,bytes) else (e.stdout or "")
   stderr=e.stderr.decode(errors="replace") if isinstance(e.stderr,bytes) else (e.stderr or "")
   rc,to=None,True
  metrics=next((json.loads(z[len("METRICS_JSON:"):]) for z in stdout.splitlines() if z.startswith("METRICS_JSON:")),None)
  row.update({"return_code":rc,"timed_out":to,"process_wall_seconds":time.monotonic()-t,"telemetry":metrics,"stdout":stdout,"stderr":stderr})
  rows.append(row)
 result={"experiment_id":"M-540","classification":"single-opened-state source mechanism diagnostic","helper_sha256":hashlib.sha256(HELPER.read_bytes()).hexdigest(),"deadlines_seconds":DEADLINES,"inference_budget":10,"fixed_seed":SEED,"timeout_seconds":TIMEOUT,"combined_cap_seconds":CAP,"rows":rows,"elapsed_seconds":time.monotonic()-start}
 OUT.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({"experiment_id":"M-540","calls":sum("telemetry" in r for r in rows),"preflight_gates":sum(r.get("parity_exact",False) for r in rows),"elapsed_seconds":result["elapsed_seconds"],"output":str(OUT)},indent=2))
if __name__=="__main__": raise SystemExit(main())
