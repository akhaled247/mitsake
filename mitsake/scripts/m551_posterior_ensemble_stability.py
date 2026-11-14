"""Five-seed ensemble stability diagnostic on M548 opened states."""
from __future__ import annotations
import hashlib,json,math,os,statistics,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent;EXP=REPO/"ai-vault-scrabble"/"AI_Vault"/"experiments";FIX=EXP/"M-548_fixtures_retry1";OUT=EXP/"M-551_posterior_ensemble_stability.json";HELP=REPO/".tools"/"macondo-cgp-bot-v0.13.9-context-bound.exe";MAC=REPO/".tools"/"macondo-v0.13.9";ORT=REPO/".tools"/"onnxruntime-v1.29.1"/"onnxruntime-win-x64-1.29.1"/"lib"/"onnxruntime.dll";TIMEOUT=20.0;CAP=600.0;SEEDS=[hashlib.sha256(f"M551-posterior-ensemble-{i}".encode()).digest()[:32].hex() for i in range(5)]
def main():
 if OUT.exists():raise FileExistsError(OUT)
 manifest=json.loads((FIX/"fixture_manifest.json").read_text());truths=json.loads((FIX/"true_leaves.json").read_text());env=os.environ.copy();env.update({"MACONDO_BOT_SIM_THREADS":"1","MACONDO_DEFAULT_LEXICON":"NWL23","MACONDO_DATA_PATH":str((MAC/"data").resolve()),"MACONDO_ONNXRUNTIME_LIB":str(ORT.resolve()),"MACONDO_BOT_INFERENCE_BUDGET":"10"});env.pop("MACONDO_BOT_MASTER_SEED",None);rows=[];start=time.monotonic()
 for f in manifest:
  stem=f"seed{f['seed']}_game{f['game_index']}";cgp=FIX/(stem+".cgp");gcg=FIX/(stem+".gcg");expected=f"HISTORY_PARITY: PASS events={f['turn_index']} onturn=0 bag={f['bag_count']+7}"
  for rep,seed in enumerate(SEEDS):
   if time.monotonic()-start>=CAP:break
   callenv=dict(env,MACONDO_BOT_SEED=seed,MACONDO_BOT_DECISION_TIMEOUT_SEC="3.0",MACONDO_BOT_VALIDATE_ONLY="true")
   pre=subprocess.run([str(HELP),str(cgp),"SIMMING_INFER_BOT",str(gcg)],cwd=MAC,env=callenv,capture_output=True,text=True,timeout=TIMEOUT);parity=next((z for z in pre.stdout.splitlines() if z.startswith("HISTORY_PARITY:")),None)
   row={"fixture":stem,"replicate":rep,"seed":seed,"preflight_parity":parity,"parity_exact":parity==expected,"preflight_rc":pre.returncode}
   if parity!=expected or pre.returncode!=0:row["skipped_reason"]="parity failure";rows.append(row);break
   callenv=dict(env,MACONDO_BOT_SEED=seed,MACONDO_BOT_DECISION_TIMEOUT_SEC="3.0",MACONDO_BOT_TRUE_LEAVE=truths[stem]);t=time.monotonic()
   try:
    p=subprocess.run([str(HELP),str(cgp),"SIMMING_INFER_BOT",str(gcg)],cwd=MAC,env=callenv,capture_output=True,text=True,timeout=TIMEOUT);out,err,rc,to=p.stdout,p.stderr,p.returncode,False
   except subprocess.TimeoutExpired as e:
    out=e.stdout.decode(errors="replace") if isinstance(e.stdout,bytes) else(e.stdout or "");err=e.stderr.decode(errors="replace") if isinstance(e.stderr,bytes) else(e.stderr or "");rc,to=None,True
   met=next((json.loads(z[len("METRICS_JSON:"):]) for z in out.splitlines() if z.startswith("METRICS_JSON:")),None);row.update({"return_code":rc,"timed_out":to,"wall_seconds":time.monotonic()-t,"telemetry":met,"stdout":out,"stderr":err});rows.append(row)
   if rc!=0 or to or met is None:break
  if time.monotonic()-start>=CAP:break
 result={"experiment_id":"M-551","classification":"five-seed opened-state posterior ensemble diagnostic","helper_sha256":hashlib.sha256(HELP.read_bytes()).hexdigest(),"replicate_seeds":SEEDS,"budget":10,"deadline_seconds":3,"rows":rows,"elapsed_seconds":time.monotonic()-start};OUT.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8");print(json.dumps({"calls":sum("telemetry" in r for r in rows),"parity":sum(r.get("parity_exact",False) for r in rows),"elapsed":result["elapsed_seconds"]},indent=2))
if __name__=="__main__":raise SystemExit(main())
