"""One-shot two-profile M725 pipeline feasibility probe on retired fixture seeds."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PYTHON = ENGINE / ".venv" / "Scripts" / "python.exe"
PANEL = ENGINE / "scripts" / "ex043_macondo_panel.py"
MACONDO = ROOT / ".tools" / "macondo-v0.13.9"
BOT = ROOT / ".tools" / "macondo-cgp-bot-v0.13.9-cgo-1p2.exe"
ONNX = ROOT / ".tools" / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"
FIXTURES = (("macondo-hasty", 7250001), ("macondo-simming", 7250002))
OUT = EXP / "M-725_runtime_probe.json"
CAP_SECONDS = 1200
sys.path.insert(0, str(ENGINE))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def normalize(source: Path, target: Path, profile: str) -> None:
    with source.open("r", encoding="utf-8") as inp, target.open("x", encoding="utf-8") as out:
        for row in map(json.loads, inp):
            actor = row.get("agent_id")
            if actor == profile:
                row["agent_id"] = "macondo-simming"
            elif actor != "search":
                raise RuntimeError(f"M725 fixture unexpected actor: {actor}")
            out.write(json.dumps(row, separators=(",", ":")) + "\n")


def main() -> None:
    if Path(sys.executable).resolve() != PYTHON.resolve():
        raise SystemExit(f"wrong interpreter {sys.executable}")
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M725 one-shot runtime probe")
    model_path = EXP / "M-704_selected_model_freeze.json"
    model = json.loads(model_path.read_text(encoding="utf-8")); body = dict(model)
    expected = body.pop("model_freeze_sha256", None)
    actual = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if expected != actual:
        raise RuntimeError("M725 fixture frozen M704 model hash mismatch")
    from scrabble_engine.m725_profile_posterior import score_game_rows

    env = os.environ.copy()
    env.update({"SCRABBLE_ENGINE": "rust", "EX043_OPPONENT_VERSION": "v0.13.9+NWL23.kwg+cgp-bot",
                "MACONDO_DEFAULT_LEXICON": "NWL23", "MACONDO_CGP_BOT_EXE": str(BOT),
                "MACONDO_CGP_BOT_TIMEOUT_SIM": "12", "MACONDO_BOT_SIM_THREADS": "1",
                "MACONDO_BOT_MASTER_SEED": "db4631ec4107cabeb55b5869592f9445dc65858ef3184f1b77919cd86a8eebfe",
                "MACONDO_ONNXRUNTIME_LIB": str(ONNX)})
    panel_args = ["--games", "1", "--search-trials", "8", "--search-candidates", "12",
                  "--search-rollout-depth", "2", "--search-rollout-depth-ms-cap", "1200",
                  "--search-candidate-pool", "equity_score_union", "--search-reply-eval", "max_score",
                  "--search-rollout-utility", "legacy", "--search-warmup-native"]
    started = time.monotonic(); profiles = []
    try:
        for profile, seed in FIXTURES:
            stem = f"M-725_runtime_{profile}_{seed}"
            panel = EXP / "bench-external" / f"{stem}.json"
            turns = EXP / "bench-external" / f"{stem}_turns.jsonl"
            normalized = EXP / "bench-external" / f"{stem}_normalized_turns.jsonl"
            log = EXP / "bench-external" / f"{stem}.log"
            if any(path.exists() for path in (panel, turns, normalized, log)):
                raise FileExistsError(f"M725 fixture output already exists for {seed}")
            command = [str(PYTHON), str(PANEL), "--base-seed", str(seed), "--json-out", str(panel),
                       "--turn-jsonl-out", str(turns), "--include-macondo-rack-in-turns",
                       "--macondo-dir", str(MACONDO), "--macondo-opponent", profile,
                       "--experiment-id", "M-725-runtime", *panel_args]
            with log.open("xb") as output:
                proc = subprocess.Popen(command, cwd=ENGINE, env=env, stdout=output,
                                        stderr=subprocess.STDOUT,
                                        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0,
                                        start_new_session=os.name != "nt")
                remaining = CAP_SECONDS - (time.monotonic() - started)
                try:
                    code = proc.wait(timeout=max(0, remaining))
                except subprocess.TimeoutExpired:
                    if os.name == "nt":
                        subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
                    else:
                        proc.kill()
                    proc.wait(); code = 124
            if code or not panel.is_file() or not turns.is_file():
                raise RuntimeError(f"M725 runtime fixture failed for {profile}, exit={code}")
            report = json.loads(panel.read_text(encoding="utf-8"))
            details = report.get("games_detail", [])
            if (len(details) != 1 or int(details[0]["seed"]) != seed
                    or details[0].get("truncated") or not details[0].get("end_reason")):
                raise RuntimeError(f"M725 fixture game identity/terminal gate failed: {profile}")
            normalize(turns, normalized, profile)
            spec = importlib.util.spec_from_file_location(
                f"m725_fixture_m632_{profile}", ENGINE / "scripts" / "m632_score_phase_policy.py")
            scorer = importlib.util.module_from_spec(spec); spec.loader.exec_module(scorer)
            rows, audit = scorer.extract_legal_action_rows(normalized, [seed], 1)
            if audit["rack_leaks"] or not rows:
                raise RuntimeError(f"M725 fixture legal replay/rack leak gate failed: {profile}")
            own = model["profile_models"][profile]["temperatures"]
            other = model["profile_models"]["macondo-simming" if profile == "macondo-hasty" else "macondo-hasty"]["temperatures"]
            temps = [[own["bag_count_before_ge_10"], own["bag_count_before_lt_10"]],
                     [other["bag_count_before_ge_10"], other["bag_count_before_lt_10"]]]
            if profile == "macondo-simming":
                temps.reverse()
            scored = score_game_rows(rows, temps)
            if scored["action_count"] < 1 or any(not math.isfinite(x)
                    for x in (*scored["fixed_mixture_logps"], *scored["prequential_logps"])):
                raise RuntimeError(f"M725 fixture posterior output invalid: {profile}")
            profiles.append({"profile": profile, "fixture_seed": seed,
                             "legal_replayed_actions": audit["legal_plays_replayed"],
                             "eligible_actions": scored["action_count"],
                             "panel_sha256": sha(panel), "turns_sha256": sha(turns),
                             "normalized_turns_sha256": sha(normalized), "rack_leaks": audit["rack_leaks"]})
            if time.monotonic() - started > CAP_SECONDS:
                raise TimeoutError("M725 combined fixture runtime exceeded 1,200 seconds")
    except BaseException as exc:
        failure = {"experiment": "M725", "status": "FAIL_STOP", "reason": repr(exc),
                   "fixture_seeds": [seed for _, seed in FIXTURES],
                   "profiles_completed": profiles, "numeric_values_persisted": False,
                   "target_seeds_reserved": False, "elapsed_seconds": time.monotonic() - started}
        failure["probe_sha256"] = hashlib.sha256(
            json.dumps(failure, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        OUT.write_text(json.dumps(failure, indent=2) + "\n", encoding="utf-8")
        raise
    result = {"experiment": "M725", "status": "PASS", "fixture_seeds_retired": [7250001, 7250002],
              "profiles": profiles, "elapsed_seconds": time.monotonic() - started,
              "runtime_cap_seconds": CAP_SECONDS, "numeric_values_persisted": False,
              "model_freeze_sha256": expected, "target_seeds_reserved": False}
    result["probe_sha256"] = hashlib.sha256(
        json.dumps(result, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "elapsed_seconds": result["elapsed_seconds"],
                      "profiles": profiles}, indent=2))


if __name__ == "__main__":
    import math
    main()
