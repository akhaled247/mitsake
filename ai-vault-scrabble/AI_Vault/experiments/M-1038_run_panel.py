#!/usr/bin/env python3
"""M-1038 Macondo v0.13.8 level5-prob panel runner (validate-only / smoke / per-arm invoke)."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCRIPT_PATH = Path(__file__).resolve()
EXP_DIR = SCRIPT_PATH.parent
REPO_ROOT = SCRIPT_PATH.parents[3]
MITSake = REPO_ROOT / "mitsake"
PYTHON = MITSake / ".venv" / "Scripts" / "python.exe"
EX043 = MITSake / "scripts" / "ex043_macondo_panel.py"
SEED_REGISTRY = REPO_ROOT / "docs" / "plan" / "benchmark-seeds.md"

BASE_SEED = 20301475
CLUSTER_COUNT = 40
LAST_SEED = BASE_SEED + CLUSTER_COUNT - 1
GAMES_PER_ARM = 80
SMOKE_SEED = 10380001
SMOKE_GAMES = 2

MACONDO_DIR = REPO_ROOT / ".tools" / "macondo-v0.13.8"
MACONDO_EXE = MACONDO_DIR / "macondo.exe"
HELPER_EXE = REPO_ROOT / ".tools" / "macondo-cgp-bot.exe"
KWG = MACONDO_DIR / "data" / "lexica" / "gaddag" / "NWL23.kwg"
KLV2 = MACONDO_DIR / "data" / "lexica" / "gaddag" / "NWL23.klv2"

PINNED_MACONDO_EXE_SHA256 = "19ebb9088898d76bb34fa419949620e3c6ae23c718fca008905f46b8e3435330"
PINNED_KWG_SHA256 = "3e74af981fdd974e107283f686da0fe4b7ec84ad0d825d444330c338c33b91ba"
PINNED_KLV2_SHA256 = "37dea945c29c3773eb4cd5a4117f3d3256c8b548cd3bf3b5ce8a219cb5e0a3fa"
OPPONENT_VERSION = "v0.13.8+14c080b57608+NWL23.kwg+NWL23.klv2+cgp-bot+LEVEL5_PROBABILISTIC"

REQUIRED_ENVS = {
    "MITSAKE_SEARCH_PARALLEL_WORKERS": "1",
    "MACONDO_BOT_DECISION_TIMEOUT_SEC": "1.2",
    "MACONDO_CGP_BOT_TIMEOUT": "180",
    "SCRABBLE_ENGINE": "rust",
}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _native_pyd_path() -> Path:
    site = MITSake / ".venv" / "Lib" / "site-packages" / "scrabble_native"
    matches = sorted(site.glob("scrabble_native*.pyd"))
    if not matches:
        raise FileNotFoundError(f"no scrabble_native .pyd under {site}")
    return matches[0]


def _seed_row() -> dict[str, str] | None:
    text = SEED_REGISTRY.read_text(encoding="utf-8")
    for line in text.splitlines():
        if line.startswith(f"| {BASE_SEED} |"):
            parts = [part.strip() for part in line.strip("|").split("|")]
            return {"base": parts[0], "clusters": parts[1], "last": parts[2], "status": parts[3]}
    return None


def _collision_scan_official_block() -> list[str]:
    hits: list[str] = []
    registry = SEED_REGISTRY.read_text(encoding="utf-8")
    for line in registry.splitlines():
        if not line.startswith("|"):
            continue
        parts = [part.strip() for part in line.strip("|").split("|")]
        if len(parts) < 4:
            continue
        try:
            row_base = int(parts[0])
            row_last = int(parts[2])
        except ValueError:
            continue
        if row_base == BASE_SEED and row_last == LAST_SEED:
            continue
        if row_base <= LAST_SEED and row_last >= BASE_SEED:
            hits.append(f"benchmark-seeds-overlap:{parts[0]}-{parts[2]}:{parts[3]}")
    proc = subprocess.run(
        [
            "rg",
            "-l",
            f'"base_seed"\\s*:\\s*{BASE_SEED}',
            "ai-vault-scrabble/AI_Vault/experiments",
            "--glob",
            "*.json",
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    for rel in (proc.stdout or "").splitlines():
        rel = rel.replace("\\", "/").strip()
        if rel and "M-1038" not in rel:
            hits.append(rel)
    return sorted(set(hits))[:50]


def _assert_pins(helper_sha: str | None, pyd_sha: str | None) -> dict[str, Any]:
    checks: dict[str, Any] = {}
    for label, path, expected in (
        ("macondo_exe", MACONDO_EXE, PINNED_MACONDO_EXE_SHA256),
        ("nwl23_kwg", KWG, PINNED_KWG_SHA256),
        ("nwl23_klv2", KLV2, PINNED_KLV2_SHA256),
    ):
        if not path.is_file():
            raise SystemExit(f"M-1038 preflight: missing {label} at {path}")
        actual = _sha256(path).lower()
        if actual != expected.lower():
            raise SystemExit(f"M-1038 preflight: {label} sha256 mismatch")
        checks[label] = actual
    if not HELPER_EXE.is_file():
        raise SystemExit(f"M-1038 preflight: missing helper {HELPER_EXE}")
    helper_sha = helper_sha or _sha256(HELPER_EXE).lower()
    checks["cgp_helper"] = helper_sha
    pyd_path = _native_pyd_path()
    pyd_sha = pyd_sha or _sha256(pyd_path).lower()
    checks["native_pyd"] = pyd_sha
    checks["native_pyd_path"] = str(pyd_path)
    return checks


def validate_only() -> dict[str, Any]:
    sys.path.insert(0, str(MITSake))
    from scrabble_engine.agents import SearchAgent

    pins = _assert_pins(None, None)
    row = _seed_row()
    if row is None:
        raise SystemExit("M-1038 preflight: seed registry row missing")
    if row["status"] not in {"RESERVED_NOT_INVOKED", "INVOKED_RETIRED"}:
        raise SystemExit(f"M-1038 preflight: unexpected seed status {row['status']!r}")
    if row["last"] != str(LAST_SEED):
        raise SystemExit(f"M-1038 preflight: expected last seed {LAST_SEED}, got {row['last']!r}")
    collisions = _collision_scan_official_block()
    if collisions:
        raise SystemExit(f"M-1038 preflight: official block collision samples: {collisions[:5]}")

    control = SearchAgent(
        seed=SMOKE_SEED,
        candidates=12,
        trials=64,
        rollout_depth=2,
        rollout_depth_ms_cap=1200.0,
        candidate_pool="equity_score_union",
        reply_eval="max_score",
        depth2_objective="spread",
        search_depth2_parallel_inner_movegen=False,
        reject_score_sacrifice_override=True,
    )
    treatment = SearchAgent(
        seed=SMOKE_SEED,
        candidates=12,
        trials=64,
        rollout_depth=2,
        rollout_depth_ms_cap=1200.0,
        candidate_pool="equity_score_union",
        reply_eval="max_score",
        depth2_objective="spread",
        search_depth2_parallel_inner_movegen=True,
        reject_score_sacrifice_override=True,
    )
    search_kwargs = {
        "control_search_depth2_parallel_inner_movegen": control.search_depth2_parallel_inner_movegen,
        "treatment_search_depth2_parallel_inner_movegen": treatment.search_depth2_parallel_inner_movegen,
    }
    return {
        "validate_only": True,
        "experiment_id": "M-1038",
        "utc": datetime.now(timezone.utc).isoformat(),
        "git_head": _git_head(),
        "opponent_version": OPPONENT_VERSION,
        "base_seed": BASE_SEED,
        "last_seed": LAST_SEED,
        "games_per_arm": GAMES_PER_ARM,
        "seed_registry_row": row,
        "collision_sample_count": len(collisions),
        "pins": pins,
        "search_kwargs": search_kwargs,
        "required_env": REQUIRED_ENVS,
    }


def _git_head() -> str | None:
    try:
        proc = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode == 0:
            return proc.stdout.strip()
    except OSError:
        return None
    return None


def _panel_env() -> dict[str, str]:
    env = os.environ.copy()
    env["MACONDO_DIR"] = str(MACONDO_DIR)
    env["MACONDO_DATA_PATH"] = str(MACONDO_DIR / "data")
    env["MACONDO_CGP_BOT_EXE"] = str(HELPER_EXE)
    for key, value in REQUIRED_ENVS.items():
        env[key] = value
    return env


def _ex043_cmd(*, arm: str, base_seed: int, games: int, json_out: Path) -> list[str]:
    parallel_inner = arm == "treatment"
    cmd = [
        str(PYTHON),
        str(EX043),
        "--experiment-id",
        f"M-1038-{arm}",
        "--macondo-opponent",
        "macondo-level5-prob",
        "--macondo-dir",
        str(MACONDO_DIR),
        "--base-seed",
        str(base_seed),
        "--games",
        str(games),
        "--seat-swap-pairs",
        "--search-rollout-depth",
        "2",
        "--search-candidates",
        "12",
        "--search-trials",
        "64",
        "--search-rollout-depth-ms-cap",
        "1200",
        "--search-candidate-pool",
        "equity_score_union",
        "--search-reply-eval",
        "max_score",
        "--search-depth2-objective",
        "spread",
        "--search-warmup-native",
        "--overwrite",
        "--json-out",
        str(json_out),
    ]
    if parallel_inner:
        cmd.append("--search-depth2-parallel-inner-movegen")
    return cmd


def _integrity_smoke(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise SystemExit(f"M-1038 smoke integrity: missing {path}")
    payload = json.loads(path.read_text(encoding="utf-8"))
    games = payload.get("games_detail") or []
    if len(games) < 1:
        raise SystemExit("M-1038 smoke integrity: no games_detail")
    for row in games:
        if row.get("truncated"):
            raise SystemExit("M-1038 smoke integrity: truncated game")
        spread = row.get("spread_search")
        if spread is None:
            raise SystemExit("M-1038 smoke integrity: missing spread_search")
        _wall_total(row)
        errors = row.get("macondo_bestplay_context_errors") or []
        for err in errors:
            if err:
                raise SystemExit(f"M-1038 smoke integrity: context_error {err!r}")
    flag = bool(payload.get("search_depth2_parallel_inner_movegen"))
    return {"games": len(games), "mean_spread": payload.get("mean_spread"), "parallel_inner_flag": flag}


def _wall_total(row: dict[str, Any]) -> float:
    if row.get("full_decision_wall_ms_total") is not None:
        return float(row["full_decision_wall_ms_total"])
    parts = row.get("full_decision_wall_ms_by_decision") or []
    if not parts:
        raise SystemExit("M-1038 integrity: missing full_decision_wall_ms_by_decision")
    return float(sum(float(x) for x in parts))


def run_smoke() -> int:
    validate_only()
    env = _panel_env()
    for arm in ("control", "treatment"):
        out = EXP_DIR / f"M-1038_smoke_{arm}_{SMOKE_SEED}.json"
        cmd = _ex043_cmd(arm=arm, base_seed=SMOKE_SEED, games=SMOKE_GAMES, json_out=out)
        proc = subprocess.run(cmd, cwd=MITSake, env=env, capture_output=False)
        if proc.returncode != 0:
            raise SystemExit(f"M-1038 smoke {arm} exit {proc.returncode}")
        meta = _integrity_smoke(out)
        expected_flag = arm == "treatment"
        if meta["parallel_inner_flag"] != expected_flag:
            raise SystemExit(f"M-1038 smoke {arm}: search_depth2_parallel_inner_movegen flag mismatch")
    print(json.dumps({"smoke": "pass", "seed": SMOKE_SEED}, indent=2))
    return 0


def _mark_invoked_retired() -> None:
    text = SEED_REGISTRY.read_text(encoding="utf-8")
    old = f"| {BASE_SEED} | {CLUSTER_COUNT} | {LAST_SEED} | RESERVED_NOT_INVOKED |"
    new = f"| {BASE_SEED} | {CLUSTER_COUNT} | {LAST_SEED} | INVOKED_RETIRED |"
    if old not in text:
        if new in text or f"| {BASE_SEED} | {CLUSTER_COUNT} | {LAST_SEED} | INVOKED_RETIRED |" in text:
            return
        raise SystemExit("M-1038: cannot mark INVOKED_RETIRED â€” registry row mismatch")
    SEED_REGISTRY.write_text(text.replace(old, new, 1), encoding="utf-8")


def _integrity_official(path: Path, *, expect_parallel_inner: bool) -> None:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if bool(payload.get("search_depth2_parallel_inner_movegen")) != expect_parallel_inner:
        raise SystemExit("M-1038 official integrity: treatment flag mismatch in JSON header")
    games = payload.get("games_detail") or []
    if len(games) != GAMES_PER_ARM:
        raise SystemExit(f"M-1038 official integrity: expected {GAMES_PER_ARM} games")
    for index, row in enumerate(games):
        expected_seed = BASE_SEED + index // 2
        if int(row.get("seed", -1)) != expected_seed:
            raise SystemExit(f"M-1038 official integrity: seed mismatch at {index}")
        if row.get("truncated"):
            raise SystemExit("M-1038 official integrity: truncated game")
        _wall_total(row)


def invoke_arm(arm: str) -> int:
    validate_only()
    row = _seed_row()
    if row and row["status"] == "RESERVED_NOT_INVOKED":
        _mark_invoked_retired()
    elif row and row["status"] != "INVOKED_RETIRED":
        raise SystemExit(f"M-1038: refuse invoke with seed status {row['status']!r}")

    out = EXP_DIR / f"M-1038_{arm}_results.json"
    stdout_log = EXP_DIR / f"M-1038_{arm}_panel_stdout.log"
    stderr_log = EXP_DIR / f"M-1038_{arm}_panel_stderr.log"
    cmd = _ex043_cmd(arm=arm, base_seed=BASE_SEED, games=GAMES_PER_ARM, json_out=out)
    with stdout_log.open("w", encoding="utf-8") as so, stderr_log.open("w", encoding="utf-8") as se:
        proc = subprocess.run(cmd, cwd=MITSake, env=_panel_env(), stdout=so, stderr=se)
    status = {
        "arm": arm,
        "exit_code": proc.returncode,
        "results_exists": out.is_file(),
        "utc": datetime.now(timezone.utc).isoformat(),
    }
    (EXP_DIR / f"M-1038_{arm}_process_status.json").write_text(
        json.dumps(status, indent=2), encoding="utf-8"
    )
    if proc.returncode != 0 or not out.is_file():
        raise SystemExit(f"M-1038 official {arm} failed: exit={proc.returncode}")
    _integrity_official(out, expect_parallel_inner=(arm == "treatment"))
    print(json.dumps(status, indent=2))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--arm", choices=("control", "treatment"))
    parser.add_argument("--invoke", action="store_true")
    args = parser.parse_args()
    if args.validate_only:
        print(json.dumps(validate_only(), indent=2))
        return 0
    if args.smoke:
        return run_smoke()
    if args.invoke:
        if not args.arm:
            parser.error("--invoke requires --arm control|treatment")
        return invoke_arm(args.arm)
    parser.error("pass --validate-only, --smoke, or --arm â€¦ --invoke")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())