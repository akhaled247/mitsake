"""Tier 1 gate for the M702 contextual symbolic-ranker package."""
from __future__ import annotations
import hashlib, json, os, platform, re, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; ENGINE=ROOT/"mitsake"
EXP=ROOT/"ai-vault-scrabble/AI_Vault/experiments"
OUT=EXP/"M-702_tier1_results.json"; LOG=EXP/"M-702_tier1_pytest.log"
def sha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    if OUT.exists() or LOG.exists(): raise FileExistsError("M702 Tier1 artifacts already exist")
    env=os.environ.copy(); env["SCRABBLE_ENGINE"]="rust"
    command=[sys.executable,"-m","pytest","--tb=line","--override-ini","addopts=","-q","tests/test_m702_contextual.py","tests/test_m669_qd.py"]
    test=subprocess.run(command,cwd=ENGINE,env=env,capture_output=True,text=True,timeout=300)
    output=test.stdout+test.stderr; LOG.write_text(output,encoding="utf-8")
    match=re.search(r"(\d+) passed(?:,|\s|$)",output); count=int(match.group(1)) if match else 0
    compile_run=subprocess.run([sys.executable,"-m","py_compile","scripts/m702_contextual.py","scripts/m702_validate_tier1.py","scripts/m702_freeze.py"],cwd=ENGINE,capture_output=True,text=True,timeout=60)
    import scrabble_native.scrabble_native as native
    native_path=Path(native.__file__).resolve()
    payload={"experiment":"M702","status":"PASS" if test.returncode==0 and count==8 and compile_run.returncode==0 else "FAIL",
      "focused_test_command":command,"focused_test_return_code":test.returncode,"focused_test_count":count,"expected_focused_test_count":8,
      "focused_test_log_sha256":sha(LOG),"py_compile_return_code":compile_run.returncode,
      "native_extension_path":str(native_path),"native_extension_sha256":sha(native_path),
      "python_executable":sys.executable,"python_version":sys.version,"platform":platform.platform(),
      "seed_frames":[[7020201,7020260],[7021001,7021060]],
      "checks":["context boundaries and disjointness","protected expression grammar and clamps","program generation determinism/bounds","existing M669 program grammar/operator parity tests"]}
    payload["result_sha256"]=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    OUT.write_text(json.dumps(payload,sort_keys=True,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(payload,indent=2))
    if payload["status"]!="PASS": raise SystemExit("M702 Tier1 failed")
if __name__=="__main__":main()
