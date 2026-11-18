"""One-shot M704 Macondo profile-stage collector; refuses reused seeds or outputs."""
from __future__ import annotations
import hashlib,importlib.util,json,os,signal,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];ENGINE=ROOT/"mitsake";EXP=ROOT/"ai-vault-scrabble/AI_Vault/experiments"
PYTHON=ENGINE/".venv/Scripts/python.exe";PANEL=ENGINE/"scripts/ex043_macondo_panel.py"
MACONDO=ROOT/".tools/macondo-v0.13.9";BOT=ROOT/".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe"
ONNX=ROOT/".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll"
FREEZE=EXP/"M-704_implementation_freeze.json";WALL_CAP=3600
STAGES={"development":(("macondo-hasty",20296458),("macondo-simming",20296478)),"confirmation":(("macondo-hasty",20296498),("macondo-simming",20296518))}
PANEL_ARGS=("--games","20","--search-trials","8","--search-candidates","12","--search-rollout-depth","2","--search-rollout-depth-ms-cap","1200","--search-candidate-pool","equity_score_union","--search-reply-eval","max_score","--search-rollout-utility","legacy","--search-warmup-native")
REQUIRED_EXPORTS=("last_depth2_root_movegen_ms","last_depth2_cvar_diagnostics")
def sha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def stop_tree(p):
 if os.name=="nt":subprocess.run(["taskkill","/PID",str(p.pid),"/T","/F"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=False)
 else:
  try:os.killpg(p.pid,signal.SIGKILL)
  except ProcessLookupError:pass
 try:p.wait(timeout=10)
 except subprocess.TimeoutExpired:p.kill();p.wait()
def verify(stage):
 if Path(sys.executable).resolve()!=PYTHON.resolve():raise SystemExit(f"wrong interpreter {sys.executable}")
 import scrabble_native
 missing=[x for x in REQUIRED_EXPORTS if not hasattr(scrabble_native,x)]
 spec=importlib.util.find_spec("scrabble_native.scrabble_native");extension=str(Path(spec.origin).resolve()) if spec and spec.origin else None
 f=json.loads(FREEZE.read_text(encoding="utf-8"))
 if f.get("status")!="FROZEN_PRE_COLLECTION" or f.get("native_extension_path")!=extension or missing:raise SystemExit("runtime/native freeze mismatch")
 expected={p:[b,b+19] for p,b in STAGES[stage]}
 if f.get("stage_seeds",{}).get(stage)!=expected or f.get("wall_cap_seconds")!=WALL_CAP:raise SystemExit("stage seed/cap mismatch")
 for rel,h in f["source_sha256"].items():
  if sha(ROOT/rel)!=h:raise SystemExit(f"frozen source changed: {rel}")
 for rel,h in f["binary_sha256"].items():
  if sha(ROOT/rel)!=h:raise SystemExit(f"pinned binary changed: {rel}")
 return extension

def main():
 import argparse
 parser=argparse.ArgumentParser();parser.add_argument("stage",choices=tuple(STAGES));stage=parser.parse_args().stage
 if not FREEZE.is_file():raise SystemExit("M704 freeze missing")
 if stage=="confirmation":
  selected=EXP/"M-704_selected_model_freeze.json"
  if not selected.is_file():raise SystemExit("confirmation collection requires the frozen development-selected models")
  model=json.loads(selected.read_text(encoding="utf-8"));copy=model.copy();recorded=copy.pop("model_freeze_sha256",None)
  if (recorded!=hashlib.sha256(json.dumps(copy,sort_keys=True,separators=(",",":")).encode()).hexdigest()
      or model.get("status")!="FROZEN_BEFORE_CONFIRMATION_LABELS"
      or model.get("scorer_sha256")!=sha(Path(__file__).resolve().parent/"m704_score.py")):
   raise SystemExit("selected-model freeze invalid; confirmation remains sealed")
 manifest_path=EXP/f"M-704_{stage}_collection_manifest.json"
 if manifest_path.exists():raise SystemExit("stage collection already started")
 extension=verify(stage);targets=[]
 for profile,base in STAGES[stage]:
  stem=f"M-704_{stage}_{profile}_{base}_20games"
  targets.extend([EXP/"bench-external"/f"{stem}.json",EXP/"bench-external"/f"{stem}_turns.jsonl",EXP/"bench-external"/f"{stem}.log"])
 if any(p.exists() for p in targets):raise SystemExit("refusing to overwrite M704 stage output")
 env=os.environ.copy();env.update({"SCRABBLE_ENGINE":"rust","EX043_OPPONENT_VERSION":"v0.13.9+NWL23.kwg+cgp-bot","MACONDO_DEFAULT_LEXICON":"NWL23","MACONDO_CGP_BOT_EXE":str(BOT),"MACONDO_CGP_BOT_TIMEOUT_SIM":"12","MACONDO_BOT_SIM_THREADS":"1","MACONDO_BOT_MASTER_SEED":"db4631ec4107cabeb55b5869592f9445dc65858ef3184f1b77919cd86a8eebfe","MACONDO_ONNXRUNTIME_LIB":str(ONNX)})
 started=time.monotonic();manifest={"experiment_id":"M704","stage":stage,"status":"RUNNING","profiles":[],"wall_cap_seconds":WALL_CAP,"native_extension":extension,"seat_schedule":"EX043 alternates search seat across 20 games/profile"}
 manifest_path.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
 for profile,base in STAGES[stage]:
  stem=f"M-704_{stage}_{profile}_{base}_20games";panel=EXP/"bench-external"/f"{stem}.json";turns=EXP/"bench-external"/f"{stem}_turns.jsonl";log=EXP/"bench-external"/f"{stem}.log"
  cmd=[str(PYTHON),str(PANEL),"--base-seed",str(base),"--json-out",str(panel),"--turn-jsonl-out",str(turns),"--include-macondo-rack-in-turns","--macondo-dir",str(MACONDO),"--macondo-opponent",profile,"--experiment-id",f"M-704-{stage}",*PANEL_ARGS]
  row={"opponent":profile,"seed_range":[base,base+19],"status":"RUNNING","command":cmd};manifest["profiles"].append(row);manifest_path.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
  with log.open("wb") as out:
   kw={"cwd":ENGINE,"env":env,"stdout":out,"stderr":subprocess.STDOUT}
   if os.name=="nt":kw["creationflags"]=subprocess.CREATE_NEW_PROCESS_GROUP
   else:kw["start_new_session"]=True
   proc=subprocess.Popen(cmd,**kw);remain=max(0,WALL_CAP-(time.monotonic()-started))
   try:code=proc.wait(timeout=remain)
   except subprocess.TimeoutExpired:stop_tree(proc);code=124
  if code:
   row.update(status="INCOMPLETE",exit_code=code);manifest.update(status="INCOMPLETE",failure=f"{profile} panel failed",elapsed_seconds=time.monotonic()-started);manifest_path.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8");raise SystemExit(f"M704 {stage} incomplete at {profile}, exit {code}")
  for key,path in (("panel",panel),("turns",turns),("log",log)):
   if not path.is_file():raise SystemExit(f"missing {key}: {path}")
   row[key]={"path":str(path.relative_to(ROOT)),"sha256":sha(path),"bytes":path.stat().st_size}
  row.update(status="COMPLETE",games=20);manifest_path.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
 manifest.update(status="COMPLETE",elapsed_seconds=time.monotonic()-started,python_executable=str(PYTHON.resolve()),opponent_version="v0.13.9+NWL23.kwg+cgp-bot")
 manifest_path.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8");print(json.dumps(manifest,indent=2))
if __name__=="__main__":main()
