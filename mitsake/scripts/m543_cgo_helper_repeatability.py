"""Five direct non-seed launches of Macondo's known cgo helper."""
from __future__ import annotations
import hashlib,json,os,subprocess,tempfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; REPO=ROOT.parent; EXP=REPO/"ai-vault-scrabble"/"AI_Vault"/"experiments"; FIX=EXP/"M-539_fixtures"
OUT=EXP/"M-543_cgo_helper_repeatability.json"; HELPER=REPO/".tools"/"macondo-cgp-bot-v0.13.9-cgo-1p2.exe"; MAC=REPO/".tools"/"macondo-v0.13.9"; DATA=MAC/"data"; DLL=REPO/".tools"/"onnxruntime-v1.29.1"/"onnxruntime-win-x64-1.29.1"/"lib"/"onnxruntime.dll"; CGP=FIX/"seed20269678_game0.cgp"; CALLS=5; PROC_CAP=20.0
def main():
 if OUT.exists(): raise FileExistsError(OUT)
 env=os.environ.copy(); env.update({"MACONDO_BOT_CODE":"SIMMING_BOT","MACONDO_DIR":str(DATA.resolve()),"MACONDO_DATA_PATH":str(DATA.resolve()),"MACONDO_DEFAULT_LEXICON":"NWL23","MACONDO_BOT_TIMEOUT_SEC":"15","MACONDO_BOT_DECISION_TIMEOUT_SEC":"3.0","MACONDO_BOT_SIM_THREADS":"1","MACONDO_BOT_SEED":hashlib.sha256(b"M543-repeatable-fixed-action-seed").digest()[:32].hex(),"MACONDO_ONNXRUNTIME_LIB":str(DLL.resolve())}); env.pop("MACONDO_BOT_MASTER_SEED",None)
 rows=[]; start=time.monotonic()
 for idx in range(CALLS):
  with tempfile.NamedTemporaryFile("w",suffix=".cgp",delete=False,encoding="utf-8") as f: f.write(CGP.read_text(encoding="utf-8")); name=f.name
  e=dict(env,CGP_FILE=name); t=time.monotonic()
  try:
   p=subprocess.run([str(HELPER)],cwd=DATA,env=e,capture_output=True,text=True,timeout=PROC_CAP); out,err,rc,to=p.stdout,p.stderr,p.returncode,False
  except subprocess.TimeoutExpired as x:
   out=x.stdout.decode(errors="replace") if isinstance(x.stdout,bytes) else (x.stdout or ""); err=x.stderr.decode(errors="replace") if isinstance(x.stderr,bytes) else (x.stderr or ""); rc,to=None,True
  finally: Path(name).unlink(missing_ok=True)
  play=next((z.split("PLAY:",1)[1].strip() for z in out.splitlines() if z.startswith("PLAY:")),None)
  rows.append({"call":idx+1,"return_code":rc,"timed_out":to,"wall_seconds":time.monotonic()-t,"play":play,"stdout":out,"stderr":err})
  if rc!=0 or to or play is None: break
 result={"experiment_id":"M-543","fixture_sha256":hashlib.sha256(CGP.read_bytes()).hexdigest(),"helper_sha256":hashlib.sha256(HELPER.read_bytes()).hexdigest(),"calls_planned":CALLS,"fixed_seed":env["MACONDO_BOT_SEED"],"rows":rows,"elapsed_seconds":time.monotonic()-start}; OUT.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8"); print(json.dumps({"calls":len(rows),"successes":sum(r['return_code']==0 and not r['timed_out'] and r['play'] for r in rows),"elapsed":result['elapsed_seconds']},indent=2))
if __name__=="__main__": raise SystemExit(main())
