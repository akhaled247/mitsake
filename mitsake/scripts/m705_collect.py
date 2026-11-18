"""One-shot full-game M705 cohort collector; all profile frames retire on failure."""
from __future__ import annotations
import hashlib,json,os,signal,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];ENGINE=ROOT/"mitsake";EXP=ROOT/"ai-vault-scrabble/AI_Vault/experiments"
PYTHON=ENGINE/".venv/Scripts/python.exe";PANEL=ENGINE/"scripts/ex043_macondo_panel.py"
MACONDO=ROOT/".tools/macondo-v0.13.9";BOT=ROOT/".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe"
ONNX=ROOT/".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll"
FREEZE=EXP/"M-705_implementation_freeze.json";MANIFEST=EXP/"M-705_collection_manifest.json";WALL_CAP=7200
PROFILE_MAP=(("macondo-hasty",20296538),("macondo-simming",20296578));GAMES=40
PANEL_ARGS=("--games",str(GAMES),"--search-trials","8","--search-candidates","12","--search-rollout-depth","2","--search-rollout-depth-ms-cap","1200","--search-candidate-pool","equity_score_union","--search-reply-eval","max_score","--search-rollout-utility","legacy","--search-warmup-native")
def sha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def stop_tree(p):
 if os.name=="nt":subprocess.run(["taskkill","/PID",str(p.pid),"/T","/F"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=False)
 else:
  try:os.killpg(p.pid,signal.SIGKILL)
  except ProcessLookupError:pass
 try:p.wait(timeout=10)
 except subprocess.TimeoutExpired:p.kill();p.wait()
def verify():
 if Path(sys.executable).resolve()!=PYTHON.resolve():raise SystemExit(f"wrong interpreter {sys.executable}")
 import scrabble_native,importlib.util
 spec=importlib.util.find_spec("scrabble_native.scrabble_native");extension=str(Path(spec.origin).resolve()) if spec and spec.origin else None
 freeze=json.loads(FREEZE.read_text(encoding="utf-8"))
 if freeze.get("status")!="FROZEN_PRE_COLLECTION" or freeze.get("native_extension_path")!=extension:raise SystemExit("M705 runtime freeze mismatch")
 if not all(hasattr(scrabble_native,x) for x in ("last_depth2_root_movegen_ms","last_depth2_cvar_diagnostics")):raise SystemExit("required native export missing")
 for rel,h in freeze["source_sha256"].items():
  if sha(ROOT/rel)!=h:raise SystemExit(f"frozen source changed: {rel}")
 for rel,h in freeze["binary_sha256"].items():
  if sha(ROOT/rel)!=h:raise SystemExit(f"frozen binary changed: {rel}")
 if freeze.get("seed_frames")!={p:[b,b+GAMES-1] for p,b in PROFILE_MAP}:raise SystemExit("seed frame mismatch")
 return extension
def main():
 if MANIFEST.exists():raise SystemExit("M705 collection already started")
 extension=verify();targets=[]
 for profile,base in PROFILE_MAP:
  stem=f"M-705_{profile}_{base}_40games";targets.extend([EXP/"bench-external"/f"{stem}.json",EXP/"bench-external"/f"{stem}_turns.jsonl",EXP/"bench-external"/f"{stem}.log"])
 if any(p.exists() for p in targets):raise SystemExit("refusing to overwrite M705 output")
 env=os.environ.copy();env.update({"SCRABBLE_ENGINE":"rust","EX043_OPPONENT_VERSION":"v0.13.9+NWL23.kwg+cgp-bot","MACONDO_DEFAULT_LEXICON":"NWL23","MACONDO_CGP_BOT_EXE":str(BOT),"MACONDO_CGP_BOT_TIMEOUT_SIM":"12","MACONDO_BOT_SIM_THREADS":"1","MACONDO_BOT_MASTER_SEED":"db4631ec4107cabeb55b5869592f9445dc65858ef3184f1b77919cd86a8eebfe","MACONDO_ONNXRUNTIME_LIB":str(ONNX)})
 started=time.monotonic();manifest={"experiment_id":"M705","status":"RUNNING","profiles":[],"games_per_profile":GAMES,"wall_cap_seconds":WALL_CAP,"native_extension":extension,"seat_schedule":"EX043 alternates Mitsake seat across 40 games/profile","full_terminal_games":True}
 MANIFEST.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
 for profile,base in PROFILE_MAP:
  stem=f"M-705_{profile}_{base}_40games";panel=EXP/"bench-external"/f"{stem}.json";turns=EXP/"bench-external"/f"{stem}_turns.jsonl";log=EXP/"bench-external"/f"{stem}.log"
  cmd=[str(PYTHON),str(PANEL),"--base-seed",str(base),"--json-out",str(panel),"--turn-jsonl-out",str(turns),"--include-macondo-rack-in-turns","--macondo-dir",str(MACONDO),"--macondo-opponent",profile,"--experiment-id","M-705",*PANEL_ARGS]
  row={"opponent":profile,"seed_range":[base,base+GAMES-1],"status":"RUNNING","command":cmd};manifest["profiles"].append(row);MANIFEST.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
  with log.open("xb") as out:
   kw={"cwd":ENGINE,"env":env,"stdout":out,"stderr":subprocess.STDOUT}
   if os.name=="nt":kw["creationflags"]=subprocess.CREATE_NEW_PROCESS_GROUP
   else:kw["start_new_session"]=True
   proc=subprocess.Popen(cmd,**kw);remain=max(0,WALL_CAP-(time.monotonic()-started))
   try:code=proc.wait(timeout=remain)
   except subprocess.TimeoutExpired:stop_tree(proc);code=124
  if code:
   row.update(status="INCOMPLETE",exit_code=code);manifest.update(status="INCOMPLETE",failure=f"{profile} collection failed",elapsed_seconds=time.monotonic()-started);MANIFEST.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8");raise SystemExit(f"M705 incomplete at {profile}, exit {code}; retire complete seed block")
  for key,path in (("panel",panel),("turns",turns),("log",log)):
   if not path.is_file():raise SystemExit(f"missing {key} artifact {path}")
   row[key]={"path":str(path.relative_to(ROOT)),"sha256":sha(path),"bytes":path.stat().st_size}
  row.update(status="COMPLETE",games=GAMES);MANIFEST.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
 manifest.update(status="COMPLETE",elapsed_seconds=time.monotonic()-started,python_executable=str(PYTHON.resolve()),opponent_version="v0.13.9+NWL23.kwg+cgp-bot");MANIFEST.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8");print(json.dumps(manifest,indent=2))
if __name__=="__main__":main()
