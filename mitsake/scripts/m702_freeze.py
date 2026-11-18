"""Write the immutable M702 pre-data implementation/configuration freeze."""
from __future__ import annotations
import hashlib,json,platform,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; ENGINE=ROOT/"mitsake"
EXP=ROOT/"ai-vault-scrabble/AI_Vault/experiments"; OUT=EXP/"M-702_implementation_freeze.json"
SOURCES=(
 "mitsake/scripts/m702_contextual.py","mitsake/scripts/m702_validate_tier1.py","mitsake/scripts/m702_freeze.py","mitsake/scripts/m702_feature_probe.py",
 "mitsake/tests/test_m702_contextual.py","mitsake/scripts/m669_collect.py","mitsake/scrabble_engine/endgame.py",
 "mitsake/scrabble_engine/agents.py","mitsake/scrabble_engine/evaluate.py","mitsake/scrabble_engine/game.py",
 "mitsake/scrabble_engine/lexicon.py","mitsake/scrabble_engine/moves.py","mitsake/scrabble_engine/native_bridge.py",
 "mitsake/scrabble_engine/board.py","mitsake/scrabble_engine/rules.py","mitsake/scrabble_engine/tiles.py",
 "mitsake/scrabble_native/src/lib.rs","mitsake/scrabble_native/src/search.rs",
 "ai-vault-scrabble/AI_Vault/experiments/M-702_context_specialized_symbolic_rankers_preregistration.md",
 "ai-vault-scrabble/AI_Vault/experiments/M-701_post_disposition_three_family_slate_amendment_01_prior-work-audit.md",
 "ai-vault-scrabble/AI_Vault/experiments/M-669_disposition.md","docs/spec/RESEARCH-DIVERSITY-POLICY.md")
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 if OUT.exists():raise FileExistsError("M702 freeze exists; refusing overwrite")
 sys.path.insert(0,str(ENGINE));import scrabble_native.scrabble_native as native
 tier_path=EXP/"M-702_tier1_results.json"; tier=json.loads(tier_path.read_text())
 probe_path=EXP/"M-702_feature_probe.json"; probe=json.loads(probe_path.read_text())
 native_path=Path(native.__file__).resolve()
 if tier.get("status")!="PASS" or tier.get("focused_test_count")!=8 or tier.get("native_extension_sha256")!=sha(native_path):raise SystemExit("M702 Tier1/native binary gate failed")
 if probe.get("status")!="PASS" or probe.get("feature_rows_checked")!=20:raise SystemExit("M702 feature probe failed")
 files={r:sha(ROOT/r) for r in SOURCES}
 payload={"experiment":"M702","status":"FROZEN_BEFORE_LOCAL_SEED_USE","created_date":"2026-11-17",
  "source_sha256":files,"tier1_result_sha256":sha(tier_path),"feature_probe_result_sha256":sha(probe_path),"native_extension_path":str(native_path),"native_extension_sha256":sha(native_path),
  "lexicon_path":str((ENGINE/"lexicons/nwl23.txt").resolve()),"lexicon_sha256":sha(ENGINE/"lexicons/nwl23.txt"),
  "python_executable":sys.executable,"python_version":sys.version,"platform":platform.platform(),
  "git_head":subprocess.run(["git","rev-parse","HEAD"],cwd=ROOT,capture_output=True,text=True,check=True).stdout.strip(),"git_worktree_was_dirty":True,
  "seeds":{"development":[7020201,7020260],"heldout":[7021001,7021060]},"program_budget":2048,"contexts":{"small":"rack total 2-4","large":"rack total 5-6"},
  "reproduction_commands":["python scripts/m702_contextual.py collect","python scripts/m702_contextual.py label-development","python scripts/m702_contextual.py evolve","python scripts/m702_contextual.py label-heldout","python scripts/m702_contextual.py score"]}
 payload["freeze_sha256"]=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 OUT.write_text(json.dumps(payload,sort_keys=True,indent=2)+"\n",encoding="utf-8");print(json.dumps({"status":payload["status"],"freeze_sha256":payload["freeze_sha256"]},indent=2))
if __name__=="__main__":main()
