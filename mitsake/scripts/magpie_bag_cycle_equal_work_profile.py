"""MAGPIE bag-cycle vs Mitsake IID equal-work diagnostic (preregistered).

Default invocation is validate-only and writes no result files.
--execute is an explicit opt-in and must not be used unless the caller
asks for the frozen execute cycle.

Prereg:
ai-vault-scrabble/AI_Vault/session_checkpoints/2026-12-11-magpie-bag-cycle-equal-work-preregistration.md
"""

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
from itertools import combinations
from pathlib import Path

import psutil

PACKAGE = Path(__file__).resolve().parents[1]
REPO = PACKAGE.parent
if str(PACKAGE) not in sys.path:
    sys.path.insert(0, str(PACKAGE))

CHECKPOINT_DIR = REPO / "ai-vault-scrabble" / "AI_Vault" / "session_checkpoints"
PREREG = CHECKPOINT_DIR / "2026-12-11-magpie-bag-cycle-equal-work-preregistration.md"
JSONL_OUT = CHECKPOINT_DIR / "2026-12-11-magpie-bag-cycle-equal-work-profile.jsonl"
MD_OUT = CHECKPOINT_DIR / "2026-12-11-magpie-bag-cycle-equal-work-profile.md"
SEED_REGISTRY = REPO / "docs" / "plan" / "benchmark-seeds.md"
LEXICON_PATH = PACKAGE / "lexicons" / "nwl23.txt"

WORD_COUNT = 196_601
ATTEMPT_SEEDS = tuple(range(12_110_101, 12_110_141))
N_POSITIONS = 12
N_REP = 20
N_TIMED = 5
CANDIDATE_WIDTH = 8
RACK_SIZE = 7
R_CYCLES = 2
CYCLES_PER_REPLICATE = 4
EVALS_PER_CANDIDATE = 8
EVALS_PER_BLOCK = EVALS_PER_CANDIDATE * CANDIDATE_WIDTH
PLY_CAP = 40
U_MIN, U_MAX = 8, 14
MAX_DISTINCT_RACKS = 8000
MIN_LEGAL_ROOTS = 12
SEARCH_RNG_XOR = 0xBC7E
BOOTSTRAP_B = 10_000
BOOTSTRAP_SEED = 0
WATCHDOG_S = 14_400.0
MAGPIE_PIN = "39ac9b1bb0818aa910f2323bdcfbead1b8607223"

FORBIDDEN_FIXTURE_SEEDS = frozenset(range(7_520_001, 7_520_005)) | frozenset(
    range(91_700_101, 91_700_113)
) | frozenset(range(96_000_101, 96_000_121)) | frozenset(
    range(96_100_101, 96_100_121)
) | frozenset(range(2_860_101, 2_860_111)) | frozenset({3_960_001})

HASH_PATHS = (
    PREREG,
    Path(__file__).resolve(),
    PACKAGE / "scrabble_native" / "src" / "search.rs",
    PACKAGE / "scrabble_native" / "src" / "lib.rs",
    LEXICON_PATH,
    SEED_REGISTRY,
)


class IncompleteCycle(Exception):
    def __init__(self, stage: str):
        super().__init__(stage)
        self.stage = stage


class InvalidCycle(Exception):
    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def native_pyd_path() -> Path | None:
    import scrabble_native

    module = getattr(scrabble_native, "scrabble_native", scrabble_native)
    path = getattr(module, "__file__", None)
    return Path(path).resolve() if path else None


def git_head_and_dirty() -> tuple[str, bool]:
    head = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=str(REPO), text=True
    ).strip()
    dirty = bool(
        subprocess.check_output(
            ["git", "status", "--porcelain"], cwd=str(REPO), text=True
        ).strip()
    )
    return head, dirty


def host_payload() -> dict:
    return {
        "platform": platform.platform(),
        "logical_cpus": psutil.cpu_count(logical=True),
        "physical_cpus": psutil.cpu_count(logical=False),
        "os_cpu_count": os.cpu_count(),
        "memory_bytes": psutil.virtual_memory().total,
    }


def registry_seed_numbers(text: str) -> set[int]:
    return {int(token) for token in re.findall(r"\b\d{6,}\b", text)}


def seed_exclusion_errors(seeds: tuple[int, ...] = ATTEMPT_SEEDS) -> list[str]:
    errors: list[str] = []
    expected = tuple(range(12_110_101, 12_110_141))
    if seeds != expected:
        errors.append("attempt seed list is not 12110101-12110140 inclusive")
    overlap_forbidden = sorted(set(seeds) & FORBIDDEN_FIXTURE_SEEDS)
    if overlap_forbidden:
        errors.append(f"forbidden fixture reuse: {overlap_forbidden}")
    if 20_299_175 in seeds:
        errors.append("official seed 20299175 used")
    if SEED_REGISTRY.is_file():
        registry = registry_seed_numbers(SEED_REGISTRY.read_text(encoding="utf-8"))
        overlap_official = sorted(set(seeds) & registry)
        if overlap_official:
            errors.append(f"official/retired seed reuse: {overlap_official}")
    else:
        errors.append("benchmark-seeds.md missing")
    return errors


def files_sha256() -> dict[str, str]:
    payload: dict[str, str] = {}
    for path in HASH_PATHS:
        rel = str(path.relative_to(REPO))
        if not path.is_file():
            payload[rel] = "MISSING"
            continue
        payload[rel] = sha256_file(path)
    pyd = native_pyd_path()
    if pyd is not None and pyd.exists():
        try:
            payload[str(pyd.relative_to(REPO))] = sha256_file(pyd)
        except ValueError:
            payload["native_pyd"] = sha256_file(pyd)
    else:
        payload["native_pyd"] = "ABSENT"
    return payload


def provenance() -> dict:
    head, dirty = git_head_and_dirty()
    return {
        "id": "date-named-checkpoint-only",
        "git_head": head,
        "git_dirty": dirty,
        "host": host_payload(),
        "files_sha256": files_sha256(),
        "attempt_seeds": list(ATTEMPT_SEEDS),
        "seed_exclusion_errors": seed_exclusion_errors(),
        "official_seed_20299175_used": False,
        "magpie_pin": MAGPIE_PIN,
        "search_antithetic_rack_pairs": False,
        "wrapper": "diagnostic_legacy_depth2_trial_value_fixed_draw",
    }


def validate_only() -> dict:
    from scrabble_engine.lexicon import get_cached_lexicon

    errors = seed_exclusion_errors()
    lex = get_cached_lexicon(str(LEXICON_PATH.resolve()))
    word_count = len(lex)
    if word_count != WORD_COUNT:
        errors.append(f"lexicon word count {word_count} != {WORD_COUNT}")
    payload = provenance()
    payload.update(
        {
            "validate_only": True,
            "wrote_artifacts": False,
            "choose_invoked": False,
            "lexicon_word_count": word_count,
            "integrity_ready": not errors,
            "errors": errors,
        }
    )
    return payload


def tile_sort_key(token: str) -> tuple[int, str]:
    if token == "?":
        return (0, token)
    return (1, token)


def expand_unseen_pool(unseen: list[tuple[str, int]]) -> list[str]:
    pool: list[str] = []
    for token, count in unseen:
        pool.extend([token] * int(count))
    return pool


def unseen_from_view(view) -> list[tuple[str, int]]:
    return sorted(
        (token, int(count))
        for token, count in view.unseen.items()
        if count
    )


def native_key(move) -> list[tuple[int, int, int, bool]]:
    from scrabble_engine.tiles import LETTERS

    return [
        (item.row, item.col, LETTERS.index(item.letter), bool(item.is_blank))
        for item in move.placements
    ]


def is_submultiset(rack: list[str], pool: list[str]) -> bool:
    remaining = Counter(pool)
    for token in rack:
        if remaining[token] <= 0:
            return False
        remaining[token] -= 1
    return True


def residual_draw_order(pool: list[str], rack: list[str]) -> list[str]:
    remaining = list(pool)
    for token in rack:
        remaining.remove(token)
    remaining.sort(key=tile_sort_key)
    return remaining


def sample_opponent_from_pool(pool: list[str], size: int, rng: random.Random) -> list[str]:
    shuffled = list(pool)
    rng.shuffle(shuffled)
    return shuffled[: min(size, len(shuffled))]


def bag_cycle_racks(pool: list[str], rng: random.Random) -> list[list[str]]:
    shuffled = list(pool)
    rng.shuffle(shuffled)
    racks: list[list[str]] = []
    for rotation in range(R_CYCLES):
        rot = rotation * RACK_SIZE
        rotated = shuffled[rot:] + shuffled[:rot]
        racks.append(rotated[:RACK_SIZE])
    return racks


def cycle_physical_appearances(pool_len: int, racks: list[list[int]]) -> list[int]:
    counts = [0] * pool_len
    for rack in racks:
        for identity in rack:
            counts[identity] += 1
    return counts


def cycle_coverage_ok(u: int, appearances: list[int]) -> bool:
    if len(appearances) != u:
        return False
    if any(count < 1 or count > 2 for count in appearances):
        return False
    doubles = sum(1 for count in appearances if count == 2)
    singles = sum(1 for count in appearances if count == 1)
    return doubles == (14 - u) and singles == (2 * u - 14) and sum(appearances) == 14


def distinct_rack_multiset_count(pool: list[str]) -> int:
    """Exact distinct 7-tile multiset count, saturating at MAX_DISTINCT_RACKS+1.

    Eligibility only distinguishes ``distinct <= 8000`` from ``distinct > 8000``.
    Return values in ``0..MAX_DISTINCT_RACKS`` are exact. The sentinel
    ``MAX_DISTINCT_RACKS + 1`` (8001) means the exact count is strictly greater
    than 8000; it is not a true cardinality. Counting uses generating-function
    DP over letter multiplicities and never enumerates physical combinations.
    """
    sentinel = MAX_DISTINCT_RACKS + 1
    if len(pool) < RACK_SIZE:
        return 0
    dp = [0] * (RACK_SIZE + 1)
    dp[0] = 1
    for freq in Counter(pool).values():
        nxt = [0] * (RACK_SIZE + 1)
        for used, ways in enumerate(dp):
            if ways == 0:
                continue
            max_take = min(freq, RACK_SIZE - used)
            for take in range(max_take + 1):
                total = nxt[used + take] + ways
                nxt[used + take] = sentinel if total >= sentinel else total
        dp = nxt
        if dp[RACK_SIZE] >= sentinel:
            return sentinel
    return dp[RACK_SIZE]


def weighted_rack_multisets(pool: list[str]) -> dict[tuple[str, ...], int]:
    weights: dict[tuple[str, ...], int] = {}
    for combo in combinations(pool, RACK_SIZE):
        key = tuple(sorted(combo, key=tile_sort_key))
        weights[key] = weights.get(key, 0) + 1
    return weights


def stream_rng(fixture_seed: int, arm: str, replicate: int) -> random.Random:
    material = f"{fixture_seed ^ SEARCH_RNG_XOR}|{arm}|{replicate}".encode("utf-8")
    seed_int = int.from_bytes(hashlib.sha256(material).digest()[:8], "little")
    return random.Random(seed_int)


def _geomean(values: list[float]) -> float:
    if not values or any(v <= 0 for v in values):
        raise InvalidCycle("geomean_requires_positive_values")
    return math.exp(sum(math.log(v) for v in values) / len(values))


def bootstrap_geomean_ci(values: list[float]) -> tuple[float, float, float]:
    point = _geomean(values)
    rng = random.Random(BOOTSTRAP_SEED)
    n = len(values)
    boots: list[float] = []
    for _ in range(BOOTSTRAP_B):
        sample = [values[rng.randrange(n)] for _ in range(n)]
        boots.append(_geomean(sample))
    boots.sort()
    lo_i = int(0.025 * (BOOTSTRAP_B - 1))
    hi_i = int(0.975 * (BOOTSTRAP_B - 1))
    return point, boots[lo_i], boots[hi_i]


def bootstrap_mean_ci(values: list[float]) -> tuple[float, float, float]:
    point = sum(values) / len(values)
    rng = random.Random(BOOTSTRAP_SEED)
    n = len(values)
    boots: list[float] = []
    for _ in range(BOOTSTRAP_B):
        sample = [values[rng.randrange(n)] for _ in range(n)]
        boots.append(sum(sample) / n)
    boots.sort()
    lo_i = int(0.025 * (BOOTSTRAP_B - 1))
    hi_i = int(0.975 * (BOOTSTRAP_B - 1))
    return point, boots[lo_i], boots[hi_i]


def argmax_index(values: list[float]) -> int:
    best = 0
    for index, value in enumerate(values):
        if value > values[best]:
            best = index
    return best


def average_rank_of_index(values: list[float], index: int) -> float:
    target = values[index]
    better = sum(1 for value in values if value > target)
    tied = sum(1 for value in values if value == target)
    return better + (tied + 1) / 2.0


def physical_coverage(pool_len: int, racks: list[list[int]]) -> float:
    seen = {identity for rack in racks for identity in rack}
    return len(seen) / pool_len if pool_len else 0.0


def identity_racks_from_tokens(
    pool: list[str], racks: list[list[str]], shuffles: list[list[int]] | None = None
) -> list[list[int]]:
    if shuffles is not None:
        return shuffles
    identities: list[list[int]] = []
    available = list(range(len(pool)))
    for rack in racks:
        used: list[int] = []
        remaining = list(available)
        for token in rack:
            for idx in remaining:
                if pool[idx] == token:
                    used.append(idx)
                    remaining.remove(idx)
                    break
            else:
                raise InvalidCycle("rack_not_submultiset")
        identities.append(used)
    return identities


def bag_cycle_identity_racks(pool: list[str], rng: random.Random) -> tuple[list[list[str]], list[list[int]]]:
    order = list(range(len(pool)))
    rng.shuffle(order)
    token_racks: list[list[str]] = []
    id_racks: list[list[int]] = []
    for rotation in range(R_CYCLES):
        rot = rotation * RACK_SIZE
        rotated = order[rot:] + order[:rot]
        ids = rotated[:RACK_SIZE]
        id_racks.append(ids)
        token_racks.append([pool[i] for i in ids])
    return token_racks, id_racks


def iid_identity_racks(pool: list[str], rng: random.Random, draws: int) -> tuple[list[list[str]], list[list[int]]]:
    token_racks: list[list[str]] = []
    id_racks: list[list[int]] = []
    for _ in range(draws):
        order = list(range(len(pool)))
        rng.shuffle(order)
        ids = order[:RACK_SIZE]
        id_racks.append(ids)
        token_racks.append([pool[i] for i in ids])
    return token_racks, id_racks


def fixture_digest(board: bytes, rack_counts: list[int], unseen: list[tuple[str, int]], keys) -> str:
    payload = {
        "board": board.hex(),
        "rack_counts": rack_counts,
        "unseen": unseen,
        "candidate_keys": keys,
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _watchdog_ping(watchdog: dict | None, stage: str) -> None:
    if watchdog is not None:
        check_watchdog(watchdog, stage)


def eligibility_ok(game, lexicon, watchdog: dict | None = None) -> tuple[bool, dict]:
    from scrabble_engine.endgame import bag_empty_exact_eligible
    from scrabble_engine.moves import generate_plays

    _watchdog_ping(watchdog, "fixture_construction")
    opp = 1 - game.turn
    bag_count = len(game.bag)
    opp_rack = len(game.racks[opp])
    u = bag_count + 7
    side_nonempty = len(game.racks[game.turn]) > 0
    bag_empty_exact = bool(bag_empty_exact_eligible(game))
    meta = {
        "bag_count": bag_count,
        "unseen_u": u,
        "legal_root_count": None,
        "bag_empty_exact": bag_empty_exact,
        "distinct_racks": None,
        "side_to_move_rack_nonempty": side_nonempty,
        "opponent_rack_size": opp_rack,
    }
    cheap_ok = (
        not game.over
        and side_nonempty
        and opp_rack == RACK_SIZE
        and U_MIN <= u <= U_MAX
        and bag_count > 0
        and not bag_empty_exact
    )
    if not cheap_ok:
        return False, meta

    _watchdog_ping(watchdog, "fixture_construction")
    legal_root_count = len(generate_plays(game.board, game.racks[game.turn], lexicon))
    _watchdog_ping(watchdog, "fixture_construction")
    meta["legal_root_count"] = legal_root_count
    if legal_root_count < MIN_LEGAL_ROOTS:
        return False, meta

    _watchdog_ping(watchdog, "fixture_construction")
    view = game.public_view(game.turn)
    pool = expand_unseen_pool(unseen_from_view(view))
    distinct = distinct_rack_multiset_count(pool) if len(pool) >= RACK_SIZE else 0
    _watchdog_ping(watchdog, "fixture_construction")
    meta["distinct_racks"] = distinct
    ok = 0 < distinct <= MAX_DISTINCT_RACKS
    return ok, meta


def build_fixture(lexicon, seed: int, watchdog: dict | None = None):
    from scrabble_engine.agents import GreedyAgent
    from scrabble_engine.game import Game

    _watchdog_ping(watchdog, "fixture_construction")
    game = Game.new(lexicon, seed=seed)
    greedy = GreedyAgent()
    for _ in range(PLY_CAP):
        _watchdog_ping(watchdog, "fixture_construction")
        ok, meta = eligibility_ok(game, lexicon, watchdog)
        if ok:
            return game, meta
        if game.over:
            break
        _watchdog_ping(watchdog, "fixture_construction")
        view = game.public_view(game.turn)
        game.apply(greedy.choose(view))
        _watchdog_ping(watchdog, "fixture_construction")
    _watchdog_ping(watchdog, "fixture_construction")
    ok, meta = eligibility_ok(game, lexicon, watchdog)
    if ok:
        return game, meta
    return None, meta


def freeze_candidates(game, lexicon, watchdog: dict | None = None):
    from scrabble_engine.agents import _rank_search_candidates
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.native_bridge import _ensure_trie, _rack_counts, pack_board_cells

    _watchdog_ping(watchdog, "fixture_freeze")
    _ensure_trie(lexicon)
    view = game.public_view(game.turn)
    _watchdog_ping(watchdog, "fixture_freeze")
    plays = generate_plays(game.board, game.racks[game.turn], lexicon)
    _watchdog_ping(watchdog, "fixture_freeze")
    ranked = _rank_search_candidates(
        plays, view, candidates=CANDIDATE_WIDTH, candidate_pool="equity_score_union"
    )
    _watchdog_ping(watchdog, "fixture_freeze")
    frozen = ranked[:CANDIDATE_WIDTH]
    if len(frozen) != CANDIDATE_WIDTH:
        raise InvalidCycle("candidate_width_mismatch")
    keys = [native_key(move) for move in frozen]
    unseen = unseen_from_view(view)
    board = pack_board_cells(game.board)
    rack_counts = _rack_counts(game.racks[game.turn])
    pool = expand_unseen_pool(unseen)
    payload = {
        "board": board,
        "rack_counts": rack_counts,
        "unseen": unseen,
        "candidate_keys": keys,
        "pool": pool,
        "u": len(pool),
        "digest": fixture_digest(board, rack_counts, unseen, keys),
        "lexicon": lexicon,
    }
    _watchdog_ping(watchdog, "fixture_freeze")
    return payload


def evaluate_candidate(
    frozen: dict, candidate_key, rack: list[str], rng_state, watchdog: dict | None = None
) -> float:
    import scrabble_native

    if len(rack) != RACK_SIZE or not is_submultiset(rack, frozen["pool"]):
        raise InvalidCycle("rack_conservation")
    draw_order = residual_draw_order(frozen["pool"], rack)
    try:
        value, complete = scrabble_native.diagnostic_legacy_depth2_trial_value_fixed_draw(
            frozen["board"],
            frozen["rack_counts"],
            frozen["unseen"],
            list(rack),
            draw_order,
            candidate_key,
            rng_state,
        )
    except ValueError as exc:
        raise InvalidCycle(f"wrapper_input:{exc}") from exc
    if watchdog is not None:
        check_watchdog(watchdog, "native_evaluation")
    if not complete or not math.isfinite(value):
        raise InvalidCycle("incomplete_or_nonfinite_trial")
    return float(value)


def oracle_means(frozen: dict, rng_state, watchdog) -> list[float]:
    weights = weighted_rack_multisets(frozen["pool"])
    if not weights:
        raise InvalidCycle("empty_oracle")
    means: list[float] = []
    for key in frozen["candidate_keys"]:
        check_watchdog(watchdog, "oracle")
        total_w = 0
        acc = 0.0
        for rack_key, weight in weights.items():
            value = evaluate_candidate(frozen, key, list(rack_key), rng_state, watchdog)
            acc += weight * value
            total_w += weight
        if total_w <= 0:
            raise InvalidCycle("missing_oracle_v")
        means.append(acc / total_w)
    if any(not math.isfinite(v) for v in means):
        raise InvalidCycle("missing_oracle_v")
    return means


def check_watchdog(watchdog: dict, stage: str) -> None:
    if time.monotonic() - watchdog["start"] >= WATCHDOG_S:
        raise IncompleteCycle(stage)


def empty_clocks() -> dict:
    return {
        "wall_seconds": None,
        "process_time_seconds": None,
        "psutil_user_seconds": None,
        "psutil_system_seconds": None,
        "psutil_user_system_sum_seconds": None,
    }


def run_arm_block(
    frozen: dict,
    arm: str,
    fixture_seed: int,
    replicate: int,
    timed: bool,
    rng_state,
    watchdog,
) -> dict:
    check_watchdog(watchdog, f"arm_{arm}_{replicate}")
    rng = stream_rng(fixture_seed, arm, replicate)
    proc = psutil.Process()
    wall_start = cpu_start = None
    psutil_start = None
    if timed:
        wall_start = time.perf_counter()
        cpu_start = time.process_time()
        times = proc.cpu_times()
        psutil_start = (float(times.user), float(times.system))
    if arm == "iid":
        token_racks, id_racks = iid_identity_racks(frozen["pool"], rng, EVALS_PER_CANDIDATE)
    elif arm == "cycle":
        token_racks = []
        id_racks = []
        for _ in range(CYCLES_PER_REPLICATE):
            cycle_tokens, cycle_ids = bag_cycle_identity_racks(frozen["pool"], rng)
            if not cycle_coverage_ok(
                frozen["u"], cycle_physical_appearances(frozen["u"], cycle_ids)
            ):
                raise InvalidCycle("tile_coverage")
            token_racks.extend(cycle_tokens)
            id_racks.extend(cycle_ids)
    else:
        raise InvalidCycle("unknown_arm")
    if len(token_racks) != EVALS_PER_CANDIDATE:
        raise InvalidCycle("eval_count_mismatch")
    hat = []
    completed = 0
    for key in frozen["candidate_keys"]:
        values = []
        for rack in token_racks:
            values.append(evaluate_candidate(frozen, key, rack, rng_state, watchdog))
            completed += 1
        if len(values) != EVALS_PER_CANDIDATE:
            raise InvalidCycle("eval_count_mismatch")
        hat.append(sum(values) / len(values))
    if completed != EVALS_PER_BLOCK:
        raise InvalidCycle("eval_count_mismatch")
    clocks = empty_clocks()
    if timed:
        times = proc.cpu_times()
        clocks = {
            "wall_seconds": time.perf_counter() - wall_start,
            "process_time_seconds": time.process_time() - cpu_start,
            "psutil_user_seconds": float(times.user) - psutil_start[0],
            "psutil_system_seconds": float(times.system) - psutil_start[1],
            "psutil_user_system_sum_seconds": (
                float(times.user) - psutil_start[0] + float(times.system) - psutil_start[1]
            ),
        }
        if clocks["wall_seconds"] is None or clocks["process_time_seconds"] is None:
            raise InvalidCycle("missing_process_time")
        if clocks["psutil_user_system_sum_seconds"] is None:
            raise InvalidCycle("missing_psutil_crosscheck")
        if any(
            clocks[name] is None or not math.isfinite(clocks[name])
            for name in (
                "wall_seconds",
                "process_time_seconds",
                "psutil_user_seconds",
                "psutil_system_seconds",
                "psutil_user_system_sum_seconds",
            )
        ):
            raise InvalidCycle("missing_clock")
    return {
        "arm": arm,
        "hat_mu": hat,
        "completed_evaluations_total": completed,
        "completed_rack_evaluations_per_candidate": EVALS_PER_CANDIDATE,
        "coverage": physical_coverage(frozen["u"], id_racks),
        "timed": timed,
        **clocks,
    }


def arm_order(timed_index: int) -> tuple[str, str]:
    if timed_index % 2 == 0:
        return "iid", "cycle"
    return "cycle", "iid"


def append_jsonl(path: Path, row: dict) -> None:
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, sort_keys=True) + "\n")


def write_md(status: str, payload: dict) -> None:
    lines = [
        "# 2026-12-11 MAGPIE bag-cycle equal-work profile",
        "",
        f"status: {status}",
    ]
    if status == "INCOMPLETE":
        lines.extend(
            [
                f"elapsed_wall_s: {payload.get('elapsed_wall_s')}",
                f"stop_stage: {payload.get('stop_stage')}",
                "",
                "No MSE, regret, rank, coverage, wall/CPU, or joint-gate numbers.",
            ]
        )
    else:
        for key in (
            "invalid_reason",
            "verdict",
            "integrity",
            "n_positions",
            "primary_mse_geomean",
            "primary_mse_ci",
            "mean_paired_regret_diff",
            "regret_ci",
            "mean_rank_cycle",
            "mean_rank_iid",
            "wall_geomean",
            "wall_ci",
            "cpu_process_time_geomean",
            "cpu_ci",
        ):
            if key in payload and payload[key] is not None:
                lines.append(f"{key}: {payload[key]}")
        cannot = payload.get("cannot_claim") or []
        if cannot:
            lines.append("cannot_claim: " + "; ".join(cannot))
    MD_OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


def summarize(position_rows: list[dict]) -> dict:
    if len(position_rows) != N_POSITIONS:
        raise InvalidCycle("n_lt_12")
    mse_ratios = []
    regret_diffs = []
    rank_cycle = []
    rank_iid = []
    wall_medians = []
    cpu_medians = []
    for row in position_rows:
        mse_iid = row["mse_iid"]
        mse_cycle = row["mse_cycle"]
        if mse_iid is None or mse_cycle is None:
            raise InvalidCycle("missing_metric")
        if mse_cycle <= 0 or mse_iid <= 0:
            raise InvalidCycle("missing_metric")
        mse_ratios.append(mse_iid / mse_cycle)
        regret_diffs.append(row["regret_iid"] - row["regret_cycle"])
        rank_cycle.append(row["rank_cycle"])
        rank_iid.append(row["rank_iid"])
        wall_ratios = row["timed_wall_ratios"]
        cpu_ratios = row["timed_cpu_ratios"]
        if len(wall_ratios) != N_TIMED or len(cpu_ratios) != N_TIMED:
            raise InvalidCycle("timed_block_mismatch")
        if any(r <= 0 or not math.isfinite(r) for r in wall_ratios + cpu_ratios):
            raise InvalidCycle("missing_metric")
        wall_medians.append(sorted(wall_ratios)[N_TIMED // 2])
        cpu_medians.append(sorted(cpu_ratios)[N_TIMED // 2])
    primary, p_lo, p_hi = bootstrap_geomean_ci(mse_ratios)
    regret, r_lo, r_hi = bootstrap_mean_ci(regret_diffs)
    wall, w_lo, w_hi = bootstrap_geomean_ci(wall_medians)
    cpu, c_lo, c_hi = bootstrap_geomean_ci(cpu_medians)
    mean_rank_c = sum(rank_cycle) / len(rank_cycle)
    mean_rank_i = sum(rank_iid) / len(rank_iid)
    support = (
        primary >= 1.10
        and p_lo > 1.00
        and regret >= 0.5
        and r_lo > 0
        and mean_rank_c <= mean_rank_i
        and wall <= 1.10
        and cpu <= 1.10
        and w_hi < 1.25
        and c_hi < 1.25
    )
    return {
        "primary_mse_geomean": primary,
        "primary_mse_ci": [p_lo, p_hi],
        "mean_paired_regret_diff": regret,
        "regret_ci": [r_lo, r_hi],
        "mean_rank_cycle": mean_rank_c,
        "mean_rank_iid": mean_rank_i,
        "wall_geomean": wall,
        "wall_ci": [w_lo, w_hi],
        "cpu_process_time_geomean": cpu,
        "cpu_ci": [c_lo, c_hi],
        "verdict": "SUPPORT_DIAGNOSTIC" if support else "NOT_SUPPORTED",
    }


def process_position_replicates(mu: list[float], iid_hats: list[list[float]], cycle_hats: list[list[float]]) -> dict:
    c_star = argmax_index(mu)
    mse_iid = []
    mse_cycle = []
    regret_iid = []
    regret_cycle = []
    rank_iid = []
    rank_cycle = []
    for i in range(N_REP):
        hat_i = iid_hats[i]
        hat_c = cycle_hats[i]
        mse_iid.append(sum((hat_i[k] - mu[k]) ** 2 for k in range(CANDIDATE_WIDTH)) / CANDIDATE_WIDTH)
        mse_cycle.append(sum((hat_c[k] - mu[k]) ** 2 for k in range(CANDIDATE_WIDTH)) / CANDIDATE_WIDTH)
        pred_i = argmax_index(hat_i)
        pred_c = argmax_index(hat_c)
        regret_iid.append(mu[c_star] - mu[pred_i])
        regret_cycle.append(mu[c_star] - mu[pred_c])
        rank_iid.append(average_rank_of_index(hat_i, c_star))
        rank_cycle.append(average_rank_of_index(hat_c, c_star))
    return {
        "mse_iid": sum(mse_iid) / N_REP,
        "mse_cycle": sum(mse_cycle) / N_REP,
        "regret_iid": sum(regret_iid) / N_REP,
        "regret_cycle": sum(regret_cycle) / N_REP,
        "rank_iid": sum(rank_iid) / N_REP,
        "rank_cycle": sum(rank_cycle) / N_REP,
    }


def execute() -> dict:
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.native_bridge import _ensure_trie

    watchdog = {"start": time.monotonic()}
    CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
    if JSONL_OUT.exists() or MD_OUT.exists():
        return {
            "status": "INVALID",
            "invalid_reason": "refusing to overwrite result files",
        }

    fixtures = []
    try:
        errors = seed_exclusion_errors()
        if errors:
            raise InvalidCycle("; ".join(errors))
        lex = get_cached_lexicon(str(LEXICON_PATH.resolve()))
        if len(lex) != WORD_COUNT:
            raise InvalidCycle(f"lexicon word count {len(lex)} != {WORD_COUNT}")
        provenance_payload = provenance()
        _ensure_trie(lex)
        rng_state = random.Random(0).getstate()
        for seed in ATTEMPT_SEEDS:
            check_watchdog(watchdog, "fixture_construction")
            game, meta = build_fixture(lex, seed, watchdog)
            if game is None:
                append_jsonl(
                    JSONL_OUT,
                    {
                        "stage": "fixture_skip",
                        "fixture_seed": seed,
                        "eligibility": meta,
                    },
                )
                continue
            check_watchdog(watchdog, "fixture_freeze")
            frozen = freeze_candidates(game, lex, watchdog)
            check_watchdog(watchdog, "fixture_freeze")
            fixtures.append({"seed": seed, "frozen": frozen, "eligibility": meta})
            append_jsonl(
                JSONL_OUT,
                {
                    "stage": "fixture_frozen",
                    "fixture_seed": seed,
                    "fixture_digest": frozen["digest"],
                    "unseen_u": frozen["u"],
                    "eligibility": meta,
                },
            )
            if len(fixtures) == N_POSITIONS:
                break
        if len(fixtures) < N_POSITIONS:
            raise InvalidCycle("n_lt_12")

        position_rows = []
        for position_index, item in enumerate(fixtures):
            check_watchdog(watchdog, "oracle")
            frozen = item["frozen"]
            mu = oracle_means(frozen, rng_state, watchdog)
            append_jsonl(
                JSONL_OUT,
                {
                    "stage": "oracle",
                    "position_index": position_index,
                    "fixture_seed": item["seed"],
                    "fixture_digest": frozen["digest"],
                    "oracle_mu": mu,
                },
            )
            iid_hats = [None] * N_REP
            cycle_hats = [None] * N_REP
            wall_ratios = []
            cpu_ratios = []
            for replicate in range(N_REP):
                timed = replicate < N_TIMED
                if timed:
                    order = arm_order(replicate)
                else:
                    order = ("iid", "cycle")
                clocks = {}
                for arm in order:
                    block = run_arm_block(
                        frozen, arm, item["seed"], replicate, timed, rng_state, watchdog
                    )
                    if arm == "iid":
                        iid_hats[replicate] = block["hat_mu"]
                    else:
                        cycle_hats[replicate] = block["hat_mu"]
                    clocks[arm] = block
                    append_jsonl(
                        JSONL_OUT,
                        {
                            "stage": "replicate",
                            "position_index": position_index,
                            "fixture_seed": item["seed"],
                            "fixture_digest": frozen["digest"],
                            "replicate_index": replicate,
                            "arm": arm,
                            "timed": timed,
                            "completed_evaluations_total": block["completed_evaluations_total"],
                            "coverage": block["coverage"],
                            "hat_mu": block["hat_mu"],
                            "wall_seconds": block["wall_seconds"],
                            "process_time_seconds": block["process_time_seconds"],
                            "psutil_user_seconds": block["psutil_user_seconds"],
                            "psutil_system_seconds": block["psutil_system_seconds"],
                            "psutil_user_system_sum_seconds": block[
                                "psutil_user_system_sum_seconds"
                            ],
                        },
                    )
                if timed:
                    wall_a = clocks["iid"]["wall_seconds"]
                    wall_b = clocks["cycle"]["wall_seconds"]
                    cpu_a = clocks["iid"]["process_time_seconds"]
                    cpu_b = clocks["cycle"]["process_time_seconds"]
                    if None in (wall_a, wall_b, cpu_a, cpu_b):
                        raise InvalidCycle("missing_metric")
                    if wall_a <= 0 or cpu_a <= 0:
                        raise InvalidCycle("missing_metric")
                    wall_ratios.append(wall_b / wall_a)
                    cpu_ratios.append(cpu_b / cpu_a)
            stats = process_position_replicates(mu, iid_hats, cycle_hats)
            stats["timed_wall_ratios"] = wall_ratios
            stats["timed_cpu_ratios"] = cpu_ratios
            position_rows.append(stats)
            append_jsonl(
                JSONL_OUT,
                {
                    "stage": "position_summary",
                    "position_index": position_index,
                    "fixture_seed": item["seed"],
                    "fixture_digest": frozen["digest"],
                    "mse_iid": stats["mse_iid"],
                    "mse_cycle": stats["mse_cycle"],
                    "coverage_descriptive": True,
                },
            )

        check_watchdog(watchdog, "summary")
        summary = summarize(position_rows)
        check_watchdog(watchdog, "summary")
        report = {
            "integrity": "PASS",
            "n_positions": N_POSITIONS,
            "invalid_reason": None,
            **summary,
            "cannot_claim": [
                "Macondo strength",
                "champion/default change",
                "bag-cycle replaces IID in production",
                "EX-239 reversal",
                "MAGPIE coupled shuffled residual tested",
                "MAGPIE implementation fully tested",
            ],
            "provenance": provenance_payload,
            "elapsed_wall_s": time.monotonic() - watchdog["start"],
        }
        check_watchdog(watchdog, "summary")
        write_md(summary["verdict"], report)
        append_jsonl(JSONL_OUT, {"stage": "summary", **{k: v for k, v in report.items() if k != "provenance"}, "provenance": provenance_payload})
        return {"status": summary["verdict"], "md": str(MD_OUT), "jsonl": str(JSONL_OUT)}
    except IncompleteCycle as exc:
        elapsed = time.monotonic() - watchdog["start"]
        payload = {"elapsed_wall_s": elapsed, "stop_stage": exc.stage, "integrity": "INCOMPLETE"}
        write_md("INCOMPLETE", payload)
        append_jsonl(JSONL_OUT, {"stage": "incomplete", **payload})
        return {"status": "INCOMPLETE", "stop_stage": exc.stage, "elapsed_wall_s": elapsed}
    except InvalidCycle as exc:
        elapsed = time.monotonic() - watchdog["start"]
        payload = {
            "invalid_reason": exc.reason,
            "integrity": "INVALID",
            "verdict": "INVALID",
            "elapsed_wall_s": elapsed,
            "n_positions": None,
        }
        write_md("INVALID", payload)
        append_jsonl(JSONL_OUT, {"stage": "invalid", **payload})
        return {"status": "INVALID", "invalid_reason": exc.reason}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args(argv)
    if args.validate_only and args.execute:
        print("refuse --execute: --validate-only is also set", file=sys.stderr)
        return 2
    if args.execute:
        print(json.dumps(execute(), indent=2))
        return 0
    print(json.dumps(validate_only(), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
