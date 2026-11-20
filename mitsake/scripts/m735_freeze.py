"""Freeze M735 implementation/runtime before reserving source seeds."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-735_source_freeze_v02.json"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
INPUTS = [
    "docs/spec/RESEARCH-DIVERSITY-POLICY.md",
    "CONSTRAINTS.md",
    "docs/intent/scrabble-ai.md",
    "ai-vault-scrabble/AI_Vault/AGENT_LOAD_RULES.md",
    "ai-vault-scrabble/AI_Vault/CHAMPION_REGISTRY.md",
    "ai-vault-scrabble/AI_Vault/EXPERIMENT_REGISTRY.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-735_champion_action_counterexample_discovery_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-735_predata_note01_seed_retirement.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-735_tier1_validation.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-735_tier2_disposition.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-735_tier2_freeze.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-735_tier2_fixture_7350002_disposition.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-735_tier2_fixture_7350003.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-735_tier2_disposition.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-735_tier2_fixture_reservation.json",
    "mitsake/scripts/m735_discovery.py",
    "mitsake/scripts/m735_preflight.py",
    "mitsake/scripts/m735_collect.py",
    "mitsake/scripts/m735_freeze.py",
    "mitsake/scripts/m735_reserve.py",
    "mitsake/tests/test_m735_discovery.py",
    "mitsake/scripts/m377_paired_sequential_move_identification.py",
    "mitsake/scripts/m310_candidate_audit.py",
    "mitsake/scrabble_engine/research_supervisor.py",
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/m692_public_data.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/evaluate.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/scrabble_engine/rules.py",
    "mitsake/scrabble_engine/lexicon.py",
    "mitsake/scrabble_native/Cargo.toml",
    "mitsake/scrabble_native/src/lib.rs",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/lexicons/nwl23.txt",
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                  ensure_ascii=True).encode("ascii")).hexdigest()


def main() -> int:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUT}")
    expected_python = (ROOT / ".venv" / "Scripts" / "python.exe").resolve()
    if Path(sys.executable).resolve() != expected_python:
        raise RuntimeError(f"run with repository venv: {expected_python}")
    prereg = (EXP / "M-735_champion_action_counterexample_discovery_preregistration.md").read_text()
    for fixed in ("7350201-7350600", "7351901", "128-world", "0.50"):
        if fixed not in prereg:
            raise RuntimeError(f"preregistration missing fixed criterion {fixed}")
    for name in ("M-735_public_cohort.json", "M-735_pilot_scores.json",
                 "M-735_holdout_results.json", "M-735_analysis.json"):
        if (EXP / name).exists():
            raise FileExistsError(f"source output exists before freeze: {name}")
    reservation = EXP / "M-735_source_reservation.json"
    if reservation.exists():
        raise FileExistsError("source reservation already exists")
    fixtures = json.loads((EXP / "M-735_tier2_fixture_reservation.json").read_text())
    if fixtures.get("status") != "RETIRED_USED" or fixtures.get("fixture_seed") != 7350003:
        raise RuntimeError("M735 Tier 2 fixture must be retired before source freeze")
    missing = [p for p in INPUTS if not (REPO / p).is_file()]
    if missing:
        raise FileNotFoundError(f"missing freeze inputs: {missing}")
    native_spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    if native_spec is None or not native_spec.origin:
        raise RuntimeError("compiled Rust native extension unavailable")
    native = Path(native_spec.origin).resolve()
    lexicon = (ROOT / "lexicons" / "nwl23.txt").resolve()
    files = [{"path": p, "bytes": (REPO / p).stat().st_size, "sha256": sha(REPO / p)}
             for p in INPUTS]
    body = {
        "experiment": "M735", "status": "FROZEN_PRE_COLLECTION",
        "primary_family": "Root candidate generation/action support",
        "champion_id": "champion-guarded-legacy-depth1",
        "source_frame": [7350201, 7350600], "source_root_quota": 80,
        "bag_band_quota": {"bag_1_10": 40, "bag_11_20": 40},
        "selected_matched_pairs": 20, "mined_per_band": 10,
        "support_size": "native equity_score_union top 12 plus champion action if absent",
        "pilot_worlds": 8, "holdout_worlds": 128,
        "total_timeout_seconds": 3600, "per_root_timeout_seconds": 180,
        "bootstrap_resamples": 20000, "bootstrap_seed": 7351901,
        "fixture_seeds_retired": [7350001, 7350002, 7350003],
        "runtime": {"python_executable": str(expected_python), "python_version": sys.version,
                    "platform": platform.platform(), "lexicon": "NWL23",
                    "lexicon_path": str(lexicon), "lexicon_sha256": sha(lexicon),
                    "native_backend": "Rust", "native_extension": str(native),
                    "native_sha256": sha(native), "transition": "legal_state",
                    "reply_model": "max_score"},
        "files": files,
        "binaries": [
            {"path": str(native.relative_to(REPO)), "bytes": native.stat().st_size,
             "sha256": sha(native)},
            {"path": str(lexicon.relative_to(REPO)), "bytes": lexicon.stat().st_size,
             "sha256": sha(lexicon)},
        ],
        "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                                    capture_output=True, text=True, check=True).stdout.strip(),
        "worktree_dirty": True,
        "outcome_limit": "matched diagnostic enrichment only; no competitive-strength or champion-promotion claim",
    }
    payload = {**body, "freeze_sha256": canonical(body)}
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": payload["status"], "freeze_sha256": payload["freeze_sha256"],
                      "file_count": len(files), "native_extension": str(native)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
