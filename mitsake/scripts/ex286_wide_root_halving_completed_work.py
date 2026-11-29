"""EX-286: adaptive allocation over wider root support.

No full games are played during evaluation. Ten reserved seeds generate paired
early/late root states; both Mitsake arms and one pinned Macondo move are then
evaluated from each frozen state.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import platform
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
os.environ["SCRABBLE_ENGINE"] = "rust"

import scrabble_native
from scrabble_engine.agents import GreedyAgent, SearchAgent, rust_engine_enabled
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_cgp import game_to_cgp
from scrabble_engine.macondo_client import macondo_bot_play
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.native_bridge import _ensure_trie, native_rank_search_candidates
from scrabble_engine.tiles import make_bag

VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault"
OUT = VAULT / "experiments" / "EX-286_data"
PREREG = VAULT / "experiments" / "EX-286_wide_root_halving_completed_work_preregistration.md"
SEED_LEDGER = ROOT / "docs" / "plan" / "benchmark-seeds.md"
POSITIONS = OUT / "positions.json"
ROOT_COUNTS = OUT / "root_counts.json"
FREEZE = OUT / "source_freeze.json"
PROGRESS = OUT / "progress.jsonl"
MACONDO_TRACE = OUT / "macondo_trace.jsonl"
RESULTS = OUT / "results.json"
MANIFEST = OUT / "artifact_manifest.json"
FIXTURE = OUT / "tier1_fixture.json"
SEEDS = tuple(range(2860101, 2860111))
TARGET_STATES = 20
MIN_STATES = 20
MIN_GAME_CLUSTERS = 10
MIN_PER_STRATUM = 8
CAPTURE_CAP_SECONDS = 240.0
PARENT_CAP_SECONDS = 1200.0
DECISION_CAP_MS = 6000.0
TREATMENT_DECISION_CAP_MS = 12000.0
MACONDO_DECISION_SECONDS = 15.0
MACONDO_OUTER_SECONDS = 20.0
EXPECTED_CPU_RATIO = (0.95, 1.05)
ROOT_WORK_RATIO = (0.95, 1.05)
CONTROL_WIDTH = 12
CONTROL_TRIALS = 16
TREATMENT_WIDTH = 24
TREATMENT_TRIALS = 8
LEXICON = "NWL23"
HELPER = ROOT / ".tools" / "macondo-cgp-bot-v0.13.9-context-bound.exe"
MACONDO_DATA = ROOT / ".tools" / "macondo-v0.13.9"
MACONDO_KWG = MACONDO_DATA / "data" / "lexica" / "gaddag" / "NWL23.kwg"
MACONDO_KLV = MACONDO_DATA / "data" / "lexica" / "gaddag" / "NWL23.klv2"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_once(path: Path, value: object) -> None:
    if path.exists():
        raise RuntimeError(f"refusing to overwrite EX-286 artifact: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temp.replace(path)


def append_progress(row: dict[str, object]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with PROGRESS.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
        stream.flush()
        os.fsync(stream.fileno())


def canonical(move) -> dict[str, object]:
    return {
        "kind": move.kind,
        "placements": [
            [p.row, p.col, p.letter, bool(p.is_blank)] for p in move.placements
        ],
        "exchange": list(move.exchange),
    }


def capture_positions(lexicon, deadline: float) -> tuple[list[dict], dict]:
    started = time.monotonic()
    greedy = GreedyAgent()
    positions: list[dict] = []
    attempts: list[dict] = []
    for seed in SEEDS:
        if time.monotonic() >= deadline or time.monotonic() - started >= CAPTURE_CAP_SECONDS:
            break
        game = Game.new(lexicon, seed=seed)
        captured = {"early": False, "late": False}
        turns_seen = 0
        for turn in range(160):
            if game.over or time.monotonic() >= deadline:
                break
            turns_seen = turn + 1
            bag_count = len(game.bag)
            opponent_rack_size = len(game.racks[1 - game.turn])
            unseen = bag_count + opponent_rack_size
            phase = None
            if not captured["early"] and 20 <= bag_count <= 45:
                phase = "early"
            elif (
                not captured["late"]
                and 2 <= bag_count <= 14
                and unseen > 8
            ):
                phase = "late"
            if phase is not None:
                state = game.to_dict()
                legal_count = len(
                    native_rank_search_candidates(
                        game.public_view(game.turn),
                        candidates=CONTROL_WIDTH,
                        candidate_pool="equity_score_union",
                    )
                )
                positions.append(
                    {
                        "seed": seed,
                        "turn_index": turn,
                        "stratum": phase,
                        "state": state,
                        "descriptor": {
                            "bag_count": bag_count,
                            "opponent_rack_size": opponent_rack_size,
                            "unseen_count": unseen,
                            "rack_sizes": [len(rack) for rack in game.racks],
                            "board_tiles": game.board.tile_count(),
                            "requested12_root_count": legal_count,
                        },
                    }
                )
                captured[phase] = True
                append_progress(
                    {
                        "event": "position_captured",
                        "seed": seed,
                        "turn_index": turn,
                        "stratum": phase,
                        "count": len(positions),
                    }
                )
                print(
                    json.dumps(
                        {"capture_seed": seed, "stratum": phase, "states": len(positions)},
                        sort_keys=True,
                    ),
                    flush=True,
                )
                if captured["early"] and captured["late"]:
                    break
            move = greedy.choose(game.public_view(game.turn))
            game.apply(move)
            game.assert_tile_invariant()
        attempts.append(
            {"seed": seed, "captured": captured, "turns_seen": turns_seen, "game_over": game.over}
        )
    counts = {
        "states": len(positions),
        "game_clusters": len({row["seed"] for row in positions}),
        "by_stratum": {
            name: sum(row["stratum"] == name for row in positions)
            for name in ("early", "late")
        },
    }
    gate = (
        counts["states"] >= MIN_STATES
        and counts["game_clusters"] >= MIN_GAME_CLUSTERS
        and all(counts["by_stratum"][name] >= MIN_PER_STRATUM for name in ("early", "late"))
    )
    return positions, {
        "elapsed_seconds": time.monotonic() - started,
        "attempted_seeds": [row["seed"] for row in attempts],
        "attempts": attempts,
        "target_states": TARGET_STATES,
        "capture_cap_seconds": CAPTURE_CAP_SECONDS,
        "counts": counts,
        "eligibility_pass": gate,
    }


def count_roots(positions, lexicon) -> tuple[list[dict[str, object]], dict[str, object]]:
    counted = []
    for item in positions:
        game = Game.from_dict(copy.deepcopy(item["state"]), lexicon)
        view = game.public_view(game.turn)
        root12 = native_rank_search_candidates(
            view, candidates=CONTROL_WIDTH, candidate_pool="equity_score_union"
        )
        root24 = native_rank_search_candidates(
            view, candidates=TREATMENT_WIDTH, candidate_pool="equity_score_union"
        )
        if not root12 or not root24:
            raise RuntimeError(f"empty candidate set for seed {item['seed']} stratum {item['stratum']}")
        counted.append(
            {
                "seed": item["seed"],
                "turn_index": item["turn_index"],
                "stratum": item["stratum"],
                "root_count_12": len(root12),
                "root_count_24": len(root24),
                "root12_ids": [canonical(move) for move in root12],
                "root24_ids": [canonical(move) for move in root24],
            }
        )
    control_work = sum(row["root_count_12"] * CONTROL_TRIALS for row in counted)
    treatment_work = sum(row["root_count_24"] * TREATMENT_TRIALS for row in counted)
    ratio = treatment_work / control_work if control_work else float("inf")
    return counted, {
        "control_expected_root_trials": control_work,
        "treatment_expected_root_trials": treatment_work,
        "treatment_control_ratio": ratio,
        "gate_interval": list(ROOT_WORK_RATIO),
        "gate_pass": ROOT_WORK_RATIO[0] <= ratio <= ROOT_WORK_RATIO[1],
    }


def run_tier1_fixture(lexicon) -> dict[str, object]:
    bag = make_bag()

    def take(rack: str):
        tiles = []
        for letter in rack:
            index = next(
                index
                for index, tile in enumerate(bag)
                if tile.token() == letter and not tile.is_blank
            )
            tiles.append(bag.pop(index))
        return tiles

    game = Game(lexicon, seed=0)
    game.racks = [take("AEINRST"), take("AEIOPRS")]
    game.bag = bag
    game.turn = 0
    game.assert_tile_invariant()
    opening = GreedyAgent().choose(game.public_view(0))
    game.apply(opening)
    game.assert_tile_invariant()
    state = game.to_dict()
    view = game.public_view(game.turn)
    support12 = native_rank_search_candidates(
        view, candidates=CONTROL_WIDTH, candidate_pool="equity_score_union"
    )
    support24 = native_rank_search_candidates(
        view, candidates=TREATMENT_WIDTH, candidate_pool="equity_score_union"
    )
    if not support12 or len(support24) <= TREATMENT_WIDTH or len(support24) > 48:
        raise RuntimeError(
            f"fixture failed to expose a wide union: roots12={len(support12)} roots24={len(support24)}"
        )
    agent = SearchAgent(
        seed=28600001,
        candidates=TREATMENT_WIDTH,
        trials=TREATMENT_TRIALS,
        rollout_depth=2,
        rollout_depth_ms_cap=DECISION_CAP_MS,
        exact_endgame_tile_threshold=6,
        candidate_pool="equity_score_union",
        search_depth2_allocator="wide_paired_sequential_halving",
        search_parallel_rollouts=False,
    )
    started_wall = time.perf_counter()
    started_cpu = time.process_time()
    move = agent.choose(view)
    wall_seconds = time.perf_counter() - started_wall
    cpu_seconds = time.process_time() - started_cpu
    if move is None or agent.last_stats is None:
        raise RuntimeError("wide allocator fixture returned no move or telemetry")
    witness = Game.from_dict(copy.deepcopy(state), lexicon)
    witness.apply(move)
    witness.assert_tile_invariant()
    stats = agent.last_stats
    root_ids = list(stats.depth2_candidate_root_ids)
    visits = list(stats.depth2_candidate_visits)
    expected_slots = len(support24) * TREATMENT_TRIALS
    attempted_slots = int(stats.depth2_trials_full) + int(stats.depth2_trials_fallback_depth1)
    if len(root_ids) != len(support24) or len(set(root_ids)) != len(root_ids):
        raise RuntimeError("fixture treatment did not retain/report the full unique root union")
    if len(visits) != len(support24) or sum(visits) > expected_slots:
        raise RuntimeError("fixture treatment visit vector does not match root support/budget")
    if attempted_slots > expected_slots:
        raise RuntimeError("fixture treatment exceeded its expected root-trial budget")
    if not stats.depth2_cap_hit and (sum(visits) != expected_slots or attempted_slots != expected_slots):
        raise RuntimeError("uncapped fixture treatment did not consume its exact root-trial budget")
    return {
        "experiment": "EX-286",
        "fixture_kind": "deterministic synthetic opening after one legal Greedy move; not a cohort position",
        "fixture_seed": 0,
        "search_seed": 28600001,
        "root_count_12": len(support12),
        "root_count_24": len(support24),
        "expected_treatment_root_trial_slots": expected_slots,
        "reported_root_ids": len(root_ids),
        "reported_visit_slots": sum(visits),
        "attempted_depth2_or_fallback_slots": attempted_slots,
        "cap_hit": bool(stats.depth2_cap_hit),
        "wall_seconds": wall_seconds,
        "process_cpu_seconds": cpu_seconds,
        "action": canonical(move),
        "legal_and_invariant": True,
        "stats": stats.to_dict(),
    }


def source_freeze(positions_path: Path, root_counts_path: Path) -> dict:
    paths = [
        PREREG,
        SEED_LEDGER,
        Path(__file__).resolve(),
        ROOT / "mitsake" / "scrabble_engine" / "agents.py",
        ROOT / "mitsake" / "scrabble_engine" / "game.py",
        ROOT / "mitsake" / "scrabble_engine" / "lexicon.py",
        ROOT / "mitsake" / "scrabble_engine" / "moves.py",
        ROOT / "mitsake" / "scrabble_engine" / "native_bridge.py",
        ROOT / "mitsake" / "scrabble_engine" / "macondo_cgp.py",
        ROOT / "mitsake" / "scrabble_engine" / "macondo_client.py",
        ROOT / "mitsake" / "scrabble_engine" / "macondo_move.py",
        ROOT / "mitsake" / "scrabble_engine" / "search_stats.py",
        ROOT / "mitsake" / "scrabble_native" / "src" / "search.rs",
        ROOT / "mitsake" / "scrabble_native" / "src" / "lib.rs",
        ROOT / "mitsake" / "scrabble_native" / "src" / "endgame.rs",
        FIXTURE,
        Path(scrabble_native.__file__).resolve(),
        Path(default_lexicon_path()).resolve(),
        HELPER,
        MACONDO_KWG,
        MACONDO_KLV,
        positions_path,
        root_counts_path,
    ]
    entries = []
    for path in paths:
        if not path.is_file():
            raise RuntimeError(f"frozen input missing: {path}")
        try:
            label = str(path.relative_to(ROOT))
        except ValueError:
            label = str(path)
        entries.append(
            {"path": label, "bytes": path.stat().st_size, "sha256": sha256_file(path)}
        )
    return {
        "experiment": "EX-286",
        "frozen_before_outcome_evaluation": True,
        "files": entries,
        "runtime": {
            "python_version": sys.version,
            "python_executable": str(Path(sys.executable).resolve()),
            "platform": platform.platform(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "logical_cpu_count": os.cpu_count(),
            "argv": list(sys.argv),
            "environment": {
                "SCRABBLE_ENGINE": os.environ.get("SCRABBLE_ENGINE"),
                "MACONDO_BOT_SIM_THREADS": "1",
                "MACONDO_BOT_DECISION_TIMEOUT_SEC": str(MACONDO_DECISION_SECONDS),
            },
        },
        "seeds": list(SEEDS),
        "arms": {
            "control": {
                "candidates": CONTROL_WIDTH,
                "trials": CONTROL_TRIALS,
                "allocator": "uniform",
                "decision_cap_ms": DECISION_CAP_MS,
            },
            "treatment": {
                "candidates": TREATMENT_WIDTH,
                "trials": TREATMENT_TRIALS,
                "allocator": "wide_paired_sequential_halving",
                "decision_cap_ms": TREATMENT_DECISION_CAP_MS,
            },
        },
        "control_decision_cap_ms": DECISION_CAP_MS,
        "treatment_decision_cap_ms": TREATMENT_DECISION_CAP_MS,
        "macondo_sim_threads": 1,
    }


def run_arm(
    state: dict,
    lexicon,
    *,
    seed: int,
    candidates: int,
    trials: int,
    allocator: str = "uniform",
    cap_ms: float = DECISION_CAP_MS,
) -> dict:
    game = Game.from_dict(copy.deepcopy(state), lexicon)
    view = game.public_view(game.turn)
    agent = SearchAgent(
        seed=seed,
        candidates=candidates,
        trials=trials,
        rollout_depth=2,
        rollout_depth_ms_cap=cap_ms,
        candidate_pool="equity_score_union",
        search_depth2_allocator=allocator,
        search_parallel_rollouts=False,
    )
    wall_start = time.perf_counter()
    cpu_start = time.process_time()
    move = agent.choose(view)
    cpu_seconds = time.process_time() - cpu_start
    wall_seconds = time.perf_counter() - wall_start
    if move is None:
        raise RuntimeError("Mitsake returned no move")
    witness = Game.from_dict(copy.deepcopy(state), lexicon)
    witness.apply(move)
    witness.assert_tile_invariant()
    stats = agent.last_stats
    if stats is None:
        raise RuntimeError("SearchAgent omitted decision telemetry")
    return {
        "action": canonical(move),
        "wall_seconds": wall_seconds,
        "process_cpu_seconds": cpu_seconds,
        "legal_and_invariant": True,
        "candidate_root_ids": list(stats.depth2_candidate_root_ids),
        "candidate_visits": list(stats.depth2_candidate_visits),
        "stats": stats.to_dict(),
    }


def run_macondo(state: dict, lexicon, *, state_id: str) -> dict:
    game = Game.from_dict(copy.deepcopy(state), lexicon)
    cgp = game_to_cgp(game, on_turn=game.turn, lexicon=LEXICON, hide_opponent_rack=False)
    env_names = (
        "MACONDO_BOT_SIM_THREADS",
        "MACONDO_BOT_DECISION_TIMEOUT_SEC",
        "MACONDO_BOT_MASTER_SEED",
        "MITSAKE_MACONDO_HELPER_TRACE_JSONL",
    )
    old = {name: os.environ.get(name) for name in env_names}
    trace_before = MACONDO_TRACE.stat().st_size if MACONDO_TRACE.exists() else 0
    os.environ["MACONDO_BOT_SIM_THREADS"] = "1"
    os.environ["MACONDO_BOT_DECISION_TIMEOUT_SEC"] = str(MACONDO_DECISION_SECONDS)
    os.environ["MACONDO_BOT_MASTER_SEED"] = hashlib.sha256(
        f"EX286:{state_id}".encode("utf-8")
    ).hexdigest()
    os.environ["MITSAKE_MACONDO_HELPER_TRACE_JSONL"] = str(MACONDO_TRACE)
    wall_start = time.perf_counter()
    try:
        lines = macondo_bot_play(
            cgp,
            bot_code="SIMMING_BOT",
            cgp_bot_exe=HELPER,
            macondo_data_dir=MACONDO_DATA,
            timeout=MACONDO_OUTER_SECONDS,
        )
    finally:
        for name, value in old.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value
    wall_seconds = time.perf_counter() - wall_start
    if len(lines) != 1:
        raise RuntimeError(f"expected one Macondo decision, got {lines!r}")
    move = parse_macondo_play_line(game.board, lines[0], lexicon)
    witness = Game.from_dict(copy.deepcopy(state), lexicon)
    witness.apply(move)
    witness.assert_tile_invariant()
    trace_record = None
    if MACONDO_TRACE.exists():
        with MACONDO_TRACE.open("rb") as stream:
            stream.seek(trace_before)
            fresh = stream.read().decode("utf-8").splitlines()
        if len(fresh) != 1:
            raise RuntimeError(f"expected one helper trace row, got {len(fresh)}")
        trace_record = json.loads(fresh[0])
        if trace_record.get("timed_out") or trace_record.get("returncode") != 0:
            raise RuntimeError(f"Macondo helper trace failed: {trace_record}")
    if trace_record is None:
        raise RuntimeError("Macondo helper CPU trace missing")
    return {
        "action": canonical(move),
        "wall_seconds": wall_seconds,
        "process_cpu_seconds": trace_record["kernel_cpu_seconds"]
        + trace_record["user_cpu_seconds"],
        "legal_and_invariant": True,
        "worker_count": 1,
        "state_sha256": hashlib.sha256(
            json.dumps(state, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest(),
        "invocation": {
            "command": [str(HELPER)],
            "cwd": str(MACONDO_DATA),
            "environment": {
                "MACONDO_BOT_CODE": "SIMMING_BOT",
                "MACONDO_BOT_SIM_THREADS": "1",
                "MACONDO_BOT_DECISION_TIMEOUT_SEC": str(MACONDO_DECISION_SECONDS),
                "MACONDO_BOT_MASTER_SEED": hashlib.sha256(
                    f"EX286:{state_id}".encode("utf-8")
                ).hexdigest(),
            },
        },
        "trace": trace_record,
        "cgp_sha256": hashlib.sha256(cgp.encode("utf-8")).hexdigest(),
    }


def cluster_bootstrap_interval(rows: list[dict], *, repetitions: int = 10000) -> list[float]:
    per_cluster: dict[int, list[int]] = {}
    for row in rows:
        delta = int(row["treatment_agrees"]) - int(row["control_agrees"])
        per_cluster.setdefault(int(row["seed"]), []).append(delta)
    clusters = [sum(values) / len(values) for values in per_cluster.values()]
    if not clusters:
        return [0.0, 0.0]
    rng = random.Random(28699999)
    means = []
    for _ in range(repetitions):
        sample = [clusters[rng.randrange(len(clusters))] for _ in clusters]
        means.append(sum(sample) / len(sample))
    means.sort()
    return [means[int(0.025 * (repetitions - 1))], means[int(0.975 * (repetitions - 1))]]


def artifact_manifest() -> dict:
    files = []
    for path in (PREREG, FIXTURE, POSITIONS, ROOT_COUNTS, FREEZE, PROGRESS, MACONDO_TRACE, RESULTS, Path(__file__).resolve()):
        if path.is_file():
            files.append(
                {
                    "path": str(path.relative_to(ROOT)),
                    "bytes": path.stat().st_size,
                    "sha256": sha256_file(path),
                }
            )
    return {"experiment": "EX-286", "generated_after_evaluation": True, "files": files}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    parser.add_argument("--fixture-check", action="store_true")
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    if sum((args.preflight, args.fixture_check, args.execute)) != 1:
        parser.error("choose exactly one of --preflight, --fixture-check, or --execute")
    if not PREREG.is_file() or not rust_engine_enabled():
        raise SystemExit("EX-286 preregistration or Rust engine missing")
    core_outputs = (POSITIONS, ROOT_COUNTS, FREEZE, PROGRESS, MACONDO_TRACE, RESULTS, MANIFEST)
    if args.preflight and any(path.exists() for path in (*core_outputs, FIXTURE)):
        raise SystemExit("refusing preflight after EX-286 outputs already exist")
    if args.fixture_check and any(path.exists() for path in (*core_outputs, FIXTURE)):
        raise SystemExit("refusing to overwrite EX-286 fixture or outputs")
    if args.execute and any(path.exists() for path in core_outputs):
        raise SystemExit("refusing to overwrite EX-286 outputs")
    if args.execute and not FIXTURE.is_file():
        raise SystemExit("EX-286 tier-1 fixture must pass before execution")
    for path in (HELPER, MACONDO_KWG, MACONDO_KLV):
        if not path.is_file():
            raise SystemExit(f"pinned Macondo input missing: {path}")
    lexicon = get_cached_lexicon(default_lexicon_path())
    _ensure_trie(lexicon)
    for width, trials, allocator, cap_ms in (
        (CONTROL_WIDTH, CONTROL_TRIALS, "uniform", DECISION_CAP_MS),
        (
            TREATMENT_WIDTH,
            TREATMENT_TRIALS,
            "wide_paired_sequential_halving",
            TREATMENT_DECISION_CAP_MS,
        ),
    ):
        SearchAgent(
            seed=0,
            candidates=width,
            trials=trials,
            rollout_depth=2,
            rollout_depth_ms_cap=cap_ms,
            candidate_pool="equity_score_union",
            search_depth2_allocator=allocator,
            search_parallel_rollouts=False,
        )
    if args.preflight:
        print(
            json.dumps(
                {
                    "experiment": "EX-286",
                    "preflight": "PASS",
                    "engine": "rust",
                    "seeds_invoked": 0,
                    "search_calls": 0,
                    "macondo_calls": 0,
                    "fixture_search_calls": 0,
                    "cloud_transfer": False,
                    "arm_settings": {
                        "control": [CONTROL_WIDTH, CONTROL_TRIALS, "uniform", DECISION_CAP_MS],
                        "treatment": [
                            TREATMENT_WIDTH,
                            TREATMENT_TRIALS,
                            "wide_paired_sequential_halving",
                            TREATMENT_DECISION_CAP_MS,
                        ],
                    },
                },
                sort_keys=True,
            )
        )
        return 0

    if args.fixture_check:
        fixture = run_tier1_fixture(lexicon)
        write_once(FIXTURE, fixture)
        print(
            json.dumps(
                {
                    "experiment": "EX-286",
                    "fixture": "PASS",
                    "root_count_24": fixture["root_count_24"],
                    "reported_root_ids": fixture["reported_root_ids"],
                    "expected_slots": fixture["expected_treatment_root_trial_slots"],
                    "attempted_slots": fixture["attempted_depth2_or_fallback_slots"],
                    "cap_hit": fixture["cap_hit"],
                    "official_seeds": False,
                    "macondo_calls": 0,
                },
                sort_keys=True,
            ),
            flush=True,
        )
        return 0

    started = time.monotonic()
    deadline = started + PARENT_CAP_SECONDS
    positions, capture = capture_positions(lexicon, deadline)
    write_once(POSITIONS, {"experiment": "EX-286", "capture": capture, "positions": positions})
    eligible = (
        capture["eligibility_pass"]
        and time.monotonic() < deadline
        and len(positions) <= TARGET_STATES
    )
    if not eligible:
        write_once(
            ROOT_COUNTS,
            {"experiment": "EX-286", "status": "CAPTURE_SHORTFALL", "capture": capture},
        )
        write_once(
            RESULTS,
            {
                "experiment": "EX-286",
                "status": "FEASIBILITY_SHORTFALL",
                "evaluation_started": False,
                "capture": capture,
                "seed_policy": "retire entire reserved range after invocation; no replacements",
            },
        )
        write_once(MANIFEST, artifact_manifest())
        return 2

    root_counts, work = count_roots(positions, lexicon)
    write_once(ROOT_COUNTS, {"experiment": "EX-286", "positions": root_counts, "work": work})
    freeze = source_freeze(POSITIONS, ROOT_COUNTS)
    write_once(FREEZE, freeze)
    if not work["gate_pass"]:
        write_once(
            RESULTS,
            {
                "experiment": "EX-286",
                "status": "ROOT_WORK_MATCH_SHORTFALL",
                "evaluation_started": False,
                "capture": capture,
                "root_work": work,
            },
        )
        write_once(MANIFEST, artifact_manifest())
        return 2

    row_by_state = {
        (row["seed"], row["turn_index"], row["stratum"]): row for row in root_counts
    }
    rows = []
    failure = None
    for index, item in enumerate(positions):
        if time.monotonic() >= deadline:
            failure = {"state": index, "reason": "parent wall cap"}
            break
        key = (item["seed"], item["turn_index"], item["stratum"])
        support = row_by_state[key]
        state_id = f"{item['seed']}-{item['stratum']}-{item['turn_index']}"
        order = ("control", "treatment") if index % 2 == 0 else ("treatment", "control")
        arms = {}
        try:
            for arm in order:
                if time.monotonic() >= deadline:
                    raise TimeoutError("parent wall cap before arm")
                if arm == "control":
                    arms[arm] = run_arm(
                        item["state"],
                        lexicon,
                        seed=28610000 + item["seed"] + item["turn_index"],
                        candidates=CONTROL_WIDTH,
                        trials=CONTROL_TRIALS,
                        allocator="uniform",
                        cap_ms=DECISION_CAP_MS,
                    )
                else:
                    arms[arm] = run_arm(
                        item["state"],
                        lexicon,
                        seed=28610000 + item["seed"] + item["turn_index"],
                        candidates=TREATMENT_WIDTH,
                        trials=TREATMENT_TRIALS,
                        allocator="wide_paired_sequential_halving",
                        cap_ms=TREATMENT_DECISION_CAP_MS,
                    )
            for arm, expected_roots, trials in (
                ("control", support["root_count_12"], CONTROL_TRIALS),
                ("treatment", support["root_count_24"], TREATMENT_TRIALS),
            ):
                visits = arms[arm]["candidate_visits"]
                if len(visits) != expected_roots:
                    raise RuntimeError(
                        f"{arm} visit vector has {len(visits)} roots; expected {expected_roots}"
                    )
                expected_budget = expected_roots * trials
                used_budget = sum(visits)
                if used_budget > expected_budget:
                    raise RuntimeError(f"{arm} exceeded its root-trial budget")
                if not arms[arm]["stats"]["depth2_cap_hit"] and used_budget != expected_budget:
                    raise RuntimeError(
                        f"{arm} completed uncapped with {used_budget}/{expected_budget} root trials"
                    )
                attempted_slots = int(arms[arm]["stats"]["depth2_trials_full"]) + int(
                    arms[arm]["stats"]["depth2_trials_fallback_depth1"]
                )
                if attempted_slots != used_budget:
                    raise RuntimeError(
                        f"{arm} completed-trial counter {attempted_slots} != root visits {used_budget}"
                    )
            treatment_root_ids = arms["treatment"]["candidate_root_ids"]
            if len(treatment_root_ids) != support["root_count_24"]:
                raise RuntimeError(
                    "wide allocator did not report the complete ranked root support"
                )
            if len(set(treatment_root_ids)) != len(treatment_root_ids):
                raise RuntimeError("wide allocator root IDs are not unique")
            reference = run_macondo(item["state"], lexicon, state_id=state_id)
            control_supported = arms["control"]["action"] in support["root12_ids"]
            treatment_supported = arms["treatment"]["action"] in support["root24_ids"]
            ref12 = reference["action"] in support["root12_ids"]
            ref24 = reference["action"] in support["root24_ids"]
            row = {
                "index": index,
                "state_id": state_id,
                "seed": item["seed"],
                "turn_index": item["turn_index"],
                "stratum": item["stratum"],
                "descriptor": item["descriptor"],
                "root_counts": {
                    "control": support["root_count_12"],
                    "treatment": support["root_count_24"],
                },
                "order": list(order),
                "completed_root_trials": {
                    arm: int(arms[arm]["stats"]["depth2_trials_full"])
                    + int(arms[arm]["stats"]["depth2_trials_fallback_depth1"])
                    for arm in ("control", "treatment")
                },
                "control": arms["control"],
                "treatment": arms["treatment"],
                "macondo": reference,
                "control_agrees": arms["control"]["action"] == reference["action"],
                "treatment_agrees": arms["treatment"]["action"] == reference["action"],
                "reference_supported": {"control": ref12, "treatment": ref24},
                "selected_move_supported": {
                    "control": control_supported,
                    "treatment": treatment_supported,
                },
            }
            rows.append(row)
            append_progress({"event": "state_completed", "row": row})
            print(
                json.dumps(
                    {
                        "state": state_id,
                        "stratum": item["stratum"],
                        "agreement": [row["control_agrees"], row["treatment_agrees"]],
                        "cpu": [
                            round(arms["control"]["process_cpu_seconds"], 4),
                            round(arms["treatment"]["process_cpu_seconds"], 4),
                        ],
                    },
                    sort_keys=True,
                ),
                flush=True,
            )
        except Exception as exc:
            failure = {
                "state": state_id,
                "type": type(exc).__name__,
                "message": str(exc),
            }
            append_progress({"event": "integrity_failure", "failure": failure})
            break

    integrity_complete = failure is None and len(rows) == len(positions)
    expected_states = len(positions)
    cpu_control = sum(row["control"]["process_cpu_seconds"] for row in rows)
    cpu_treatment = sum(row["treatment"]["process_cpu_seconds"] for row in rows)
    cpu_ratio = cpu_treatment / cpu_control if cpu_control else None
    completed_control = sum(row["completed_root_trials"]["control"] for row in rows)
    completed_treatment = sum(row["completed_root_trials"]["treatment"] for row in rows)
    completed_work_ratio = completed_treatment / completed_control if completed_control else None
    completed_work_gate = (
        integrity_complete
        and completed_work_ratio is not None
        and ROOT_WORK_RATIO[0] <= completed_work_ratio <= ROOT_WORK_RATIO[1]
    )
    cpu_gate = (
        integrity_complete
        and cpu_ratio is not None
        and EXPECTED_CPU_RATIO[0] <= cpu_ratio <= EXPECTED_CPU_RATIO[1]
    )
    agreements_control = sum(row["control_agrees"] for row in rows)
    agreements_treatment = sum(row["treatment_agrees"] for row in rows)
    paired_delta = agreements_treatment - agreements_control
    ci = cluster_bootstrap_interval(rows) if integrity_complete else None
    cluster_count = len({row["seed"] for row in rows})
    report = {
        "experiment": "EX-286",
        "status": "COMPLETE_LOCAL_REFERENCE_SCREEN" if integrity_complete else "INTEGRITY_OR_RESOURCE_STOP",
        "integrity_complete": integrity_complete,
        "evaluation_started": True,
        "failure": failure,
        "positions_expected": expected_states,
        "positions_completed": len(rows),
        "game_clusters": cluster_count,
        "root_work": work,
        "agreement": {
            "control": agreements_control if integrity_complete else None,
            "treatment": agreements_treatment if integrity_complete else None,
            "paired_delta": paired_delta if integrity_complete else None,
            "treatment_minus_control_fraction": paired_delta / len(rows) if rows and integrity_complete else None,
            "cluster_bootstrap_95_interval": ci,
            "control_reference_supported": sum(row["reference_supported"]["control"] for row in rows) if integrity_complete else None,
            "treatment_reference_supported": sum(row["reference_supported"]["treatment"] for row in rows) if integrity_complete else None,
        },
        "compute": {
            "control_completed_root_trials": completed_control,
            "treatment_completed_root_trials": completed_treatment,
            "treatment_control_completed_root_work_ratio": completed_work_ratio,
            "completed_root_work_gate_interval": list(ROOT_WORK_RATIO),
            "completed_root_work_gate_pass": completed_work_gate,
            "control_cpu_seconds": cpu_control,
            "treatment_cpu_seconds": cpu_treatment,
            "treatment_control_cpu_ratio": cpu_ratio,
            "hard_gate_interval": list(EXPECTED_CPU_RATIO),
            "hard_gate_pass": cpu_gate,
            "control_wall_seconds": sum(row["control"]["wall_seconds"] for row in rows),
            "treatment_wall_seconds": sum(row["treatment"]["wall_seconds"] for row in rows),
            "macondo_reference_wall_seconds": sum(row["macondo"]["wall_seconds"] for row in rows),
            "macondo_reference_cpu_seconds": sum(row["macondo"]["process_cpu_seconds"] for row in rows),
        },
        "rows": rows if integrity_complete else [],
        "quarantined_partial_rows": len(rows) if not integrity_complete else 0,
        "elapsed_seconds": time.monotonic() - started,
        "interpretation_limit": "local paired root-decision diagnostic; Macondo choices are policy references, not an exact oracle; no playing-strength or full-game efficiency claim",
        "official_match_seeds": False,
        "cloud_transfer": False,
    }
    write_once(RESULTS, report)
    write_once(MANIFEST, artifact_manifest())
    print(
        json.dumps(
            {
                "status": report["status"],
                "positions": report["positions_completed"],
                "agreements": [agreements_control, agreements_treatment],
                "cpu_ratio": cpu_ratio,
                "cpu_gate": cpu_gate,
                "completed_work_ratio": completed_work_ratio,
                "completed_work_gate": completed_work_gate,
            },
            sort_keys=True,
        ),
        flush=True,
    )
    return 0 if integrity_complete else 2


if __name__ == "__main__":
    raise SystemExit(main())
