"""Frozen M922 rack-posterior prediction and decision-value diagnostic."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import random
import re
import subprocess
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import psutil

REPO = Path(__file__).resolve().parents[2]
PACKAGE = REPO / "mitsake"
sys.path.insert(0, str(PACKAGE))
EXP = REPO / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-922"
DATA = OUT / "data"
FREEZE = OUT / "source_freeze.json"
PREFLIGHT = OUT / "preflight.json"
PROGRESS = OUT / "progress.jsonl"
PREREG = EXP / "M-922_rack_posterior_predictive_diagnostic_preregistration.md"
RESERVATION = EXP / "M-922_seed_reservation.json"
MASTER_SEED = EXP / "M-922_master_seed.txt"
SEEDS = list(range(20297771, 20297791))
PANEL = PACKAGE / "scripts/ex043_macondo_panel.py"
MACONDO = REPO / ".tools/macondo-v0.13.9"
HELPER = REPO / ".tools/macondo-cgp-bot-linux"
KLV2 = MACONDO / "data/lexica/gaddag/NWL23.klv2"
LEXICON = PACKAGE / "lexicons/nwl23.txt"
WORD_COUNT = 196_601
COLLECTION_LIMIT_SECONDS = 7200
VALUE_LIMIT_SECONDS = 3600
INFERENCE_LIMIT_SECONDS = 0.5
PARTICLES = 64
SEARCH_MODELS = ("uniform", "observed_play_softmax_phase_budgeted_posterior")

SOURCE_FILES = (
    "mitsake/scripts/m922_rack_posterior_predictive_diagnostic.py",
    "mitsake/scripts/ex043_macondo_panel.py",
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/opponent_belief.py",
    "mitsake/scrabble_engine/search_sampling.py",
    "mitsake/scrabble_engine/search_stats.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/m692_public_data.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/macondo_match.py",
    "mitsake/scrabble_engine/macondo_opponents.py",
    "mitsake/scrabble_native/src/lib.rs",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/tests/test_m922_rack_posterior_diagnostic.py",
    "mitsake/pyproject.toml",
    "mitsake/scrabble_native/Cargo.toml",
    "mitsake/scrabble_native/Cargo.lock",
    "ai-vault-scrabble/AI_Vault/experiments/M-922_rack_posterior_predictive_diagnostic_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-922_master_seed.txt",
    "ai-vault-scrabble/AI_Vault/experiments/M-920/results.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-920/analysis.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-920_seed_reservation.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-920_parallel_selection_confirmation_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-921_seed_reservation.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-921_rack_posterior_predictive_diagnostic_preregistration.md",
    "mitsake/scripts/m921_rack_posterior_predictive_diagnostic.py",
    "ai-vault-scrabble/AI_Vault/experiments/M-921/source_freeze.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-921/integrity_stop.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-921/process_record.json",
    "docs/plan/benchmark-seeds.md",
)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def _static_reservation() -> dict:
    r = json.loads(RESERVATION.read_text())
    return {
        "experiment_id": r.get("experiment_id"),
        "cluster_seeds": r.get("cluster_seeds"),
        "preregistration": r.get("preregistration"),
        "master_seed_sha256": r.get("master_seed_sha256"),
    }


def source_payload() -> dict:
    paths = [REPO / name for name in SOURCE_FILES]
    paths += [LEXICON, KLV2, MACONDO / "data/lexica/gaddag/NWL23.kwg",
              MACONDO / "macondo", HELPER, REPO / ".tools/go-1.26.1/bin/go"]
    missing = [str(p) for p in paths if not p.is_file()]
    if missing:
        raise RuntimeError(f"missing frozen input(s): {missing}")
    master = MASTER_SEED.read_text().strip()
    if len(master) != 64 or any(c not in "0123456789abcdefABCDEF" for c in master):
        raise RuntimeError("M922 master seed must contain exactly 64 hexadecimal characters")
    if hashlib.sha256(master.encode("ascii")).hexdigest() != _static_reservation()["master_seed_sha256"]:
        raise RuntimeError("M922 master seed does not match its reservation")
    import scrabble_native

    extension = Path(scrabble_native.__file__).resolve()
    return {
        "experiment_id": "M-922",
        "git_head": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
        "files_sha256": {str(p.relative_to(REPO)): sha(p) for p in paths},
        "static_reservation": _static_reservation(),
        "native_extension": {"path": str(extension), "sha256": sha(extension)},
        "runtime": {"python": sys.version, "platform": platform.platform(),
                    "machine": platform.machine(), "logical_cpus": psutil.cpu_count(),
                    "physical_cpus": psutil.cpu_count(logical=False),
                    "memory_bytes": psutil.virtual_memory().total},
        "lexicon_words": WORD_COUNT,
        "candidate": {"model": SEARCH_MODELS[1], "particles": PARTICLES,
                      "inference_limit_seconds": INFERENCE_LIMIT_SECONDS},
        "trajectory": {"control": "M920 serial_depth2", "opponent": "macondo-simming",
                       "threads": {"mitsake": 1, "macondo": 4},
                       "candidates": 12, "trials": 8, "depth": 2,
                       "decision_cap_ms": 6000.0},
        "collection_limit_seconds": COLLECTION_LIMIT_SECONDS,
        "value_limit_seconds": VALUE_LIMIT_SECONDS,
        "preregistration_sha256": sha(PREREG),
        "master_seed_sha256": sha(MASTER_SEED),
    }


def freeze() -> None:
    reservation = json.loads(RESERVATION.read_text())
    if reservation.get("status") != "RESERVED_NOT_INVOKED" or FREEZE.exists():
        raise RuntimeError("M922 must be uninvoked and have no existing source freeze")
    if reservation.get("cluster_seeds") != SEEDS or reservation.get("invoked_seeds") != []:
        raise RuntimeError("M922 seed reservation is not the registered unused block")
    m920 = json.loads((EXP / "M-920_seed_reservation.json").read_text())
    if m920.get("status") != "COMPLETE_ANALYZED" or m920.get("invoked_seeds") != list(range(20297731, 20297751)):
        raise RuntimeError("M922 collection is gated on the completed 20-pair M920 analysis")
    if not (EXP / "M-920" / "analysis.json").is_file():
        raise RuntimeError("M920 analysis artifact is missing")
    m921 = json.loads((EXP / "M-921_seed_reservation.json").read_text())
    if (m921.get("status") != "RETIRED_NO_ANALYSIS"
            or m921.get("invoked_seeds") != list(range(20297751, 20297771))
            or m921.get("outcome_analysis_performed") is not False):
        raise RuntimeError("M922 requires the fully retired, unanalyzed M921 cohort")
    if not (EXP / "M-921" / "integrity_stop.json").is_file():
        raise RuntimeError("M921 integrity disposition artifact is missing")
    # Exact seed collision check across prior reservations and the published ledger.
    for path in EXP.glob("M-*seed_reservation*.json"):
        if path == RESERVATION:
            continue
        payload = path.read_text(errors="replace")
        for seed in SEEDS:
            if str(seed) in payload:
                raise RuntimeError(f"M922 seed collision: {seed} appears in {path}")
    ledger = (REPO / "docs/plan/benchmark-seeds.md").read_text(errors="replace")
    prior_ledger = ledger.split("## M922", 1)[0]
    for seed in SEEDS:
        if re.search(rf"(?<!\d){seed}(?!\d)", prior_ledger):
            raise RuntimeError(f"M922 seed collision in benchmark ledger: {seed}")
    from scrabble_engine.benchmark_seeds import validate_panel_seeds

    error = validate_panel_seeds(SEEDS[0], len(SEEDS))
    if error:
        raise RuntimeError(error)
    OUT.mkdir(parents=True, exist_ok=True)
    FREEZE.write_text(json.dumps(source_payload(), indent=2) + "\n")


def check_freeze() -> dict:
    frozen = json.loads(FREEZE.read_text())
    current = source_payload()
    if frozen != current:
        changed = [name for name, digest in frozen.get("files_sha256", {}).items()
                   if current.get("files_sha256", {}).get(name) != digest]
        raise RuntimeError(f"frozen M922 input changed: {changed or 'runtime or settings'}")
    return frozen


def preflight() -> dict:
    check_freeze()
    from scrabble_engine.lexicon import get_cached_lexicon

    lexicon = get_cached_lexicon(str(LEXICON))
    if len(lexicon) != WORD_COUNT:
        raise RuntimeError(f"NWL23 has {len(lexicon)} words; expected {WORD_COUNT}")
    return {"experiment_id": "M-922", "preflight_pass": True,
            "games_invoked": 0, "seed_count": len(SEEDS), "lexicon": "NWL23",
            "word_count": len(lexicon), "freeze_sha256": sha(FREEZE)}


def collect_command() -> tuple[list[str], dict[str, str]]:
    cmd = [sys.executable, str(PANEL), "--base-seed", str(SEEDS[0]), "--games", str(len(SEEDS)),
           "--macondo-dir", str(MACONDO), "--macondo-opponent", "macondo-simming",
           "--experiment-id", "M-922-uniform-trajectory", "--search-candidates", "12",
           "--search-trials", "8", "--search-depth2-allocator", "uniform",
           "--search-rollout-depth", "2", "--search-rollout-depth-ms-cap", "6000",
           "--search-candidate-pool", "equity_score_union", "--search-depth2-objective", "spread",
           "--search-exact-endgame-tile-threshold", "6", "--search-warmup-native",
           "--include-search-public-views-in-turns", "--include-macondo-rack-in-turns",
           "--json-out", str(OUT / "panel.json"), "--turn-jsonl-out", str(OUT / "turns.jsonl")]
    env = os.environ.copy()
    env.update({"SCRABBLE_ENGINE": "rust", "MACONDO_CGP_BOT_EXE": str(HELPER),
                "MACONDO_CGP_BOT_TIMEOUT_SIM": "600", "MACONDO_BOT_SIM_THREADS": "4",
                "MACONDO_BOT_MASTER_SEED": MASTER_SEED.read_text().strip(),
                "MITSAKE_NWL23_KLV2_PATH": str(KLV2), "GOMAXPROCS": "4",
                "MITSAKE_SEARCH_PARALLEL_WORKERS": "1",
                "EX043_OPPONENT_VERSION": "Macondo-v0.13.9-SIMMING_BOT-Linux-CGP-M922"})
    for name in ("MACONDO_BOT_SEED", "MACONDO_BOT_DECISION_TIMEOUT_SEC",
                 "MITSAKE_MACONDO_HELPER_CPU_LIMIT_SEC"):
        env.pop(name, None)
    return cmd, env


def _kill_tree(proc: subprocess.Popen) -> None:
    try:
        parent = psutil.Process(proc.pid)
        children = parent.children(recursive=True)
        for child in children:
            try:
                child.kill()
            except psutil.Error:
                pass
        try:
            parent.kill()
        except psutil.Error:
            pass
    except psutil.Error:
        pass


def _validated_search_seats(seeds: list[int], by_seed: dict[int, list[dict]]) -> dict[int, int]:
    """Derive seats from turn telemetry, the panel's authoritative seat source."""
    seats_by_seed = {}
    for game_index, seed in enumerate(seeds):
        events = by_seed[seed]
        if not events:
            raise RuntimeError(f"M922 has no turn telemetry for seed {seed}")
        seats = {int(event.get("search_seat", -1)) for event in events}
        indices = {int(event.get("game_index", -1)) for event in events}
        expected_seat = game_index % 2
        if seats != {expected_seat} or indices != {game_index}:
            raise RuntimeError(f"M922 per-turn seat/index metadata mismatch for seed {seed}")
        seats_by_seed[seed] = expected_seat
    return seats_by_seed


def _integrity_only() -> dict:
    """Read collection metadata only. Never read game scores or outcomes."""
    panel = json.loads((OUT / "panel.json").read_text())
    if (panel.get("experiment_id") != "M-922-uniform-trajectory"
            or panel.get("seed") != SEEDS[0] or panel.get("games") != len(SEEDS)
            or panel.get("scheduled_games") != len(SEEDS)
            or panel.get("truncated_games") != 0
            or panel.get("lexicon", "").lower() != "nwl23"
            or panel.get("opponent_bot") != "macondo-simming"
            or panel.get("opponent_version") != "Macondo-v0.13.9-SIMMING_BOT-Linux-CGP-M922"
            or panel.get("agent_a") != "search" or panel.get("agent_b") != "macondo"):
        raise RuntimeError("M922 panel metadata failed the registered integrity checks")
    games = panel.get("games_detail", [])
    if len(games) != len(SEEDS):
        raise RuntimeError("M922 panel has the wrong game count")
    for index, (seed, game) in enumerate(zip(SEEDS, games, strict=True)):
        if (game.get("seed") != seed or game.get("truncated")
                or game.get("end_reason") == "turn_limit"
                or int(game.get("index", -1)) != index):
            raise RuntimeError(f"M922 game metadata failed integrity for seed {seed}")
    rows = [json.loads(line) for line in (OUT / "turns.jsonl").read_text().splitlines() if line]
    by_seed: dict[int, list[dict]] = {seed: [] for seed in SEEDS}
    for row in rows:
        seed = int(row["seed"])
        if seed not in by_seed:
            raise RuntimeError(f"unexpected M922 turn seed {seed}")
        by_seed[seed].append(row)
    search_seats = _validated_search_seats(SEEDS, by_seed)
    eligible = excluded = 0
    for seed, events in by_seed.items():
        events.sort(key=lambda row: int(row["turn_index"]))
        if not events or [int(e["turn_index"]) for e in events] != list(range(len(events))):
            raise RuntimeError(f"M922 turn sequence is missing/duplicated for seed {seed}")
        for index, event in enumerate(events):
            expected_agent = "search" if int(event.get("player", -1)) == search_seats[seed] else "macondo-simming"
            if event.get("agent_id") != expected_agent:
                raise RuntimeError(f"M922 actor sequence mismatch for seed {seed}")
            if event.get("agent_id") == "search":
                if "public_view_before" not in event or "move_before" not in event:
                    raise RuntimeError(f"M922 public view/move missing for seed {seed}")
                if event["public_view_before"].get("player") != event.get("player"):
                    raise RuntimeError(f"M922 public view seat mismatch for seed {seed}")
                view_data = event["public_view_before"]
                if sum(view_data["unseen"].values()) != (
                    int(view_data["opponent_rack_size"]) + int(view_data["bag_count"])
                ) or not _public_inventory_matches(view_data):
                    raise RuntimeError(f"M922 public view violates tile conservation for seed {seed}")
                if index + 1 < len(events):
                    following = events[index + 1]
                    if following.get("agent_id") != "macondo-simming" or "acting_rack_before" not in following:
                        raise RuntimeError(f"M922 Macondo rack label missing for seed {seed}")
                    view = view_data
                    rack = _rack_counter(str(following["acting_rack_before"]))
                    if (sum(rack.values()) != int(view["opponent_rack_size"])
                            or not _is_subset(rack, Counter(view["unseen"]))):
                        raise RuntimeError(f"M922 hidden rack label violates public inventory for seed {seed}")
                    eligible += 1
                else:
                    excluded += 1
            elif event.get("agent_id") == "macondo-simming":
                if "acting_rack_before" not in event:
                    raise RuntimeError(f"M922 Macondo rack telemetry missing for seed {seed}")
            else:
                raise RuntimeError(f"unknown M922 agent ID for seed {seed}")
    if eligible == 0:
        raise RuntimeError("M922 collection has no labeled public search states")
    return {"integrity_pass": True, "games": len(SEEDS), "turn_rows": len(rows),
            "labeled_public_states": eligible, "terminal_unlabeled_states": excluded}


def collect() -> None:
    check_freeze()
    reservation = json.loads(RESERVATION.read_text())
    if reservation.get("status") != "RESERVED_NOT_INVOKED":
        raise RuntimeError("M922 seed reservation is not available")
    if (OUT / "panel.json").exists() or (OUT / "turns.jsonl").exists():
        raise RuntimeError("M922 refuses existing panel outputs")
    OUT.mkdir(parents=True, exist_ok=True)
    cmd, env = collect_command()
    (OUT / "command.json").write_text(json.dumps({"argv": cmd, "seeds": SEEDS,
        "cwd": str(PACKAGE), "source_freeze_sha256": sha(FREEZE)}, indent=2) + "\n")
    reservation.update({"status": "IN_PROGRESS", "invoked_seeds": SEEDS,
                        "started_at_utc": utc_now(), "stop_reason": None})
    RESERVATION.write_text(json.dumps(reservation, indent=2) + "\n")
    started = time.monotonic()
    timed_out = False
    with (OUT / "stdout.log").open("w") as stdout, (OUT / "stderr.log").open("w") as stderr:
        proc = subprocess.Popen(cmd, cwd=PACKAGE, env=env, stdout=stdout, stderr=stderr,
                                start_new_session=True)
        while proc.poll() is None:
            if time.monotonic() - started > COLLECTION_LIMIT_SECONDS:
                timed_out = True
                _kill_tree(proc)
                break
            time.sleep(0.25)
        return_code = proc.wait()
    process_record = {"return_code": return_code, "timed_out": timed_out,
                      "elapsed_seconds": time.monotonic() - started,
                      "wall_limit_seconds": COLLECTION_LIMIT_SECONDS}
    (OUT / "process_record.json").write_text(json.dumps(process_record, indent=2) + "\n")
    try:
        if return_code != 0 or timed_out:
            raise RuntimeError("M922 collection process failed or hit its wall limit")
        integrity = _integrity_only()
    except Exception as exc:
        reservation.update({"status": "RETIRED_NO_ANALYSIS", "closed_at_utc": utc_now(),
                            "stop_reason": f"integrity/runtime failure: {exc}",
                            "outcome_analysis_performed": False})
        RESERVATION.write_text(json.dumps(reservation, indent=2) + "\n")
        (OUT / "integrity_stop.json").write_text(json.dumps(
            {"integrity_pass": False, "reason": str(exc), "process_record": process_record}, indent=2) + "\n")
        raise
    (OUT / "integrity.json").write_text(json.dumps(integrity, indent=2) + "\n")
    reservation.update({"status": "COMPLETE_UNANALYZED", "closed_at_utc": utc_now(),
                        "stop_reason": "all 20 games passed integrity",
                        "outcome_analysis_performed": False,
                        "uninvoked_seeds_retired": []})
    RESERVATION.write_text(json.dumps(reservation, indent=2) + "\n")


def _rack_counter(rack: str) -> Counter[str]:
    return Counter("?" if char == "?" else char.upper() if char.islower() else char for char in rack)


def _is_subset(need: Counter[str], pool: Counter[str]) -> bool:
    return all(amount <= pool[token] for token, amount in need.items())


def _public_inventory_matches(view_data: dict) -> bool:
    from scrabble_engine.tiles import DISTRIBUTION

    remaining = Counter(DISTRIBUTION)
    for row in view_data["board"]:
        for token in row:
            if token is not None:
                physical = "?" if str(token).islower() else str(token).upper()
                remaining[physical] -= 1
    for token in view_data["rack"]:
        physical = "?" if token == "?" else str(token).upper()
        remaining[physical] -= 1
    for token, count in view_data["unseen"].items():
        remaining[str(token)] -= int(count)
    return all(count == 0 for count in remaining.values())


def _uniform_presence(view, token: str) -> float:
    total = sum(view.unseen.values())
    rack = view.opponent_rack_size
    count = int(view.unseen.get(token, 0))
    if rack == 0 or count == 0:
        return 0.0
    if total - count < rack:
        return 1.0
    return 1.0 - math.comb(total - count, rack) / math.comb(total, rack)


def _posterior_presence(posterior, token: str) -> float:
    total = math.fsum(max(0.0, float(weight)) for _, weight in posterior.particles)
    if total <= 0:
        return 0.0
    mass = math.fsum(max(0.0, float(weight)) for rack, weight in posterior.particles if token in rack)
    return min(1.0, max(0.0, mass / total))


def _brier(probabilities: list[float], rack: Counter[str]) -> float:
    outcomes = [int(rack[token] > 0) for token in ["?", *"ABCDEFGHIJKLMNOPQRSTUVWXYZ"]]
    return math.fsum((p - y) ** 2 for p, y in zip(probabilities, outcomes, strict=True)) / len(outcomes)


def _posterior(view, previous_view, previous_move, seed: int):
    from scrabble_engine.opponent_belief import (
        phase_conditioned_action_temperature,
        update_rack_posterior,
    )

    temperature = phase_conditioned_action_temperature(previous_view, previous_move, view)
    return update_rack_posterior(
        previous_view, previous_move, view, rng=random.Random(seed),
        particle_budget=PARTICLES, temperature=temperature,
        normalized_softmax=True, batch_normalized_softmax=True,
        max_inference_seconds=INFERENCE_LIMIT_SECONDS,
        inference_batch_size=64, deadline_aware_batch=True,
    )


def _posterior_seed(master_seed: str, game_seed: int, turn_index: int, *, value: bool = False,
                    scenario_index: int = 0) -> int:
    label = "M922|value|" if value else "M922|"
    material = f"{label}{master_seed}|{game_seed}|{turn_index}"
    if value:
        material += f"|{scenario_index}"
    return int.from_bytes(hashlib.sha256(material.encode("ascii")).digest()[:8], "big")


def _game_observations(lexicon) -> list[dict]:
    from scrabble_engine.m692_public_data import deserialize_move, deserialize_view

    master = MASTER_SEED.read_text().strip()
    rows = [json.loads(line) for line in (OUT / "turns.jsonl").read_text().splitlines() if line]
    by_seed: dict[int, list[dict]] = {seed: [] for seed in SEEDS}
    for row in rows:
        by_seed[int(row["seed"])].append(row)
    output: list[dict] = []
    for game_seed, events in by_seed.items():
        events.sort(key=lambda row: int(row["turn_index"]))
        search_events = [e for e in events if e.get("agent_id") == "search"]
        previous_event = None
        eligible_order = 0
        for search_decision_index, event in enumerate(search_events):
            turn_index = int(event["turn_index"])
            next_event = events[turn_index + 1] if turn_index + 1 < len(events) else None
            view = deserialize_view(event["public_view_before"], lexicon)
            true_rack = (
                _rack_counter(str(next_event["acting_rack_before"]))
                if next_event is not None else None
            )
            prior_view = previous_move = None
            if previous_event is not None:
                prior_view = deserialize_view(previous_event["public_view_before"], lexicon)
                move_data = previous_event.get("move_before", {})
                if move_data.get("kind") == "play" and move_data.get("placements"):
                    previous_move = deserialize_move({
                        "kind": "play", "placements": move_data["placements"]
                    })
            eligible = (true_rack is not None and previous_move is not None
                        and prior_view is not None)
            record = {"seed": game_seed, "turn_index": turn_index,
                      "search_decision_index": search_decision_index,
                      "view": view, "true_rack": true_rack,
                      "previous_view": prior_view, "previous_move": previous_move,
                      "eligible": eligible, "eligible_order": eligible_order if eligible else None}
            posterior_seed = _posterior_seed(master, game_seed, turn_index)
            started = time.perf_counter()
            posterior = _posterior(view, prior_view, previous_move, posterior_seed)
            elapsed = time.perf_counter() - started
            record.update({"posterior_updated": bool(posterior.updated),
                           "posterior_fallback_reason": posterior.fallback_reason,
                           "posterior_particles": int(posterior.particle_count),
                           "posterior_ess": float(posterior.effective_sample_size),
                           "posterior_elapsed_seconds": elapsed,
                           "posterior_seconds_reported": float(posterior.sampling_seconds)})
            if eligible:
                probs = [(_posterior_presence(posterior, token) if posterior.updated
                          else _uniform_presence(view, token))
                         for token in ["?", *"ABCDEFGHIJKLMNOPQRSTUVWXYZ"]]
                uniform = [_uniform_presence(view, token) for token in ["?", *"ABCDEFGHIJKLMNOPQRSTUVWXYZ"]]
                exact_mass = 0.0
                map_rack_hit = None
                if posterior.updated:
                    rack_weights: Counter[tuple[str, ...]] = Counter()
                    for rack, weight in posterior.particles:
                        rack_weights[tuple(sorted(rack))] += max(0.0, float(weight))
                    total_weight = max(1e-300, math.fsum(rack_weights.values()))
                    exact_mass = rack_weights.get(tuple(sorted(
                        token for token, count in true_rack.items() for _ in range(count)
                    )), 0.0) / total_weight
                    if rack_weights:
                        map_rack = max(rack_weights, key=lambda rack: (rack_weights[rack], rack))
                        map_rack_hit = Counter(map_rack) == true_rack
                unseen_total = sum(view.unseen.values())
                exact_prior_numerator = math.prod(
                    math.comb(int(view.unseen.get(token, 0)), count)
                    for token, count in true_rack.items()
                ) if _is_subset(true_rack, Counter(view.unseen)) else 0
                exact_prior = exact_prior_numerator / math.comb(unseen_total, view.opponent_rack_size)
                if not posterior.updated:
                    exact_mass = exact_prior
                record.update({"posterior_brier": _brier(probs, true_rack),
                               "uniform_brier": _brier(uniform, true_rack),
                               "posterior_probabilities": probs,
                               "posterior_exact_rack_probability": exact_mass,
                               "posterior_map_rack_hit": map_rack_hit,
                               "uniform_exact_rack_probability": exact_prior,
                               "decision_value_eligible": eligible_order < 4})
                eligible_order += 1
            output.append(record)
            previous_event = event
    return output


def _t_interval(values: list[float], confidence: float = 0.95) -> dict:
    from scipy.stats import t

    n = len(values)
    if n < 2:
        return {"n_games": n, "mean": float(values[0]) if values else None,
                "lower_95": None, "upper_95": None}
    mean = math.fsum(values) / n
    se = float(__import__("statistics").stdev(values)) / math.sqrt(n)
    critical = float(t.ppf((1.0 + confidence) / 2.0, n - 1))
    return {"n_games": n, "mean": mean, "lower_95": mean - critical * se,
            "upper_95": mean + critical * se}


def _one_sided_lower(values: list[float], confidence: float = 0.95) -> float | None:
    from scipy.stats import t

    if len(values) < 2:
        return None
    mean = math.fsum(values) / len(values)
    se = float(__import__("statistics").stdev(values)) / math.sqrt(len(values))
    return mean - float(t.ppf(confidence, len(values) - 1)) * se


def _search_choice(view, previous_view, previous_move, *, model: str, game_seed: int,
                   decision_index: int):
    from scrabble_engine.agents import SearchAgent

    agent = SearchAgent(seed=game_seed, candidates=12, trials=8, rollout_depth=2,
                        rollout_depth_ms_cap=6000.0, exact_endgame_tile_threshold=6,
                        opponent_rack_model=model, candidate_pool="equity_score_union",
                        depth2_objective="spread", search_depth2_allocator="uniform")
    agent._belief_previous_view = previous_view
    agent._belief_previous_move = previous_move
    agent.decision_index = int(decision_index)
    started = time.perf_counter()
    move = agent.choose(view)
    elapsed = time.perf_counter() - started
    return move, elapsed, agent


def _decision_bridge(records: list[dict], lexicon) -> list[dict]:
    from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value

    master = MASTER_SEED.read_text().strip()
    games: dict[int, list[float]] = {}
    output = []
    started_all = time.monotonic()
    for record in records:
        if not record.get("decision_value_eligible"):
            continue
        if time.monotonic() - started_all > VALUE_LIMIT_SECONDS:
            raise RuntimeError("M922 decision-value stage exceeded its one-hour cap")
        view = record["view"]
        previous_view = record["previous_view"]
        previous_move = record["previous_move"]
        seed = int(record["seed"])
        turn = int(record["turn_index"])
        decision_index = int(record["search_decision_index"])
        uniform_move, uniform_wall, _ = _search_choice(
            view, previous_view, previous_move, model="uniform", game_seed=seed,
            decision_index=decision_index,
        )
        posterior_move, posterior_wall, posterior_agent = _search_choice(
            view, previous_view, previous_move,
            model="observed_play_softmax_phase_budgeted_posterior",
            game_seed=seed, decision_index=decision_index,
        )
        actual_rack = ["?" if token == "?" else token for token, count in record["true_rack"].items()
                       for _ in range(count)]
        values: dict[str, list[float]] = {"uniform": [], "posterior": []}
        for scenario in range(32):
            value_seed = _posterior_seed(master, seed, turn, value=True, scenario_index=scenario)
            values["uniform"].append(native_diagnostic_depth2_trial_value(
                view, uniform_move, actual_rack, seed=value_seed,
                transition="legacy", reply_model="equity_softmax_all",
                consecutive_zeros=view.consecutive_zeros,
            ))
            values["posterior"].append(native_diagnostic_depth2_trial_value(
                view, posterior_move, actual_rack, seed=value_seed,
                transition="legacy", reply_model="equity_softmax_all",
                consecutive_zeros=view.consecutive_zeros,
            ))
        delta = math.fsum(p - u for p, u in zip(values["posterior"], values["uniform"], strict=True)) / 32
        row = {"seed": seed, "turn_index": turn,
               "uniform_move": repr(uniform_move.placement_key()),
               "posterior_move": repr(posterior_move.placement_key()),
               "uniform_search_wall_seconds": uniform_wall,
               "posterior_search_wall_seconds": posterior_wall,
               "posterior_updated": bool(getattr(posterior_agent._current_rack_posterior, "updated", False)),
               "uniform_values": values["uniform"], "posterior_values": values["posterior"],
               "posterior_minus_uniform_value": delta}
        output.append(row)
        games.setdefault(seed, []).append(delta)
    if len(output) == 0:
        raise RuntimeError("M922 decision-value bridge selected no positions")
    per_game = {seed: math.fsum(vals) / len(vals) for seed, vals in games.items()}
    return [{"rows": output, "per_game_mean": per_game,
             "two_sided_95": _t_interval(list(per_game.values())),
             "one_sided_95_lower": _one_sided_lower(list(per_game.values()))}]


def analyze() -> None:
    reservation = json.loads(RESERVATION.read_text())
    if (reservation.get("status") != "COMPLETE_UNANALYZED"
            or reservation.get("invoked_seeds") != SEEDS):
        raise RuntimeError("M922 may be analyzed only after all reserved games close")
    integrity = json.loads((OUT / "integrity.json").read_text())
    if not integrity.get("integrity_pass") or integrity.get("games") != len(SEEDS):
        raise RuntimeError("M922 integrity record does not authorize analysis")
    if (OUT / "analysis.json").exists():
        raise RuntimeError("M922 analysis is one-shot; output already exists")
    reservation.update({"status": "ANALYSIS_IN_PROGRESS", "analysis_started_at_utc": utc_now()})
    RESERVATION.write_text(json.dumps(reservation, indent=2) + "\n")
    from scrabble_engine.lexicon import get_cached_lexicon

    lexicon = get_cached_lexicon(str(LEXICON))
    started = time.monotonic()
    records = _game_observations(lexicon)
    eligible = [r for r in records if r.get("eligible")]
    by_game: dict[int, list[dict]] = {seed: [] for seed in SEEDS}
    all_by_game: dict[int, list[dict]] = {seed: [] for seed in SEEDS}
    for record in eligible:
        by_game[int(record["seed"])].append(record)
    for record in records:
        all_by_game[int(record["seed"])].append(record)
    game_differences = []
    state_count = 0
    inference_seconds_per_game = []
    update_count = 0
    fallback_count = 0
    all_probs, all_outcomes = [], []
    for seed in SEEDS:
        game_rows = by_game[seed]
        if not game_rows:
            raise RuntimeError(f"M922 has no eligible observations for seed {seed}")
        differences = [r["uniform_brier"] - r["posterior_brier"] for r in game_rows]
        game_differences.append(math.fsum(differences) / len(differences))
        state_count += len(game_rows)
        all_game_rows = all_by_game[seed]
        inference_seconds_per_game.append(math.fsum(r["posterior_elapsed_seconds"] for r in all_game_rows))
        update_count += sum(bool(r["posterior_updated"]) for r in all_game_rows)
        fallback_count += sum(not bool(r["posterior_updated"]) for r in all_game_rows)
        for record in game_rows:
            all_probs.extend(record["posterior_probabilities"])
            rack = record["true_rack"]
            all_outcomes.extend(int(rack[token] > 0) for token in ["?", *"ABCDEFGHIJKLMNOPQRSTUVWXYZ"])
    all_elapsed = [r["posterior_elapsed_seconds"] for r in records]
    sorted_elapsed = sorted(all_elapsed)
    ess_values = [float(r["posterior_ess"]) for r in records if r["posterior_updated"]]
    sorted_ess = sorted(ess_values)
    reliability = []
    for bin_index in range(10):
        members = [(p, y) for p, y in zip(all_probs, all_outcomes, strict=True)
                   if min(9, int(p * 10)) == bin_index]
        reliability.append({"bin": bin_index, "count": len(members),
                            "mean_predicted": math.fsum(p for p, _ in members) / len(members) if members else None,
                            "observed_frequency": math.fsum(y for _, y in members) / len(members) if members else None})
    phase_scores = {}
    for phase_name, predicate in (("bag_ge_10", lambda r: r["view"].bag_count >= 10),
                                  ("bag_lt_10", lambda r: r["view"].bag_count < 10)):
        phase_rows = [r for r in eligible if predicate(r)]
        phase_scores[phase_name] = {
            "eligible_states": len(phase_rows),
            "posterior_brier_mean": math.fsum(r["posterior_brier"] for r in phase_rows) / len(phase_rows) if phase_rows else None,
            "uniform_brier_mean": math.fsum(r["uniform_brier"] for r in phase_rows) / len(phase_rows) if phase_rows else None,
        }
    brier = {"paired_uniform_minus_posterior": _t_interval(game_differences),
             "one_sided_95_lower": _one_sided_lower(game_differences),
             "eligible_states": state_count,
             "eligible_games": sum(bool(by_game[seed]) for seed in SEEDS),
             "posterior_updates": update_count, "posterior_fallbacks": fallback_count,
             "fallback_rate": fallback_count / max(1, update_count + fallback_count),
             "inference_seconds_per_game_mean": math.fsum(inference_seconds_per_game) / len(SEEDS),
             "inference_seconds_per_game_p95": sorted(inference_seconds_per_game)[math.ceil(0.95 * len(SEEDS)) - 1],
             "posterior_brier_mean": math.fsum(r["posterior_brier"] for r in eligible) / max(1, len(eligible)),
             "uniform_brier_mean": math.fsum(r["uniform_brier"] for r in eligible) / max(1, len(eligible)),
             "posterior_map_rack_accuracy": math.fsum(
                 bool(r["posterior_map_rack_hit"]) for r in eligible
                 if r["posterior_map_rack_hit"] is not None
             ) / max(1, sum(r["posterior_map_rack_hit"] is not None for r in eligible)),
             "posterior_map_rack_scored_states": sum(
                 r["posterior_map_rack_hit"] is not None for r in eligible
             ),
             "posterior_exact_rack_probability_mean": math.fsum(
                 r["posterior_exact_rack_probability"] for r in eligible
             ) / max(1, len(eligible)),
             "uniform_exact_rack_probability_mean": math.fsum(
                 r["uniform_exact_rack_probability"] for r in eligible
             ) / max(1, len(eligible)),
             "inference_seconds_per_update_mean": math.fsum(all_elapsed) / max(1, len(all_elapsed)),
             "inference_seconds_per_update_median": sorted_elapsed[len(sorted_elapsed) // 2] if sorted_elapsed else None,
             "inference_seconds_per_update_p95": sorted_elapsed[math.ceil(0.95 * len(sorted_elapsed)) - 1] if sorted_elapsed else None,
             "posterior_ess_mean": math.fsum(ess_values) / max(1, len(ess_values)),
             "posterior_ess_median": sorted_ess[len(sorted_ess) // 2] if sorted_ess else None,
             "tile_presence_reliability_10_bins": reliability,
             "brier_by_bag_phase": phase_scores}
    bridge = _decision_bridge(records, lexicon)
    elapsed = time.monotonic() - started
    report = {"experiment_id": "M-922", "classification": "predictive and decision-value diagnostic only",
              "preregistration_sha256": sha(PREREG), "source_freeze_sha256": sha(FREEZE),
              "prediction": brier, "decision_value_bridge": bridge[0],
              "decision_value_elapsed_seconds": elapsed,
              "promotion_authorized": False}
    # Keep public inputs and revealed labels in the local raw file; the scored summary is separately readable.
    from scrabble_engine.m692_public_data import serialize_view
    raw_records = []
    for r in records:
        row = {"seed": r["seed"], "turn_index": r["turn_index"],
               "search_decision_index": r["search_decision_index"],
               "view": serialize_view(r["view"]),
               "true_rack_counts": dict(r["true_rack"]) if r["true_rack"] is not None else None,
               "eligible": r["eligible"], "eligible_order": r["eligible_order"]}
        row.update({k: r[k] for k in (
            "posterior_updated", "posterior_fallback_reason", "posterior_particles",
            "posterior_ess", "posterior_elapsed_seconds", "posterior_seconds_reported")})
        if r["eligible"]:
            row.update({k: r[k] for k in (
                "posterior_brier", "uniform_brier", "posterior_probabilities",
                "posterior_exact_rack_probability", "uniform_exact_rack_probability",
                "posterior_map_rack_hit",
                "decision_value_eligible")})
        raw_records.append(row)
    (OUT / "diagnostics.json").write_text(json.dumps(raw_records, indent=2) + "\n")
    (OUT / "analysis.json").write_text(json.dumps(report, indent=2) + "\n")
    reservation.update({"status": "COMPLETE_ANALYZED", "outcome_analysis_performed": True,
                        "analysis_report": "M-922/analysis.json", "analyzed_at_utc": utc_now(),
                        "promotion_authorized": False})
    RESERVATION.write_text(json.dumps(reservation, indent=2) + "\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--freeze", action="store_true")
    modes.add_argument("--preflight", action="store_true")
    modes.add_argument("--collect", action="store_true")
    modes.add_argument("--analyze", action="store_true")
    args = parser.parse_args(argv)
    os.environ["SCRABBLE_ENGINE"] = "rust"
    os.environ["MITSAKE_NWL23_KLV2_PATH"] = str(KLV2)
    try:
        if args.freeze:
            freeze()
        elif args.preflight:
            result = preflight()
            PREFLIGHT.write_text(json.dumps(result, indent=2) + "\n")
            print(json.dumps(result, indent=2))
        elif args.collect:
            collect()
        elif args.analyze:
            analyze()
    except Exception as exc:
        if args.analyze:
            try:
                reservation = json.loads(RESERVATION.read_text())
                if reservation.get("status") == "ANALYSIS_IN_PROGRESS":
                    reservation.update({"status": "ANALYSIS_FAILED_NO_RETRY",
                                        "analysis_failure": str(exc),
                                        "analysis_failed_at_utc": utc_now()})
                    RESERVATION.write_text(json.dumps(reservation, indent=2) + "\n")
            except Exception:
                pass
        print(f"M922 failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
