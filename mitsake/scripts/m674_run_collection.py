"""One-shot M674 public-root collection; source-panel outcomes remain unopened."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SEEDS = {
    "macondo-hasty": list(range(20296208, 20296218)),
    "macondo-simming": list(range(20296218, 20296228)),
    "macondo-elite": list(range(20296228, 20296238)),
}
WALL_CAP_SECONDS = 2700.0


def _digest(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def _save(path: Path, value: dict) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def _kill_tree(process: subprocess.Popen) -> None:
    subprocess.run(
        ["taskkill", "/PID", str(process.pid), "/T", "/F"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    process.wait()


def _collect_position(events: list[dict], profile: str, seed: int, lexicon):
    from scrabble_engine.robust_reply_collection import _eligible

    game_events = sorted(
        (event for event in events if int(event.get("seed", -1)) == seed),
        key=lambda event: int(event.get("turn_index", -1)),
    )
    candidates = []
    consecutive_zeros = 0
    for event in game_events:
        enriched = dict(event)
        enriched["consecutive_zeros_before"] = consecutive_zeros
        candidates.append(enriched)
        consecutive_zeros = consecutive_zeros + 1 if int(event.get("move_score", 0)) == 0 else 0
    candidates.sort(key=lambda event: hashlib.sha256(
        f"M674|candidate|{profile}|{seed}|{int(event.get('turn_index', -1))}".encode()
    ).hexdigest())
    for event in candidates:
        eligible = _eligible(event, lexicon)
        if eligible is None:
            continue
        state, legal_count = eligible
        if legal_count < 12:
            continue
        identity = {
            "profile": profile,
            "seed": seed,
            "turn_index": int(event["turn_index"]),
            "state": state,
        }
        encoded = json.dumps(identity, sort_keys=True, separators=(",", ":")).encode()
        return {
            "position_id": f"M674-{profile}-{seed}-{int(event['turn_index']):03d}",
            "source_game_id": f"{profile}-{seed}",
            "profile": profile,
            "seed": seed,
            "turn_index": int(event["turn_index"]),
            "legal_plays": legal_count,
            "identity_sha256": hashlib.sha256(encoded).hexdigest(),
            "state": state,
        }
    return None


def _split(positions: list[dict]) -> None:
    by_profile: dict[str, list[dict]] = {}
    for position in positions:
        by_profile.setdefault(str(position["profile"]), []).append(position)
    for profile, rows in by_profile.items():
        ranked = sorted(rows, key=lambda row: hashlib.sha256(
            f"M674|split|{profile}|{int(row['seed'])}".encode()
        ).hexdigest())
        split_at = len(ranked) // 2
        for index, row in enumerate(ranked):
            row["split"] = "development" if index < split_at else "heldout"


def run() -> None:
    from scripts.m673_run_collection import (
        HELPER,
        MACONDO,
        ONNX,
        PANEL,
        _command as m673_command,
    )
    from scripts.m674_freeze import verify_source
    from scrabble_engine.benchmark_seeds import validate_panel_seeds
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon

    source = verify_source()
    if source.get("seeds") != SEEDS:
        raise RuntimeError("M674 seed block differs from the frozen source plan")
    manifest_path = EXP / "M-674_collection_manifest.json"
    cohort_path = EXP / "M-674_position_cohort.json"
    if manifest_path.exists() or cohort_path.exists():
        raise RuntimeError("M674 collection artifacts already exist; one attempt only")
    for seeds in SEEDS.values():
        error = validate_panel_seeds(seeds[0], len(seeds))
        if error:
            raise RuntimeError(f"invalid M674 seed reservation: {error}")
    inputs = [PANEL, MACONDO / "macondo.exe", HELPER, ONNX, default_lexicon_path()]
    missing = [str(path) for path in inputs if not path.is_file()]
    if missing:
        raise FileNotFoundError("M674 pinned inputs missing: " + ", ".join(missing))

    started = time.monotonic()
    manifest = {
        "experiment": "M674",
        "status": "COLLECTING",
        "purpose": "label-free public-root source games only; outcomes unopened",
        "macondo_version": "v0.13.9+NWL23.kwg+cgp-bot",
        "profiles_and_seeds": SEEDS,
        "wall_cap_seconds": WALL_CAP_SECONDS,
        "arms": [],
    }
    _save(manifest_path, manifest)
    turns_by_profile: dict[str, Path] = {}
    for profile, seeds in SEEDS.items():
        prefix = EXP / f"M-674_source_{profile}"
        panel_json = prefix.with_name(prefix.name + "_panel.json")
        turns_jsonl = prefix.with_name(prefix.name + "_turns.jsonl")
        console = prefix.with_name(prefix.name + "_console.log")
        if any(path.exists() for path in (panel_json, turns_jsonl, console)):
            raise RuntimeError(f"M674 source outputs already exist for {profile}")
        remaining = WALL_CAP_SECONDS - (time.monotonic() - started)
        if remaining <= 0:
            raise TimeoutError("M674 collection cap reached; retire all reserved seeds")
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
        command = m673_command(profile, seeds[0], panel_json, turns_jsonl)
        experiment_index = command.index("--experiment-id") + 1
        command[experiment_index] = f"M-674_source_{profile}"
        arm_started = time.monotonic()
        try:
            with console.open("xb") as log:
                process = subprocess.Popen(command, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
                try:
                    return_code = process.wait(timeout=remaining)
                except subprocess.TimeoutExpired:
                    _kill_tree(process)
                    raise TimeoutError("M674 source collection exceeded its combined 45-minute cap")
        except Exception:
            manifest["status"] = "FAILED_RETIRE_SEEDS"
            _save(manifest_path, manifest)
            raise
        manifest["arms"].append({
            "profile": profile,
            "base_seed": seeds[0],
            "games": 10,
            "return_code": return_code,
            "wall_seconds": time.monotonic() - arm_started,
            "panel_json_sha256": _digest(panel_json) if panel_json.exists() else None,
            "turns_sha256": _digest(turns_jsonl) if turns_jsonl.exists() else None,
            "console_sha256": _digest(console),
        })
        _save(manifest_path, manifest)
        if return_code != 0 or not panel_json.is_file() or not turns_jsonl.is_file():
            manifest["status"] = "FAILED_RETIRE_SEEDS"
            _save(manifest_path, manifest)
            raise RuntimeError(f"M674 source panel failed for {profile}; seeds retired")
        turns_by_profile[profile] = turns_jsonl

    lexicon = get_cached_lexicon(str(default_lexicon_path().resolve()))
    positions = []
    eligible_by_profile = {}
    for profile, seeds in SEEDS.items():
        events = [
            json.loads(line)
            for line in turns_by_profile[profile].read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        eligible = []
        for seed in seeds:
            selected = _collect_position(events, profile, seed, lexicon)
            if selected is not None:
                eligible.append(selected)
        eligible_by_profile[profile] = len(eligible)
        positions.extend(eligible)
    if any(count < 8 for count in eligible_by_profile.values()):
        manifest["status"] = "INFEASIBLE_RETIRE_SEEDS"
        manifest["eligible_positions_by_profile"] = eligible_by_profile
        _save(manifest_path, manifest)
        raise RuntimeError("M674 fewer than eight eligible roots/profile; no replacement seeds")
    if len(positions) != 30:
        manifest["status"] = "INCOMPLETE_RETIRE_SEEDS"
        manifest["eligible_positions_by_profile"] = eligible_by_profile
        _save(manifest_path, manifest)
        raise RuntimeError("M674 target is exactly 30 roots; no replacements allowed")
    _split(positions)
    split_counts = Counter(row["split"] for row in positions)
    profile_split_counts = {
        profile: dict(Counter(row["split"] for row in positions if row["profile"] == profile))
        for profile in SEEDS
    }
    if split_counts != {"development": 15, "heldout": 15} or any(
        values != {"development": 5, "heldout": 5} for values in profile_split_counts.values()
    ):
        raise RuntimeError("M674 frozen split is not balanced 5/profile/half")
    cohort = {
        "experiment": "M674",
        "status": "COHORT_COMPLETE_OUTCOMES_UNOPENED",
        "profiles_and_seeds": SEEDS,
        "eligible_positions_by_profile": eligible_by_profile,
        "positions": positions,
        "split_counts": dict(split_counts),
        "profile_split_counts": profile_split_counts,
        "source_freeze_sha256": source["freeze_sha256"],
        "collection_manifest_sha256": _digest(manifest_path),
        "selection": "M674 deterministic label-free public state eligibility and hash-sorted candidate/split procedures",
    }
    _save(cohort_path, cohort)
    manifest["status"] = "COHORT_COMPLETE_OUTCOMES_UNOPENED"
    manifest["eligible_positions_by_profile"] = eligible_by_profile
    manifest["split_counts"] = dict(split_counts)
    manifest["profile_split_counts"] = profile_split_counts
    manifest["cohort_sha256"] = _digest(cohort_path)
    manifest["elapsed_seconds"] = time.monotonic() - started
    _save(manifest_path, manifest)
    print(json.dumps({
        "status": manifest["status"],
        "eligible_positions_by_profile": eligible_by_profile,
        "split_counts": dict(split_counts),
        "profile_split_counts": profile_split_counts,
        "elapsed_seconds": manifest["elapsed_seconds"],
        "cohort_sha256": manifest["cohort_sha256"],
    }, indent=2))


if __name__ == "__main__":
    run()
