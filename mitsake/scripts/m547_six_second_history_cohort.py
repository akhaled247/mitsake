"""Collect five fresh M547 public-history games; no outcome analysis."""
from __future__ import annotations
import hashlib,json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; REPO=ROOT.parent; EXP=REPO/"ai-vault-scrabble"/"AI_Vault"/"experiments"
BASE=20269718; GAMES=10; MASTER="4d35343700000000000000000000000000000000000000000000000000000000"; CAP=3600.0
HELPER=REPO/".tools"/"macondo-cgp-bot-v0.13.9-cgo-1p2.exe"; MACONDO=REPO/".tools"/"macondo-v0.13.9"; VERSION="v0.13.9+NWL23.kwg+cgp-bot+cgo-1p2+M547-6s"
FILES={k:EXP/f"M-547_panel.{ext}" for k,ext in [("panel","json"),("turns","jsonl"),("log","log"),("supervisor","supervisor.json")]}
def main():
 existing=[str(p) for p in FILES.values() if p.exists()]
 if existing: raise FileExistsError(existing)
 if not HELPER.is_file() or not (MACONDO/"macondo.exe").is_file(): raise FileNotFoundError("frozen Macondo helper/executable missing")
 args=[sys.executable,str(ROOT/"scripts"/"ex043_macondo_panel.py"),"--base-seed",str(BASE),"--games",str(GAMES),"--macondo-dir",str(MACONDO),"--macondo-opponent","macondo-simming","--search-trials","8","--search-candidates","12","--search-rollout-depth","2","--search-rollout-depth-ms-cap","3000","--search-total-decision-deadline-ms","3000","--search-decision-deadline-reserve-ms","750","--search-warmup-native","--search-exact-endgame-tile-threshold","6","--search-candidate-pool","equity_score_union","--search-reply-eval","max_score","--search-rollout-utility","legacy","--search-exact-endgame-keep-completed-action","--search-exact-endgame-root-order","0","--experiment-id","M-547","--json-out",str(FILES["panel"]),"--turn-jsonl-out",str(FILES["turns"]),"--include-search-rack-in-turns"]
 env=os.environ.copy(); env.update({"SCRABBLE_ENGINE":"rust","MACONDO_CGP_BOT_EXE":str(HELPER.resolve()),"MACONDO_CGP_BOT_TIMEOUT_SIM":"15","MACONDO_BOT_MASTER_SEED":MASTER,"MACONDO_BOT_DECISION_TIMEOUT_SEC":"6.0","MACONDO_BOT_SIM_THREADS":"1","MACONDO_DEFAULT_LEXICON":"NWL23","MACONDO_DATA_PATH":str((MACONDO/"data").resolve()),"EX043_OPPONENT_VERSION":VERSION}); env.pop("MACONDO_BOT_SEED",None)
 start=time.monotonic(); status="COMPLETE"; rc=None
 with FILES["log"].open("w",encoding="utf-8") as log:
  proc=subprocess.Popen(args,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
  try: rc=proc.wait(timeout=CAP)
  except subprocess.TimeoutExpired:
   subprocess.run(["taskkill","/PID",str(proc.pid),"/T","/F"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=False); proc.wait(); status="WALL_CAP_EXPIRED"
 if rc!=0 and status=="COMPLETE": status="PANEL_FAILED"
 panel=json.loads(FILES["panel"].read_text(encoding="utf-8")) if FILES["panel"].exists() else None
 sup={"experiment_id":"M-547","status":status,"base_seed":BASE,"games":GAMES,"seed_end":BASE+GAMES-1,"wall_cap_seconds":CAP,"elapsed_seconds":time.monotonic()-start,"returncode":rc,"master_seed":MASTER,"helper_sha256":hashlib.sha256(HELPER.read_bytes()).hexdigest(),"sim_threads":1,"completed_games":len(panel.get("games_detail",[])) if panel else 0,"artifacts":{k:str(v) for k,v in FILES.items() if v.exists()},"commands":args}
 FILES["supervisor"].write_text(json.dumps(sup,indent=2)+"\n",encoding="utf-8"); print(json.dumps({k:v for k,v in sup.items() if k!="commands"},indent=2)); return 0 if status=="COMPLETE" and rc==0 else 1
if __name__=="__main__": raise SystemExit(main())
