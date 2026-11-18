"""M703 correctness gate before local data seeds."""
from __future__ import annotations
import hashlib,json,os,platform,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; ENGINE=ROOT/"mitsake"; EXP=ROOT/"ai-vault-scrabble/AI_Vault/experiments"
OUT=EXP/"M-703_tier1_retry1_results.json"; LOG=EXP/"M-703_tier1_retry1_pytest.log"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 if OUT.exists() or LOG.exists():raise FileExistsError("M703 retry1 Tier1 artifact exists")
 env=os.environ.copy();env["SCRABBLE_ENGINE"]="rust"
 cmd=[sys.executable,"-m","pytest","--tb=line","--override-ini","addopts=","-q","tests/test_m703_contextual.py","tests/test_m669_qd.py"]
 t=subprocess.run(cmd,cwd=ENGINE,env=env,capture_output=True,text=True,timeout=300);out=t.stdout+t.stderr;LOG.write_text(out,encoding="utf-8")
 m=re.search(r"(\d+) passed(?:,|\s|$)",out);n=int(m.group(1)) if m else 0
 c=subprocess.run([sys.executable,"-m","py_compile","scripts/m703_contextual.py","scripts/m703_validate_tier1.py","scripts/m703_freeze.py"],cwd=ENGINE,capture_output=True,text=True,timeout=60)
 import scrabble_native.scrabble_native as native;np=Path(native.__file__).resolve()
 payload={"experiment":"M703","status":"PASS" if t.returncode==0 and n==10 and c.returncode==0 else "FAIL","focused_test_return_code":t.returncode,"focused_test_count":n,"expected_focused_test_count":10,"test_command":cmd,"test_log_sha256":sha(LOG),"py_compile_return_code":c.returncode,"native_extension_path":str(np),"native_extension_sha256":sha(np),"python_executable":sys.executable,"python_version":sys.version,"platform":platform.platform(),"seed_frames":{"development":[7030201,7030360],"heldout":[7031001,7031160]},"checks":["fixed context boundaries","average tie rank normalization","fixed 0.25 blend action selection","program bounds/arithmetic","finite ten-feature extraction","existing M669 symbolic expression and operators"]}
 payload["result_sha256"]=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 OUT.write_text(json.dumps(payload,sort_keys=True,indent=2)+"\n",encoding="utf-8");print(json.dumps(payload,indent=2))
 if payload["status"]!="PASS":raise SystemExit("M703 Tier1 failed")
if __name__=="__main__":main()
