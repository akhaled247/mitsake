"""Freeze M726 implementation and evaluator source before target reservation."""
from __future__ import annotations
import hashlib, importlib.metadata, importlib.util, json, platform, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"mitsake"))
EXP=ROOT/"ai-vault-scrabble"/"AI_Vault"/"experiments"
OUT=EXP/"M-726_implementation_freeze.json"
PREREG=EXP/"M-726_fill12_root_support_preregistration.md"
AMEND=EXP/"M-726_preregistration_amendment_runtime_retry.md"
SLATE=EXP/"M-725_post_disposition_three_family_slate.md"
TIER=EXP/"M-726_tier1_validation.json"
PROBE=EXP/"M-726_retry1_runtime_probe.json"
CONFIG={"backend":"rust","candidates":6,"trials":4,"exact_endgame":True,
 "rollout_depth":1,"rollout_utility":"legacy","reply_eval":"max_score",
 "reject_score_sacrifice_override":True,"candidate_pool":"equity"}
INPUTS=[
 "docs/spec/RESEARCH-DIVERSITY-POLICY.md","CONSTRAINTS.md","docs/intent/scrabble-ai.md",
 "tasks/plan.md","tasks/todo.md","ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md",
 "ai-vault-scrabble/AI_Vault/AGENT_LOAD_RULES.md","ai-vault-scrabble/AI_Vault/EXPERIMENT_REGISTRY.md",
 "ai-vault-scrabble/AI_Vault/CHAMPION_REGISTRY.md",
 "ai-vault-scrabble/AI_Vault/experiments/M-725_disposition.md",
 "ai-vault-scrabble/AI_Vault/experiments/M-725_post_disposition_three_family_slate.md",
 "ai-vault-scrabble/AI_Vault/experiments/M-726_fill12_root_support_preregistration.md",
 "ai-vault-scrabble/AI_Vault/experiments/M-726_preregistration_amendment_runtime_retry.md",
 "mitsake/pyproject.toml","mitsake/scrabble_engine/agents.py",
 "mitsake/scrabble_engine/m726_fill12_support.py","mitsake/scrabble_engine/native_bridge.py",
 "mitsake/scrabble_native/src/search.rs","mitsake/scrabble_native/src/lib.rs",
 "mitsake/tests/test_m726_fill12_support.py","mitsake/scripts/m726_eval_root.py",
 "mitsake/scripts/m726_collect_roots.py","mitsake/scripts/m726_runtime_probe.py",
 "mitsake/scripts/m726_tier1.py","mitsake/scripts/m726_freeze.py",
 "mitsake/scripts/m726_reserve_seeds.py","mitsake/scripts/m726_run.py","mitsake/scripts/m726_analyze.py"]
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(v):return sha(json.dumps(v,sort_keys=True,separators=(",",":")).encode())
def main():
 if OUT.exists():raise FileExistsError("refusing to overwrite M726 source freeze")
 expected=(ROOT/"mitsake"/".venv"/"Scripts"/"python.exe").resolve()
 if Path(sys.executable).resolve()!=expected:raise RuntimeError(f"M726 freeze requires {expected}")
 tier=json.loads(TIER.read_text(encoding="utf-8")); tb=dict(tier); th=tb.pop("tier1_sha256",None)
 probe=json.loads(PROBE.read_text(encoding="utf-8")); pb=dict(probe); ph=pb.pop("probe_sha256",None)
 if tier.get("status")!="PASS_PRE_RESERVATION" or th!=canonical(tb) or probe.get("status")!="PASS" or ph!=canonical(pb):
  raise RuntimeError("M726 Tier1/runtime artifact invalid")
 if (tier.get("preregistration_sha256")!=sha(PREREG.read_bytes())
     or tier.get("amendment_sha256")!=sha(AMEND.read_bytes())
     or tier.get("three_family_slate_sha256")!=sha(SLATE.read_bytes())
     or tier.get("runtime_probe_sha256")!=ph):raise RuntimeError("M726 Tier1 linkage mismatch")
 if any((EXP/n).exists() for n in ("M-726_seed_reservation.json","M-726_target_cohort.json")):
  raise RuntimeError("M726 freeze must precede reservation and collection")
 frozen=[]
 for name in INPUTS:
  p=ROOT/name
  if not p.is_file():raise FileNotFoundError(name)
  data=p.read_bytes();frozen.append({"path":name,"bytes":len(data),"sha256":sha(data)})
 spec=importlib.util.find_spec("scrabble_native.scrabble_native")
 if spec is None or not spec.origin:raise RuntimeError("native extension unresolved")
 native=Path(spec.origin).resolve();frozen.append({"path":str(native),"bytes":native.stat().st_size,
  "sha256":sha(native.read_bytes()),"kind":"loaded_native_extension"})
 for name,p in (("M-726_tier1_validation.json",TIER),("M-726_retry1_runtime_probe.json",PROBE)):
  frozen.append({"path":str(p.relative_to(ROOT)),"bytes":p.stat().st_size,"sha256":sha(p.read_bytes()),"kind":name})
 from scrabble_engine.benchmark_seeds import validate_panel_seeds
 err=validate_panel_seeds(7260201,300)
 if err:raise RuntimeError(err)
 packages={}
 for pkg in ("numpy","pytest","maturin","psutil"):
  try:packages[pkg]=importlib.metadata.version(pkg)
  except importlib.metadata.PackageNotFoundError:packages[pkg]=None
 rustc=subprocess.run(["rustc","--version"],capture_output=True,text=True,check=True).stdout.strip()
 head=subprocess.run(["git","rev-parse","HEAD"],cwd=ROOT,capture_output=True,text=True,check=True).stdout.strip()
 doc={"experiment":"M726","status":"FROZEN_PRE_COLLECTION","primary_family":"Root candidate generation/action support",
  "family_streak":1,"target_seed_frame":[7260201,7260500],"fixture_seed_frame_retired":[7260001,7260020],
  "fixture_seed_frame":[7260101,7260120],"fixture_seed_used":probe["fixture_seed"],"root_quota":20,
  "minimum_roots":16,"max_source_games":300,"search_agent_config":CONFIG,
  "discovery_calls_per_arm":192,"validation_worlds_per_action":128,"total_calls_per_root":640,
  "root_cap_seconds":180,"fixture_scan_cap_seconds":600,"split_cap_seconds":14400,
  "rss_cap_bytes":512*1024*1024,"preregistration_sha256":sha(PREREG.read_bytes()),
  "runtime_retry_amendment_sha256":sha(AMEND.read_bytes()),"three_family_slate_sha256":sha(SLATE.read_bytes()),
  "tier1_sha256":th,"runtime_probe_sha256":ph,"python_executable":str(expected),"python_version":sys.version,
  "platform":platform.platform(),"rustc":rustc,"packages":packages,
  "lexicon_path":str((ROOT/"mitsake"/"lexicons"/"nwl23.txt").resolve()),
  "native_extension":str(native),"native_sha256":sha(native.read_bytes()),"git_head":head,
  "worktree_dirty":True,"frozen_files":frozen,"seedfree_values_used_for_selection_or_tuning":False,
  "no_strength_or_production_promotion":True}
 doc["freeze_sha256"]=canonical(doc);OUT.write_text(json.dumps(doc,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({"status":doc["status"],"freeze_sha256":doc["freeze_sha256"],"frozen_files":len(frozen),
  "runtime_root_seconds":probe["root_seconds"]},indent=2))
if __name__=="__main__":main()
