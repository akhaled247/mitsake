"""Final seed-free M705 Tier1 retry after the freeze-writer indentation fix."""
from __future__ import annotations
import hashlib,json,os,platform,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];ENGINE=ROOT/"mitsake";EXP=ROOT/"ai-vault-scrabble/AI_Vault/experiments"
OUT=EXP/"M-705_tier1_retry5_results.json";LOG=EXP/"M-705_tier1_retry5_pytest.log"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 if OUT.exists() or LOG.exists():raise FileExistsError("M705 Tier1 retry5 artifacts already exist")
 if (EXP/"M-705_collection_manifest.json").exists():raise SystemExit("M705 collection already started")
 expected=ENGINE/".venv/Scripts/python.exe"
 if Path(sys.executable).resolve()!=expected.resolve():raise SystemExit(f"run using {expected}")
 stale=EXP/"M-705_implementation_freeze_initial_stale.json"
 if not stale.is_file() or sha(stale)!="e0affa830b2970b766dcb518d25095872ca1c9a60ff2746d45ad8b41becad32e":raise SystemExit("preserved stale freeze missing or changed")
 env=os.environ.copy();env["SCRABBLE_ENGINE"]="rust"
 cmd=[sys.executable,"-m","pytest","--tb=line","--override-ini","addopts=","-q","tests/test_m705_model.py","tests/test_m696_cross_profile.py"]
 test=subprocess.run(cmd,cwd=ENGINE,env=env,capture_output=True,text=True,timeout=300);out=test.stdout+test.stderr;LOG.write_text(out,encoding="utf-8");match=re.search(r"(\d+) passed(?:,|\s|$)",out);n=int(match.group(1)) if match else 0
 comp=subprocess.run([sys.executable,"-m","py_compile","scripts/m705_collect.py","scripts/m705_predict.py","scripts/m705_score.py","scripts/m705_validate_tier1.py","scripts/m705_validate_tier1_retry1.py","scripts/m705_validate_tier1_retry2.py","scripts/m705_validate_tier1_retry3.py","scripts/m705_validate_tier1_retry4.py","scripts/m705_validate_tier1_retry5.py","scripts/m705_freeze.py","scrabble_engine/m705_model.py"],cwd=ENGINE,capture_output=True,text=True,timeout=90)
 cli=subprocess.run([sys.executable,str(ENGINE/"scripts/ex043_macondo_panel.py"),"--help"],cwd=ENGINE,env=env,capture_output=True,text=True,timeout=60)
 import scrabble_native,importlib.util
 spec=importlib.util.find_spec("scrabble_native.scrabble_native");native=Path(spec.origin).resolve() if spec and spec.origin else None
 checks={"focused_tests":test.returncode==0 and n==9,"python_compilation":comp.returncode==0,"panel_cli_help":cli.returncode==0 and "--games" in cli.stdout,"native_extension":native is not None and all(hasattr(scrabble_native,x) for x in ("last_depth2_root_movegen_ms","last_depth2_cvar_diagnostics")),"no_collection_started":not (EXP/"M-705_collection_manifest.json").exists()}
 payload={"experiment_id":"M705","status":"PASS" if all(checks.values()) else "FAIL","focused_test_count":n,"expected_focused_test_count":9,"test_return_code":test.returncode,"test_command":cmd,"test_log_sha256":sha(LOG),"compile_return_code":comp.returncode,"compile_stderr":comp.stderr,"panel_help_return_code":cli.returncode,"panel_help_sha256":hashlib.sha256(cli.stdout.encode()).hexdigest(),"checks":checks,"native_extension_path":str(native) if native else None,"native_extension_sha256":sha(native) if native else None,"python_executable":sys.executable,"python_version":sys.version,"platform":platform.platform(),"retry4_result_sha256":sha(EXP/"M-705_tier1_retry4_results.json"),"stale_freeze_sha256":sha(stale),"amendment_06_sha256":sha(EXP/"M-705_precollection_correction_amendment_06.md"),"seed_frames":{"macondo-hasty":[20296538,20296577],"macondo-simming":[20296578,20296617]}}
 payload["result_sha256"]=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":")).encode()).hexdigest();OUT.write_text(json.dumps(payload,sort_keys=True,indent=2)+"\n",encoding="utf-8");print(json.dumps(payload,indent=2))
 if payload["status"]!="PASS":raise SystemExit("M705 Tier1 retry5 failed; no seed use authorized")
if __name__=="__main__":main()
