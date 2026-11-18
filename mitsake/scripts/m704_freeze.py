"""Freeze M704 code, models, runtime, and opponent inputs before data collection."""
from __future__ import annotations
import hashlib,importlib.util,json,platform,subprocess,sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2];ENGINE=ROOT/"mitsake";EXP=ROOT/"ai-vault-scrabble/AI_Vault/experiments"
PYTHON=ENGINE/".venv/Scripts/python.exe";OUT=EXP/"M-704_implementation_freeze.json"
MACONDO=ROOT/".tools/macondo-v0.13.9/macondo.exe";BOT=ROOT/".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe"
ONNX=ROOT/".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll"
KWG=ROOT/".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.kwg";KLV=ROOT/".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.klv2"
SOURCES=(
 "mitsake/scripts/m704_collect.py","mitsake/scripts/m704_score.py","mitsake/scripts/m704_validate_tier1.py","mitsake/scripts/m704_validate_tier1_retry1.py","mitsake/scripts/m704_validate_tier1_retry2.py","mitsake/scripts/m704_freeze.py",
 "mitsake/tests/test_m704_profile_model.py","mitsake/tests/test_m696_cross_profile.py",
 "mitsake/scripts/m632_score_phase_policy.py","mitsake/scripts/ex043_macondo_panel.py","mitsake/scrabble_engine/macondo_match.py",
 "ai-vault-scrabble/AI_Vault/experiments/M-704_profile_conditioned_phase_model_preregistration.md","ai-vault-scrabble/AI_Vault/experiments/M-704_tier1_correction_amendment_01.md","ai-vault-scrabble/AI_Vault/experiments/M-704_precollection_correction_amendment_02.md",
 "ai-vault-scrabble/AI_Vault/experiments/M-696_cross-profile_action-model_transfer_preregistration.md",
 "ai-vault-scrabble/AI_Vault/experiments/M-696_disposition.md","ai-vault-scrabble/AI_Vault/experiments/M-632_phase_conditioned_choice_preregistration.md",
 "ai-vault-scrabble/AI_Vault/experiments/M-632_confirmation_analysis.json","docs/spec/RESEARCH-DIVERSITY-POLICY.md")
BINARIES={"macondo":MACONDO,"macondo_cgp_bot":BOT,"onnxruntime":ONNX,"macondo_nwl23_kwg":KWG,"macondo_nwl23_klv2":KLV,"mitsake_nwl23_text":ENGINE/"lexicons/nwl23.txt"}

def sha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
 if Path(sys.executable).resolve()!=PYTHON.resolve():raise SystemExit(f"run using {PYTHON}")
 if OUT.exists():raise FileExistsError("M704 source/runtime freeze already exists")
 tier_path=EXP/"M-704_tier1_retry2_results.json";tier=json.loads(tier_path.read_text(encoding="utf-8"))
 if tier.get("status")!="PASS" or tier.get("focused_test_count")!=9:raise SystemExit("M704 Tier1 gate failed")
 for p in BINARIES.values():
  if not p.is_file():raise SystemExit(f"required pinned input missing: {p}")
 import numpy,scrabble_native
 spec=importlib.util.find_spec("scrabble_native.scrabble_native");ext=str(Path(spec.origin).resolve()) if spec and spec.origin else None
 if not ext:raise SystemExit("native extension not found")
 for symbol in ("last_depth2_root_movegen_ms","last_depth2_cvar_diagnostics"):
  if not hasattr(scrabble_native,symbol):raise SystemExit(f"native export missing: {symbol}")
 from m704_collect import PANEL_ARGS,STAGES,WALL_CAP
 from m696_collect import PANEL_ARGS as M696_PANEL_ARGS,WALL_CAP_SECONDS
 if tuple(PANEL_ARGS)!=tuple(M696_PANEL_ARGS) or WALL_CAP!=WALL_CAP_SECONDS or WALL_CAP!=3600:raise SystemExit("collector settings differ from frozen M696 protocol")
 frozen_sources={rel:sha(ROOT/rel) for rel in SOURCES}
 binary_hashes={str(path.relative_to(ROOT)):sha(path) for path in BINARIES.values()}
 binary_hashes[str(Path(ext))]=sha(Path(ext))
 expected={"development":{"macondo-hasty":[20296458,20296477],"macondo-simming":[20296478,20296497]},"confirmation":{"macondo-hasty":[20296498,20296517],"macondo-simming":[20296518,20296537]}}
 if {stage:{p:[base,base+19] for p,base in entries} for stage,entries in STAGES.items()}!=expected:raise SystemExit("collector seed maps disagree with preregistration")
 record={"experiment":"M704","status":"FROZEN_PRE_COLLECTION","initial_tier1_failure_result_sha256":sha(EXP/"M-704_tier1_results.json"),"tier1_result_sha256":sha(tier_path),"source_sha256":frozen_sources,"binary_sha256":binary_hashes,"native_extension_path":ext,"native_extension_sha256":sha(Path(ext)),"lexicon_path":str(ENGINE/"lexicons/nwl23.txt"),"lexicon_sha256":sha(ENGINE/"lexicons/nwl23.txt"),"python_executable":str(PYTHON.resolve()),"python_version":sys.version,"numpy_version":numpy.__version__,"platform":platform.platform(),"git_head":subprocess.run(["git","rev-parse","HEAD"],cwd=ROOT,capture_output=True,text=True,check=True).stdout.strip(),"git_worktree_was_dirty":True,"opponent_version":"v0.13.9+NWL23.kwg+cgp-bot","profiles":expected,"stage_seeds":expected,"games_per_profile":20,"panel_args":list(PANEL_ARGS),"wall_cap_seconds":WALL_CAP,"bootstrap_replicates":20000,"bootstrap_seed":70420261117,"native_exports_verified":["last_depth2_root_movegen_ms","last_depth2_cvar_diagnostics"],"reproduction_commands":[f'"{PYTHON}" scripts/m704_collect.py development',f'"{PYTHON}" scripts/m704_score.py development',f'"{PYTHON}" scripts/m704_collect.py confirmation (only after a valid selected-model freeze)',f'"{PYTHON}" scripts/m704_score.py confirmation']}
 record["freeze_sha256"]=hashlib.sha256(json.dumps(record,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 OUT.write_text(json.dumps(record,sort_keys=True,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({"status":record["status"],"freeze_sha256":record["freeze_sha256"],"source_count":len(frozen_sources),"binary_count":len(binary_hashes),"native_extension_sha256":record["native_extension_sha256"]},indent=2))

if __name__=="__main__":main()
