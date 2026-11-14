from __future__ import annotations
import json, os, subprocess, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
EXP=ROOT/"ai-vault-scrabble"/"AI_Vault"/"experiments"
def main():
    frozen=json.loads((EXP/"M-596_implementation_freeze.json").read_text(encoding="utf-8"))
    env=os.environ.copy(); env.update({k:str(v) for k,v in frozen["environment"].items()})
    started=time.monotonic()
    for arm in ("control","treatment"):
        remaining=14400-(time.monotonic()-started)
        if remaining<=0: raise SystemExit("M596 four-hour cap exhausted before arm launch")
        log=EXP/f"M-596_{arm}_panel.log"
        with log.open("w",encoding="utf-8",newline="") as out:
            try:
                result=subprocess.run(frozen["commands"][arm],cwd=ROOT,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=remaining,check=False)
            except subprocess.TimeoutExpired:
                raise SystemExit(f"M596 {arm} exceeded remaining four-hour cap; seed block retired, no retries")
        if result.returncode:
            raise SystemExit(f"M596 {arm} exited {result.returncode}; stop, retire seeds, do not analyze")
    print(json.dumps({"both_arms_completed":True,"wall_seconds":time.monotonic()-started}))
if __name__=="__main__": main()
