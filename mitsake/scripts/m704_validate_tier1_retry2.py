"""Seed-free Tier1 retry after correcting the implementation-freeze schema."""
from __future__ import annotations
import hashlib,json,os,platform,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];ENGINE=ROOT/"mitsake";EXP=ROOT/"ai-vault-scrabble/AI_Vault/experiments"
OUT=EXP/"M-704_tier1_retry2_results.json";LOG=EXP/"M-704_tier1_retry2_pytest.log"
def sha(path:Path)->str:return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
 if OUT.exists() or LOG.exists():raise FileExistsError("M704 Tier1 retry2 artifacts already exist")
 if (EXP/"M-704_development_collection_manifest.json").exists():raise SystemExit("development collection already started")
 expected=ENGINE/".venv/Scripts/python.exe"
 if Path(sys.executable).resolve()!=expected.resolve():raise SystemExit(f"run using {expected}")
 env=os.environ.copy();env["SCRABBLE_ENGINE"]="rust"
 cmd=[sys.executable,"-m","pytest","--tb=line","--override-ini","addopts=","-q","tests/test_m704_profile_model.py","tests/test_m696_cross_profile.py"]
 test=subprocess.run(cmd,cwd=ENGINE,env=env,capture_output=True,text=True,timeout=300);output=test.stdout+test.stderr;LOG.write_text(output,encoding="utf-8")
 match=re.search(r"(\d+) passed(?:,|\s|$)",output);count=int(match.group(1)) if match else 0
 comp=subprocess.run([sys.executable,"-m","py_compile","scripts/m704_collect.py","scripts/m704_score.py","scripts/m704_validate_tier1.py","scripts/m704_validate_tier1_retry1.py","scripts/m704_validate_tier1_retry2.py","scripts/m704_freeze.py"],cwd=ENGINE,capture_output=True,text=True,timeout=60)
 cli=subprocess.run([sys.executable,str(ENGINE/"scripts/ex043_macondo_panel.py"),"--help"],cwd=ENGINE,env=env,capture_output=True,text=True,timeout=60)
 import scrabble_native,importlib.util
 spec=importlib.util.find_spec("scrabble_native.scrabble_native");native=Path(spec.origin).resolve() if spec and spec.origin else None
 checks={"focused_tests":test.returncode==0 and count==9,"python_compilation":comp.returncode==0,"panel_cli_help":cli.returncode==0 and "--search-rollout-depth-ms-cap" in cli.stdout,"native_exports":native is not None and all(hasattr(scrabble_native,x) for x in ("last_depth2_root_movegen_ms","last_depth2_cvar_diagnostics")),"no_seed_invocation_artifacts":not (EXP/"M-704_development_collection_manifest.json").exists()}
 prior=EXP/"M-704_implementation_freeze.json"
 payload={"experiment":"M704","status":"PASS" if all(checks.values()) else "FAIL","focused_test_return_code":test.returncode,"focused_test_count":count,"expected_focused_test_count":9,"test_command":cmd,"test_log_sha256":sha(LOG),"compile_return_code":comp.returncode,"compile_stderr":comp.stderr,"panel_help_return_code":cli.returncode,"panel_help_sha256":hashlib.sha256(cli.stdout.encode()).hexdigest(),"checks":checks,"native_extension_path":str(native) if native else None,"native_extension_sha256":sha(native) if native else None,"python_executable":sys.executable,"python_version":sys.version,"platform":platform.platform(),"prior_retry1_result_sha256":sha(EXP/"M-704_tier1_retry1_results.json"),"initial_freeze_sha256":sha(prior),"freeze_refusal_recorded":True,"amendment_02_sha256":sha(EXP/"M-704_precollection_correction_amendment_02.md")}
 payload["result_sha256"]=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":")).encode()).hexdigest();OUT.write_text(json.dumps(payload,sort_keys=True,indent=2)+"\n",encoding="utf-8");print(json.dumps(payload,indent=2))
 if payload["status"]!="PASS":raise SystemExit("M704 Tier1 retry2 failed; no data collection authorized")
if __name__=="__main__":main()
