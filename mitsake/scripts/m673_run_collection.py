"""One-shot M673 source-game collection; never opens panel outcomes for analysis."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
MACONDO = REPO / ".tools" / "macondo-v0.13.9"
HELPER = REPO / ".tools" / "macondo-cgp-bot-v0.13.9-cgo-1p2.exe"
ONNX = REPO / ".tools" / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"
PANEL = ROOT / "scripts" / "ex043_macondo_panel.py"
SEEDS = {
    "macondo-hasty": list(range(20296178, 20296188)),
    "macondo-simming": list(range(20296188, 20296198)),
    "macondo-elite": list(range(20296198, 20296208)),
}
WALL_CAP_SECONDS = 2700.0


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _command(profile: str, base_seed: int, json_out: Path, turns_out: Path) -> list[str]:
    return [
        sys.executable,
        str(PANEL),
        "--base-seed", str(base_seed),
        "--games", "10",
        "--macondo-dir", str(MACONDO),
        "--macondo-opponent", profile,
        "--search-warmup-native",
        "--search-candidates", "6",
        "--search-trials", "4",
        "--search-rollout-depth", "1",
        "--search-rollout-depth-ms-cap", "1200",
        "--search-exact-endgame-tile-threshold", "6",
        "--search-reply-eval", "max_score",
        "--search-rollout-utility", "legacy",
        "--search-candidate-pool", "equity",
        "--include-search-rack-in-turns",
        "--turn-jsonl-out", str(turns_out),
        "--json-out", str(json_out),
        "--experiment-id", f"M-673_source_{profile}",
    ]


def _kill_tree(process: subprocess.Popen) -> None:
    subprocess.run(
        ["taskkill", "/PID", str(process.pid), "/T", "/F"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    process.wait()


def _write(path: Path, data: dict) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def run() -> None:
    from scrabble_engine.benchmark_seeds import validate_panel_seeds
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.robust_reply_collection import assign_profile_splits, select_game_position
    from scripts.m673_freeze import verify_source

    source_freeze = verify_source()
    if source_freeze.get("seeds") != SEEDS:
        raise RuntimeError("M673 seed reservation differs from frozen source plan")
    manifest_path = EXP / "M-673_collection_manifest.json"
    cohort_path = EXP / "M-673_position_cohort.json"
    if manifest_path.exists() or cohort_path.exists():
        raise RuntimeError("M673 collection artifacts already exist; one attempt only")
    for profile, seeds in SEEDS.items():
        error = validate_panel_seeds(seeds[0], len(seeds))
        if error:
            raise RuntimeError(f"invalid seed reservation for {profile}: {error}")

    inputs = [PANEL, MACONDO / "macondo.exe", HELPER, ONNX, default_lexicon_path()]
    missing = [str(path) for path in inputs if not path.is_file()]
    if missing:
        raise FileNotFoundError("M673 pinned inputs missing: " + ", ".join(missing))

    started = time.monotonic()
    manifest = {
        "experiment": "M673",
        "status": "COLLECTING",
        "purpose": "public legal-root collection only; panel outcomes are not analyzed",
        "macondo_version": "v0.13.9+NWL23.kwg+cgp-bot",
        "profiles_and_seeds": SEEDS,
        "wall_cap_seconds": WALL_CAP_SECONDS,
        "arms": [],
    }
    _write(manifest_path, manifest)
    turns_by_profile: dict[str, Path] = {}
    for profile, seeds in SEEDS.items():
        prefix = EXP / f"M-673_source_{profile}"
        json_out = prefix.with_name(prefix.name + "_panel.json")
        turns_out = prefix.with_name(prefix.name + "_turns.jsonl")
        console = prefix.with_name(prefix.name + "_console.log")
        if any(path.exists() for path in (json_out, turns_out, console)):
            raise RuntimeError(f"M673 source output already exists for {profile}; one attempt only")
        remaining = WALL_CAP_SECONDS - (time.monotonic() - started)
        if remaining <= 0:
            raise TimeoutError("M673 combined source-collection cap reached; retire all reserved seeds")
        env = os.environ.copy()
        env.update({
            "SCRABBLE_ENGINE": "rust",
            "EX043_OPPONENT_VERSION": "v0.13.9+NWL23.kwg+cgp-bot",
            "MACONDO_DEFAULT_LEXICON": "NWL23",
            "MACONDO_CGP_BOT_EXE": str(HELPER),
            "MACONDO_CGP_BOT_TIMEOUT_SIM": "24",
            "MACONDO_CGP_BOT_TIMEOUT": "180",
            "MACONDO_BOT_SIM_THREADS": "1",
            "MACONDO_BOT_MASTER_SEED": "db4631ec4107cabeb55b5869592f9445dc65858ef3184f1b77919cd86a8eebfe",
            "MACONDO_ONNXRUNTIME_LIB": str(ONNX),
        })
        cmd = _command(profile, seeds[0], json_out, turns_out)
        arm_started = time.monotonic()
        try:
            with console.open("xb") as log:
                process = subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
                try:
                    code = process.wait(timeout=remaining)
                except subprocess.TimeoutExpired:
                    _kill_tree(process)
                    raise TimeoutError(f"M673 {profile} exceeded the shared 45-minute cap")
        except BaseException as error:
            manifest["status"] = "COLLECTION_FAILED_SEEDS_RETIRED"
            manifest["failure"] = f"{type(error).__name__}: {error}"
            manifest["elapsed_seconds"] = time.monotonic() - started
            manifest["retired_seeds"] = [seed for values in SEEDS.values() for seed in values]
            _write(manifest_path, manifest)
            raise
        record = {
            "profile": profile,
            "base_seed": seeds[0],
            "games": len(seeds),
            "command": cmd,
            "return_code": code,
            "wall_seconds": time.monotonic() - arm_started,
            "panel_json_sha256": sha256(json_out) if json_out.is_file() else None,
            "turns_jsonl_sha256": sha256(turns_out) if turns_out.is_file() else None,
            "console_sha256": sha256(console),
        }
        manifest["arms"].append(record)
        manifest["elapsed_seconds"] = time.monotonic() - started
        _write(manifest_path, manifest)
        if code != 0 or not json_out.is_file() or not turns_out.is_file():
            manifest["status"] = "COLLECTION_FAILED_SEEDS_RETIRED"
            manifest["retired_seeds"] = [seed for values in SEEDS.values() for seed in values]
            _write(manifest_path, manifest)
            raise RuntimeError(f"M673 source panel failed for {profile}; all seeds retired")
        turns_by_profile[profile] = turns_out

    # Only turn telemetry is parsed below. Panel JSON files are hashed, never opened.
    lexicon = get_cached_lexicon(str(default_lexicon_path().resolve()))
    positions: list[dict] = []
    profile_counts: dict[str, dict[str, int]] = {}
    for profile, seeds in SEEDS.items():
        events = [
            json.loads(line)
            for line in turns_by_profile[profile].read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        count = {"eligible": 0, "missing": 0}
        for seed in seeds:
            row = select_game_position(events, profile=profile, seed=seed, lexicon=lexicon)
            if row is None:
                count["missing"] += 1
            else:
                count["eligible"] += 1
                positions.append(row)
        profile_counts[profile] = count
    if any(count["eligible"] < 8 for count in profile_counts.values()):
        manifest["status"] = "COHORT_INFEASIBLE_PROFILE_MINIMUM"
        manifest["profile_position_counts"] = profile_counts
        manifest["retired_seeds"] = [seed for values in SEEDS.values() for seed in values]
        _write(manifest_path, manifest)
        _write(cohort_path, {"experiment": "M673", "status": manifest["status"], "positions": positions})
        raise RuntimeError("M673 profile yielded fewer than eight legal roots; no replacement allowed")
    if len(positions) != 30:
        manifest["status"] = "COHORT_INCOMPLETE_TARGET"
        manifest["profile_position_counts"] = profile_counts
        manifest["retired_seeds"] = [seed for values in SEEDS.values() for seed in values]
        _write(manifest_path, manifest)
        _write(cohort_path, {"experiment": "M673", "status": manifest["status"], "positions": positions})
        raise RuntimeError("M673 did not reach the fixed 30-root target; no replacement allowed")

    assign_profile_splits(positions)
    if sum(row["split"] == "development" for row in positions) != 15:
        raise RuntimeError("M673 split allocation did not produce 15 development roots")
    if sum(row["split"] == "heldout" for row in positions) != 15:
        raise RuntimeError("M673 split allocation did not produce 15 held-out roots")
    cohort = {
        "experiment": "M673",
        "status": "COHORT_COMPLETE_OUTCOMES_UNOPENED",
        "profiles": list(SEEDS),
        "profile_position_counts": profile_counts,
        "split_counts": {
            split: sum(row["split"] == split for row in positions)
            for split in ("development", "heldout")
        },
        "source_seed_blocks": SEEDS,
        "positions": positions,
    }
    _write(cohort_path, cohort)
    manifest["status"] = "COHORT_COMPLETE_OUTCOMES_UNOPENED"
    manifest["profile_position_counts"] = profile_counts
    manifest["position_cohort_sha256"] = sha256(cohort_path)
    manifest["retired_seeds"] = [seed for values in SEEDS.values() for seed in values]
    manifest["elapsed_seconds"] = time.monotonic() - started
    _write(manifest_path, manifest)
    print(json.dumps({
        "status": manifest["status"],
        "profile_position_counts": profile_counts,
        "split_counts": cohort["split_counts"],
        "elapsed_seconds": manifest["elapsed_seconds"],
        "position_cohort_sha256": manifest["position_cohort_sha256"],
    }, indent=2))


if __name__ == "__main__":
    run()
