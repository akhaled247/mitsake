"""M704 pre-data Tier1 retry after documented expected-count correction."""
from __future__ import annotations
import hashlib,json,os,platform,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];ENGINE=ROOT/"mitsake";EXP=ROOT/"ai-vault-scrabble/AI_Vault/experiments"
OUT=EXP/"M-704_tier1_retry1_results.json";LOG=EXP/"M-704_tier1_retry1_pytest.log"
def sha(path:Path)->str:return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
 if OUT.exists() or LOG.exists():raise FileExistsError("M704 Tier1 retry1 artifacts already exist")
 expected=ENGINE/".venv/Scripts/python.exe"
 if Path(sys.executable).resolve()!=expected.resolve():raise SystemExit(f"run using {expected}")
 env=os.environ.copy();env["SCRABBLE_ENGINE"]="rust"
 cmd=[sys.executable,"-m","pytest","--tb=line","--override-ini","addopts=","-q","tests/test_m704_profile_model.py","tests/test_m696_cross_profile.py"]
 test=subprocess.run(cmd,cwd=ENGINE,env=env,capture_output=True,text=True,timeout=300);output=test.stdout+test.stderr;LOG.write_text(output,encoding="utf-8")
 match=re.search(r"(\d+) passed(?:,|\s|$)",output);count=int(match.group(1)) if match else 0
 comp=subprocess.run([sys.executable,"-m","py_compile","scripts/m704_collect.py","scripts/m704_score.py","scripts/m704_validate_tier1.py","scripts/m704_validate_tier1_retry1.py","scripts/m704_freeze.py"],cwd=ENGINE,capture_output=True,text=True,timeout=60)
 help_result=subprocess.run([sys.executable,str(ENGINE/"scripts/ex043_macondo_panel.py"),"--help"],cwd=ENGINE,env=env,capture_output=True,text=True,timeout=60)
 import scrabble_native
 spec=__import__("importlib.util",fromlist=["find_spec"]).find_spec("scrabble_native.scrabble_native");native=Path(spec.origin).resolve() if spec and spec.origin else None
 checks={"focused_tests":test.returncode==0 and count==8,"python_compilation":comp.returncode==0,"panel_cli_help":help_result.returncode==0 and "--search-rollout-depth-ms-cap" in help_result.stdout,"native_exports":native is not None and all(hasattr(scrabble_native,x) for x in ("last_depth2_root_movegen_ms","last_depth2_cvar_diagnostics"))}
 payload={"experiment":"M704","status":"PASS" if all(checks.values()) else "FAIL","focused_test_return_code":test.returncode,"focused_test_count":count,"expected_focused_test_count":8,"test_command":cmd,"test_log_sha256":sha(LOG),"compile_return_code":comp.returncode,"compile_stderr":comp.stderr,"panel_help_return_code":help_result.returncode,"panel_help_sha256":hashlib.sha256(help_result.stdout.encode()).hexdigest(),"checks":checks,"native_extension_path":str(native) if native else None,"native_extension_sha256":sha(native) if native else None,"python_executable":sys.executable,"python_version":sys.version,"platform":platform.platform(),"initial_failure_result_sha256":sha(EXP/"M-704_tier1_results.json"),"correction_amendment_sha256":sha(EXP/"M-704_tier1_correction_amendment_01.md")}
 payload["result_sha256"]=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":")).encode()).hexdigest();OUT.write_text(json.dumps(payload,sort_keys=True,indent=2)+"\n",encoding="utf-8");print(json.dumps(payload,indent=2))
 if payload["status"]!="PASS":raise SystemExit("M704 Tier1 retry1 failed; no seed use authorized")
if __name__=="__main__":main()
