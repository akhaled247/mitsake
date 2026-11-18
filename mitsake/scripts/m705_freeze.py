"""Freeze M705 posterior study and pinned M704 maps before fresh seeds."""
from __future__ import annotations
import hashlib,importlib.util,json,platform,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];ENGINE=ROOT/"mitsake";EXP=ROOT/"ai-vault-scrabble/AI_Vault/experiments"
PYTHON=ENGINE/".venv/Scripts/python.exe";OUT=EXP/"M-705_implementation_freeze.json";M704=EXP/"M-704_selected_model_freeze.json"
BINARIES={"macondo":".tools/macondo-v0.13.9/macondo.exe","cgp_bot":".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe","onnx":".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll","kwg":".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.kwg","klv2":".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.klv2","mitsake_lexicon":"mitsake/lexicons/nwl23.txt"}
SOURCES=("mitsake/scripts/m705_collect.py","mitsake/scripts/m705_predict.py","mitsake/scripts/m705_score.py","mitsake/scripts/m705_validate_tier1.py","mitsake/scripts/m705_validate_tier1_retry1.py","mitsake/scripts/m705_validate_tier1_retry2.py","mitsake/scripts/m705_validate_tier1_retry3.py","mitsake/scripts/m705_validate_tier1_retry4.py","mitsake/scripts/m705_validate_tier1_retry5.py","mitsake/scripts/m705_freeze.py","mitsake/scrabble_engine/m705_model.py","mitsake/tests/test_m705_model.py","mitsake/tests/test_m696_cross_profile.py","mitsake/scripts/m638_predict.py","mitsake/scripts/m638_score.py","mitsake/scripts/m638_collect.py","mitsake/scrabble_engine/opponent_belief.py","mitsake/scrabble_engine/agents.py","mitsake/scrabble_engine/game.py","mitsake/scrabble_engine/lexicon.py","mitsake/scrabble_engine/moves.py","mitsake/scrabble_engine/rules.py","mitsake/scrabble_engine/tiles.py","mitsake/scrabble_engine/macondo_match.py","mitsake/scripts/ex043_macondo_panel.py","mitsake/scripts/m704_score.py","ai-vault-scrabble/AI_Vault/experiments/M-704_selected_model_freeze.json","ai-vault-scrabble/AI_Vault/experiments/M-704_implementation_freeze.json","ai-vault-scrabble/AI_Vault/experiments/M-705_profile_conditioned_rack_posterior_preregistration.md","ai-vault-scrabble/AI_Vault/experiments/M-705_preregistration_amendment_01_phase_schedule.md","ai-vault-scrabble/AI_Vault/experiments/M-705_tier1_correction_amendment_02.md","ai-vault-scrabble/AI_Vault/experiments/M-705_precollection_correction_amendment_03.md","ai-vault-scrabble/AI_Vault/experiments/M-705_precollection_correction_amendment_04.md","ai-vault-scrabble/AI_Vault/experiments/M-705_precollection_correction_amendment_05.md","ai-vault-scrabble/AI_Vault/experiments/M-705_precollection_correction_amendment_06.md","ai-vault-scrabble/AI_Vault/experiments/M-705_implementation_freeze_initial_stale.json","ai-vault-scrabble/AI_Vault/experiments/M-704_disposition.md","ai-vault-scrabble/AI_Vault/experiments/M-704_post-disposition_three-family_slate.md","docs/spec/RESEARCH-DIVERSITY-POLICY.md")
PROFILES=(("macondo-hasty",20296538),("macondo-simming",20296578));GAMES=40;WALL_CAP=7200
def sha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 if Path(sys.executable).resolve()!=PYTHON.resolve():raise SystemExit(f"run using {PYTHON}")
 if OUT.exists():raise FileExistsError("M705 implementation freeze already exists")
 tier_path=EXP/"M-705_tier1_retry5_results.json";tier=json.loads(tier_path.read_text(encoding="utf-8"))
 if tier.get("status")!="PASS" or tier.get("focused_test_count")!=9:raise SystemExit("M705 Tier1 gate failed")
 model=json.loads(M704.read_text(encoding="utf-8"));copy=model.copy();model_sha=copy.pop("model_freeze_sha256",None)
 if model_sha!=hashlib.sha256(json.dumps(copy,sort_keys=True,separators=(",",":")).encode()).hexdigest() or model.get("status")!="FROZEN_BEFORE_CONFIRMATION_LABELS":raise SystemExit("M704 selected-map freeze invalid")
 target={"shared_map":{"bag_count_before_ge_10":4,"bag_count_before_lt_10":4},"macondo-hasty":{"bag_count_before_ge_10":2,"bag_count_before_lt_10":2},"macondo-simming":{"bag_count_before_ge_10":6,"bag_count_before_lt_10":6}}
 actual={"shared_map":model["shared_map"]}|{p:model["profile_models"][p]["temperatures"] for p,_ in PROFILES}
 if actual!=target:raise SystemExit(f"M704 maps differ from registered M705 treatment: {actual}")
 import numpy,scrabble_native
 spec=importlib.util.find_spec("scrabble_native.scrabble_native");ext=str(Path(spec.origin).resolve()) if spec and spec.origin else None
 if not ext:raise SystemExit("native extension not found")
 for symbol in ("last_depth2_root_movegen_ms","last_depth2_cvar_diagnostics"):
  if not hasattr(scrabble_native,symbol):raise SystemExit(f"native export missing: {symbol}")
 bins={}
 for name,rel in BINARIES.items():
  p=ROOT/rel
  if not p.is_file():raise SystemExit(f"missing pinned binary: {rel}")
  bins[rel]=sha(p)
 bins[str(Path(ext))]=sha(Path(ext))
 sources={r:sha(ROOT/r) for r in SOURCES}
 frames={p:[base,base+GAMES-1] for p,base in PROFILES}
 sys.path.insert(0,str(ENGINE));from scrabble_engine.benchmark_seeds import validate_panel_seeds
 for profile,base in PROFILES:
  err=validate_panel_seeds(base,GAMES)
  if err:raise SystemExit(f"forbidden seed frame {profile}: {err}")
 record={"experiment_id":"M705","status":"FROZEN_PRE_COLLECTION","tier1_retry5_sha256":sha(tier_path),"tier1_retry4_failure_sha256":sha(EXP/"M-705_tier1_retry4_results.json"),"tier1_retry3_sha256":sha(EXP/"M-705_tier1_retry3_results.json"),"tier1_initial_failure_sha256":sha(EXP/"M-705_tier1_results.json"),"stale_freeze_sha256":sha(EXP/"M-705_implementation_freeze_initial_stale.json"),"source_sha256":sources,"binary_sha256":bins,"native_extension_path":ext,"native_extension_sha256":sha(Path(ext)),"python_executable":str(PYTHON.resolve()),"python_version":sys.version,"numpy_version":numpy.__version__,"platform":platform.platform(),"git_head":subprocess.run(["git","rev-parse","HEAD"],cwd=ROOT,capture_output=True,text=True,check=True).stdout.strip(),"worktree_dirty":True,"opponent_version":"v0.13.9+NWL23.kwg+cgp-bot","profiles":{p:[base,base+GAMES-1] for p,base in PROFILES},"seed_frames":frames,"games_per_profile":GAMES,"full_terminal_games":True,"wall_cap_seconds":WALL_CAP,"panel_args":["--games","40","--search-trials","8","--search-candidates","12","--search-rollout-depth","2","--search-rollout-depth-ms-cap","1200","--search-candidate-pool","equity_score_union","--search-reply-eval","max_score","--search-rollout-utility","legacy","--search-warmup-native"],"posterior":{"particle_budget":64,"batch_size":64,"deadline_ms":500,"leave_coefficient":1.0,"arms":["profile","shared","phase_schedule"]},"bootstrap":{"replicates":20000,"seed":70520261117},"m704_selected_map_freeze_sha256":model_sha,"m704_implementation_freeze_sha256":sha(EXP/"M-704_implementation_freeze.json"),"native_exports_verified":["last_depth2_root_movegen_ms","last_depth2_cvar_diagnostics"],"reproduction_commands":[f'"{PYTHON}" scripts/m705_collect.py',f'"{PYTHON}" scripts/m705_predict.py',f'"{PYTHON}" scripts/m705_score.py']}
 record["freeze_sha256"]=hashlib.sha256(json.dumps(record,sort_keys=True,separators=(",",":")).encode()).hexdigest();OUT.write_text(json.dumps(record,sort_keys=True,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({"status":record["status"],"freeze_sha256":record["freeze_sha256"],"sources":len(sources),"binaries":len(bins),"seed_frames":frames,"m704_model_sha256":model_sha},indent=2))
if __name__=="__main__":main()
