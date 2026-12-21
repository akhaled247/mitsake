"""Serial top-two IDS + GK16 BAI frozen-position screen (preregistered runner).

Default invocation is validate-only and writes no result files.
--execute is an explicit opt-in for a later session after math/validation
review of the independent BAI findings. This module does not collect data
unless --execute is passed alone.

Prereg:
ai-vault-scrabble/AI_Vault/session_checkpoints/2026-12-11-serial-bai-top-two-ids-gk16-preregistration.md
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
from pathlib import Path

import psutil

PACKAGE = Path(__file__).resolve().parents[1]
REPO = PACKAGE.parent
if str(PACKAGE) not in sys.path:
    sys.path.insert(0, str(PACKAGE))

CHECKPOINT_DIR = REPO / "ai-vault-scrabble" / "AI_Vault" / "session_checkpoints"
PREREG = CHECKPOINT_DIR / "2026-12-11-serial-bai-top-two-ids-gk16-preregistration.md"
JSONL_OUT = CHECKPOINT_DIR / "2026-12-11-serial-bai-top-two-ids-gk16-profile.jsonl"
MD_OUT = CHECKPOINT_DIR / "2026-12-11-serial-bai-top-two-ids-gk16-profile.md"
SEED_REGISTRY = REPO / "docs" / "plan" / "benchmark-seeds.md"
LEXICON_PATH = PACKAGE / "lexicons" / "nwl23.txt"

WORD_COUNT = 196_601
ATTEMPT_SEEDS = tuple(range(12_120_101, 12_120_141))
N_POSITIONS = 12
N_ORACLE_WORLDS = 64
N_TIMED_PAIRS = 5
CANDIDATE_WIDTH = 12
TRIALS = 256
SAMPLE_MINIMUM = 128
SAMPLE_LIMIT = CANDIDATE_WIDTH * TRIALS
RACK_SIZE = 7
PLY_CAP = 40
MIN_LEGAL_ROOTS = 12
ORACLE_RNG_XOR = 0xBA17
SEARCH_RNG_XOR = 0x1D5
BOOTSTRAP_B = 10_000
BOOTSTRAP_SEED = 0
ORACLE_MATRIX_FIELD = "oracle_outcome_matrix"
ORACLE_MATRIX_SHAPE = (CANDIDATE_WIDTH, N_ORACLE_WORLDS)
ORACLE_MATRIX_ROW_ORDER = "frozen_candidate_index"
ORACLE_MATRIX_COL_ORDER = "oracle_world_index"
ORACLE_MATRIX_CELL = "scalar_legacy_depth2_trial_value"
WATCHDOG_S = 21_600.0
PER_DECISION_CAP_MS = 120_000.0
PER_DECISION_CAP_S = PER_DECISION_CAP_MS / 1000.0
MAGPIE_PIN = "39ac9b1bb0818aa910f2323bdcfbead1b8607223"
MACONDO_PIN = "38d54a2"

FORBIDDEN_FIXTURE_SEEDS = (
    frozenset(range(12_110_101, 12_110_141))
    | frozenset(range(7_520_001, 7_520_005))
    | frozenset(range(91_700_101, 91_700_113))
    | frozenset(range(96_000_101, 96_000_121))
    | frozenset(range(96_100_101, 96_100_121))
    | frozenset(range(2_860_101, 2_860_111))
    | frozenset({3_960_001, 20_299_175})
)

PRIVACY_KEY_RE = re.compile(
    r"(board|rack|action|notation|placement|gcg|move_text|word_text)",
    re.IGNORECASE,
)

SHARED_COURT = {
    "candidates": CANDIDATE_WIDTH,
    "trials": TRIALS,
    "rollout_depth": 2,
    "rollout_depth_ms_cap": PER_DECISION_CAP_MS,
    "exact_endgame": False,
    "candidate_pool": "equity_score_union",
    "depth2_inner_eval": "score",
    "depth2_objective": "spread",
    "depth2_transition": "legacy",
    "reply_eval": "max_score",
    "rollout_utility": "legacy",
    "search_parallel_rollouts": False,
}

HASH_PATHS = (
    PREREG,
    Path(__file__).resolve(),
    PACKAGE / "scrabble_native" / "src" / "bai.rs",
    PACKAGE / "scrabble_native" / "src" / "search.rs",
    PACKAGE / "scrabble_native" / "src" / "lib.rs",
    PACKAGE / "scrabble_engine" / "agents.py",
    PACKAGE / "scrabble_engine" / "native_bridge.py",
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
    expected = tuple(range(12_120_101, 12_120_141))
    if seeds != expected:
        errors.append("attempt seed list is not 12120101-12120140 inclusive")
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


def attempt_is_collision(seed: int) -> bool:
    return seed in FORBIDDEN_FIXTURE_SEEDS or seed == 20_299_175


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
        "official_seed_reserved": False,
        "magpie_pin": MAGPIE_PIN,
        "macondo_pin": MACONDO_PIN,
        "sample_minimum": SAMPLE_MINIMUM,
        "sample_limit": SAMPLE_LIMIT,
        "oracle_rng_xor": ORACLE_RNG_XOR,
        "search_rng_xor": SEARCH_RNG_XOR,
        "control_allocator": "uniform",
        "treatment_allocator": "serial_top_two_ids_gk16",
        "terminal_outplay_exact": True,
        "control_worlds": "independent_per_candidate_trial",
        "treatment_worlds": "common_ordinal_among_treatment_arms",
        "math_validation_review_required_before_execute": True,
        "oracle_outcome_matrix_field": ORACLE_MATRIX_FIELD,
        "oracle_outcome_matrix_shape": [CANDIDATE_WIDTH, N_ORACLE_WORLDS],
        "oracle_matrix_row_order": ORACLE_MATRIX_ROW_ORDER,
        "oracle_matrix_col_order": ORACLE_MATRIX_COL_ORDER,
        "oracle_matrix_cell": ORACLE_MATRIX_CELL,
        "nested_oracle_bootstrap_B": BOOTSTRAP_B,
        "nested_oracle_bootstrap_seed": BOOTSTRAP_SEED,
        "nested_oracle_bootstrap_outer": "resample_positions_with_replacement",
        "nested_oracle_bootstrap_inner": "resample_oracle_world_columns_with_replacement",
        "nested_oracle_bootstrap_statistic": (
            "mean_control_minus_treatment_regret_from_resampled_oracle_means"
        ),
        "nested_oracle_bootstrap_reproduction": (
            "For each of B=10000 draws with random.Random(0): sample 12 position "
            "indices with replacement; for each sampled position, sample 64 world "
            "column indices with replacement from oracle_outcome_matrix; recompute "
            "per-root means over those columns; regret uses those means and the "
            "serialized chosen_index lists; percentile CI uses indices "
            "int(0.025*(B-1)) and int(0.975*(B-1)) on the sorted bootstrap means. "
            "Gate functions are unchanged. Matrix rows align to candidate_key_digests "
            "in frozen_candidate_index order; columns are oracle_world_index 0..63."
        ),
    }


def agent_kwargs(allocator: str) -> dict:
    return {**SHARED_COURT, "search_depth2_allocator": allocator}


def oracle_rng(fixture_seed: int) -> random.Random:
    return random.Random(int(fixture_seed) ^ ORACLE_RNG_XOR)


def search_seed(fixture_seed: int) -> int:
    return int(fixture_seed) ^ SEARCH_RNG_XOR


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
            "trie_ensured": False,
            "lexicon_word_count": word_count,
            "integrity_ready": not errors,
            "errors": errors,
        }
    )
    return payload


def native_key(move) -> list[tuple[int, int, int, bool]]:
    from scrabble_engine.tiles import LETTERS

    return [
        (item.row, item.col, LETTERS.index(item.letter), bool(item.is_blank))
        for item in move.placements
    ]


def key_digest(key) -> str:
    encoded = json.dumps(key, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def rust_debug_root_id(key) -> str:
    """Match native `format!("{:?}", placement_identity(play))` without action text."""
    parts = [
        f"({int(row)}, {int(col)}, {int(tile)}, {'true' if blank else 'false'})"
        for row, col, tile, blank in key
    ]
    return "[" + ", ".join(parts) + "]"


def observed_root_id_digests(stats, frozen: dict) -> list[str]:
    expected = list(frozen["candidate_key_digests"])
    observed = [str(value) for value in (getattr(stats, "depth2_candidate_root_ids", []) or [])]
    if observed == expected:
        return expected
    keys = list(frozen["candidate_keys"])
    if observed == [rust_debug_root_id(key) for key in keys]:
        return expected
    raise InvalidCycle("root_identity_mismatch")


def fixture_digest(board: bytes, rack_counts: list[int], unseen, keys) -> str:
    payload = {
        "board": board.hex(),
        "rack_counts": rack_counts,
        "unseen": unseen,
        "candidate_key_digests": [key_digest(key) for key in keys],
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def expand_unseen_pool(unseen: list[tuple[str, int]]) -> list[str]:
    pool: list[str] = []
    for token, count in unseen:
        pool.extend([token] * int(count))
    return pool


def unseen_from_view(view) -> list[tuple[str, int]]:
    return sorted(
        (token, int(count)) for token, count in view.unseen.items() if count
    )


def sample_oracle_world(pool: list[str], rng: random.Random) -> tuple[list[str], list[str]]:
    if len(pool) < RACK_SIZE:
        raise InvalidCycle("oracle_pool_too_small")
    order = list(pool)
    rng.shuffle(order)
    return order[:RACK_SIZE], order[RACK_SIZE:]


def check_watchdog(watchdog: dict, stage: str) -> None:
    if time.monotonic() - watchdog["start"] >= WATCHDOG_S:
        raise IncompleteCycle(stage)


def eligibility_ok(game, lexicon, watchdog: dict | None = None) -> tuple[bool, dict]:
    from scrabble_engine.endgame import bag_empty_exact_eligible
    from scrabble_engine.moves import generate_plays

    if watchdog is not None:
        check_watchdog(watchdog, "fixture_construction")
    opp = 1 - game.turn
    bag_count = len(game.bag)
    opp_rack = len(game.racks[opp])
    side_nonempty = len(game.racks[game.turn]) > 0
    bag_empty_exact = bool(bag_empty_exact_eligible(game))
    meta = {
        "bag_count": bag_count,
        "legal_root_count": None,
        "bag_empty_exact": bag_empty_exact,
        "side_to_move_tiles_nonempty": side_nonempty,
        "opponent_tile_count": opp_rack,
    }
    cheap_ok = (
        not game.over
        and side_nonempty
        and opp_rack == RACK_SIZE
        and bag_count > 0
        and not bag_empty_exact
    )
    if not cheap_ok:
        return False, meta
    if watchdog is not None:
        check_watchdog(watchdog, "fixture_construction")
    legal_root_count = len(generate_plays(game.board, game.racks[game.turn], lexicon))
    meta["legal_root_count"] = legal_root_count
    return legal_root_count >= MIN_LEGAL_ROOTS, meta


def build_fixture(lexicon, seed: int, watchdog: dict | None = None):
    from scrabble_engine.agents import GreedyAgent
    from scrabble_engine.game import Game

    if watchdog is not None:
        check_watchdog(watchdog, "fixture_construction")
    game = Game.new(lexicon, seed=seed)
    greedy = GreedyAgent()
    for _ in range(PLY_CAP):
        if watchdog is not None:
            check_watchdog(watchdog, "fixture_construction")
        ok, meta = eligibility_ok(game, lexicon, watchdog)
        if ok:
            return game, meta
        if game.over:
            break
        view = game.public_view(game.turn)
        game.apply(greedy.choose(view))
    ok, meta = eligibility_ok(game, lexicon, watchdog)
    if ok:
        return game, meta
    return None, meta


def freeze_roots(game, lexicon, watchdog: dict | None = None) -> dict:
    from scrabble_engine.agents import _rank_search_candidates
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.native_bridge import _ensure_trie, _rack_counts, pack_board_cells

    if watchdog is not None:
        check_watchdog(watchdog, "fixture_freeze")
    _ensure_trie(lexicon)
    view = game.public_view(game.turn)
    plays = generate_plays(game.board, game.racks[game.turn], lexicon)
    ranked = _rank_search_candidates(
        plays, view, candidates=CANDIDATE_WIDTH, candidate_pool="equity_score_union"
    )
    frozen_moves = ranked[:CANDIDATE_WIDTH]
    if len(frozen_moves) != CANDIDATE_WIDTH:
        raise InvalidCycle("root_width_mismatch")
    keys = [native_key(move) for move in frozen_moves]
    unseen = unseen_from_view(view)
    board = pack_board_cells(game.board)
    rack_counts = _rack_counts(game.racks[game.turn])
    payload = {
        "board": board,
        "rack_counts": rack_counts,
        "unseen": unseen,
        "candidate_keys": keys,
        "candidate_key_digests": [key_digest(key) for key in keys],
        "pool": expand_unseen_pool(unseen),
        "digest": fixture_digest(board, rack_counts, unseen, keys),
        "lexicon": lexicon,
        "view": view,
        "game": game,
    }
    if watchdog is not None:
        check_watchdog(watchdog, "fixture_freeze")
    return payload


def evaluate_oracle_cell(frozen: dict, candidate_key, rack: list[str], draw_order: list[str], rng_state) -> float:
    import scrabble_native

    try:
        value, complete = scrabble_native.diagnostic_legacy_depth2_trial_value_fixed_draw(
            frozen["board"],
            frozen["rack_counts"],
            frozen["unseen"],
            list(rack),
            list(draw_order),
            candidate_key,
            rng_state,
        )
    except ValueError as exc:
        raise InvalidCycle(f"oracle_wrapper:{exc}") from exc
    if not complete or not math.isfinite(value):
        raise InvalidCycle("missing_or_nonfinite_oracle_v")
    return float(value)


def oracle_matrix(frozen: dict, fixture_seed: int, watchdog: dict) -> list[list[float]]:
    rng = oracle_rng(fixture_seed)
    rng_state = rng.getstate()
    worlds = [sample_oracle_world(frozen["pool"], rng) for _ in range(N_ORACLE_WORLDS)]
    matrix: list[list[float]] = []
    for key in frozen["candidate_keys"]:
        check_watchdog(watchdog, "oracle")
        row: list[float] = []
        for rack, draw_order in worlds:
            row.append(evaluate_oracle_cell(frozen, key, rack, draw_order, rng_state))
        matrix.append(row)
    if any(not math.isfinite(v) for row in matrix for v in row):
        raise InvalidCycle("missing_or_nonfinite_oracle_v")
    if len(matrix) != CANDIDATE_WIDTH or any(len(row) != N_ORACLE_WORLDS for row in matrix):
        raise InvalidCycle("oracle_shape")
    return matrix


def serialize_oracle_outcome_payload(
    matrix: list[list[float]], candidate_key_digests: list[str]
) -> dict:
    """Scalar 12x64 outcomes plus opaque root digests. No racks/boards/actions/draws."""
    if len(candidate_key_digests) != CANDIDATE_WIDTH:
        raise InvalidCycle("inconsistent_root_width")
    if len(matrix) != CANDIDATE_WIDTH or any(len(row) != N_ORACLE_WORLDS for row in matrix):
        raise InvalidCycle("oracle_shape")
    serialized = [[float(value) for value in row] for row in matrix]
    if any(not math.isfinite(value) for row in serialized for value in row):
        raise InvalidCycle("missing_or_nonfinite_oracle_v")
    return {
        ORACLE_MATRIX_FIELD: serialized,
        "oracle_matrix_shape": [CANDIDATE_WIDTH, N_ORACLE_WORLDS],
        "oracle_matrix_row_order": ORACLE_MATRIX_ROW_ORDER,
        "oracle_matrix_col_order": ORACLE_MATRIX_COL_ORDER,
        "oracle_matrix_cell": ORACLE_MATRIX_CELL,
        "candidate_key_digests": list(candidate_key_digests),
    }


def load_oracle_outcome_matrix(row: dict) -> list[list[float]]:
    if row.get("oracle_matrix_row_order") != ORACLE_MATRIX_ROW_ORDER:
        raise InvalidCycle("oracle_matrix_row_order")
    if row.get("oracle_matrix_col_order") != ORACLE_MATRIX_COL_ORDER:
        raise InvalidCycle("oracle_matrix_col_order")
    shape = row.get("oracle_matrix_shape")
    if list(shape) != [CANDIDATE_WIDTH, N_ORACLE_WORLDS]:
        raise InvalidCycle("oracle_shape")
    matrix = row.get(ORACLE_MATRIX_FIELD)
    if not isinstance(matrix, list):
        raise InvalidCycle("oracle_shape")
    loaded = [[float(value) for value in row_values] for row_values in matrix]
    if len(loaded) != CANDIDATE_WIDTH or any(len(row) != N_ORACLE_WORLDS for row in loaded):
        raise InvalidCycle("oracle_shape")
    if any(not math.isfinite(value) for row in loaded for value in row):
        raise InvalidCycle("missing_or_nonfinite_oracle_v")
    digests = row.get("candidate_key_digests")
    if not isinstance(digests, list) or len(digests) != CANDIDATE_WIDTH:
        raise InvalidCycle("inconsistent_root_width")
    return loaded


def positions_from_jsonl_rows(rows: list[dict]) -> list[dict]:
    """Rebuild nested-oracle bootstrap inputs from serialized JSONL only."""
    oracle_by_pos: dict[int, list[list[float]]] = {}
    timed_by_pos: dict[int, list[dict]] = {}
    summary_by_pos: dict[int, dict] = {}
    for row in rows:
        stage = row.get("stage")
        if stage == "oracle":
            oracle_by_pos[int(row["position_index"])] = load_oracle_outcome_matrix(row)
        elif stage == "timed":
            timed_by_pos.setdefault(int(row["position_index"]), []).append(row)
        elif stage == "position_summary":
            summary_by_pos[int(row["position_index"])] = row
    if sorted(oracle_by_pos) != list(range(N_POSITIONS)):
        raise InvalidCycle("n_lt_12")
    positions: list[dict] = []
    for index in range(N_POSITIONS):
        matrix = oracle_by_pos[index]
        control_chosen: list[int] = []
        treatment_chosen: list[int] = []
        for block in timed_by_pos.get(index, []):
            chosen = int(block["chosen_index"])
            if block["arm"] == "control":
                control_chosen.append(chosen)
            else:
                treatment_chosen.append(chosen)
        summary = summary_by_pos[index]
        means = oracle_means(matrix)
        delta = position_regret(means, control_chosen) - position_regret(
            means, treatment_chosen
        )
        positions.append(
            {
                "oracle_matrix": matrix,
                "control_chosen": control_chosen,
                "treatment_chosen": treatment_chosen,
                "trial_ratio": float(summary["trial_ratio"]),
                "wall_ratio": float(summary["wall_ratio"]),
                "cpu_ratio": float(summary["cpu_ratio"]),
                "delta": delta,
            }
        )
    return positions


def oracle_means(matrix: list[list[float]], world_indices: list[int] | None = None) -> list[float]:
    indices = world_indices if world_indices is not None else list(range(N_ORACLE_WORLDS))
    means: list[float] = []
    for row in matrix:
        if not indices:
            raise InvalidCycle("empty_oracle")
        acc = sum(row[i] for i in indices) / len(indices)
        if not math.isfinite(acc):
            raise InvalidCycle("missing_or_nonfinite_oracle_v")
        means.append(acc)
    return means


def argmax_index(values: list[float]) -> int:
    best = 0
    for index, value in enumerate(values):
        if value > values[best]:
            best = index
    return best


def arm_order(timed_index: int) -> tuple[str, str]:
    if timed_index % 2 == 0:
        return "control", "treatment"
    return "treatment", "control"


def _privacy_text_forbidden(text: str) -> bool:
    lowered = text.lower()
    return any(token in lowered for token in ("rack=", "board=", "play "))


def assert_privacy(row: dict, path: str = "") -> None:
    for key, value in row.items():
        loc = f"{path}.{key}" if path else key
        if PRIVACY_KEY_RE.search(str(key)):
            raise InvalidCycle(f"privacy_key:{loc}")
        if isinstance(value, dict):
            assert_privacy(value, loc)
        elif isinstance(value, list):
            for item in value:
                if isinstance(item, dict):
                    assert_privacy(item, loc)
                elif isinstance(item, str) and _privacy_text_forbidden(item):
                    raise InvalidCycle(f"privacy_value:{loc}")
        elif isinstance(value, str) and _privacy_text_forbidden(value):
            raise InvalidCycle(f"privacy_value:{loc}")


def empty_clocks() -> dict:
    return {
        "wall_seconds": None,
        "process_time_seconds": None,
        "psutil_user_system_sum_seconds": None,
    }


def run_decision(frozen: dict, allocator: str, fixture_seed: int, timed: bool, watchdog: dict) -> dict:
    from scrabble_engine.agents import SearchAgent

    check_watchdog(watchdog, f"arm_{allocator}")
    os.environ["SCRABBLE_ENGINE"] = "rust"
    agent = SearchAgent(seed=search_seed(fixture_seed), **agent_kwargs(allocator))
    pinned_keys = list(frozen["candidate_keys"])
    if len(pinned_keys) != CANDIDATE_WIDTH:
        raise InvalidCycle("inconsistent_root_width")
    agent.diagnostic_fixed_root_keys = pinned_keys
    view = frozen["view"]
    proc = psutil.Process()
    wall_start = cpu_start = None
    psutil_start = None
    if timed:
        wall_start = time.perf_counter()
        cpu_start = time.process_time()
        times = proc.cpu_times()
        psutil_start = float(times.user) + float(times.system)
    move = agent.choose(view)
    clocks = empty_clocks()
    if timed:
        times = proc.cpu_times()
        clocks = {
            "wall_seconds": time.perf_counter() - wall_start,
            "process_time_seconds": time.process_time() - cpu_start,
            "psutil_user_system_sum_seconds": float(times.user) + float(times.system) - psutil_start,
        }
        if any(
            clocks[name] is None or not math.isfinite(clocks[name]) or clocks[name] <= 0
            for name in clocks
        ):
            raise InvalidCycle("missing_or_nonfinite_clock")
        if clocks["wall_seconds"] >= PER_DECISION_CAP_S:
            clocks["cap_hit"] = True
    stats = agent.last_stats
    if stats is None:
        raise InvalidCycle("missing_search_stats")
    chosen_key = native_key(move)
    try:
        chosen_index = frozen["candidate_keys"].index(chosen_key)
    except ValueError as exc:
        raise InvalidCycle("chosen_root_not_in_frozen_set") from exc
    visits = list(getattr(stats, "depth2_candidate_visits", []) or [])
    root_id_digests = observed_root_id_digests(stats, frozen)
    if len(visits) != CANDIDATE_WIDTH or len(root_id_digests) != CANDIDATE_WIDTH:
        raise InvalidCycle("inconsistent_root_width")
    if root_id_digests != list(frozen["candidate_key_digests"]):
        raise InvalidCycle("root_identity_mismatch")
    selected = getattr(stats, "depth2_selected_candidate_index", None)
    if selected is not None and int(selected) != chosen_index:
        raise InvalidCycle("selected_index_mismatch")
    stop = str(getattr(stats, "bai_stop_reason", "") or "")
    folded = int(getattr(stats, "bai_samples_folded", 0) or 0)
    full_bai = int(getattr(stats, "bai_trials_full", 0) or 0)
    scheduled = int(getattr(stats, "bai_samples_scheduled", 0) or 0)
    fallback = int(getattr(stats, "bai_trials_fallback", 0) or 0)
    full_trials = int(getattr(stats, "depth2_trials_full", 0) or 0)
    cap_hit = bool(getattr(stats, "depth2_cap_hit", False)) or bool(clocks.get("cap_hit"))
    if allocator == "serial_top_two_ids_gk16":
        if stop not in {"gk16", "budget", "deadline", "trial_error"}:
            raise InvalidCycle("missing_bai_stop_reason")
        if folded != full_bai:
            raise InvalidCycle("treatment_folded_incomplete")
        if stop == "trial_error":
            raise InvalidCycle("trial_error")
        if stop == "deadline" and not cap_hit:
            raise InvalidCycle("trial_error_recorded_as_deadline")
        full_trials = full_bai
    row = {
        "allocator": allocator,
        "timed": timed,
        "chosen_index": chosen_index,
        "chosen_key_digest": key_digest(chosen_key),
        "full_trials": full_trials,
        "bai_samples_scheduled": scheduled,
        "bai_samples_folded": folded,
        "bai_trials_full": full_bai,
        "bai_trials_fallback": fallback,
        "bai_stop_reason": stop,
        "cap_hit": cap_hit,
        "visit_count": len(visits),
        "root_id_digests": root_id_digests,
        **{k: v for k, v in clocks.items() if k != "cap_hit"},
    }
    return row


def _geomean(values: list[float]) -> float:
    if not values or any(v <= 0 or not math.isfinite(v) for v in values):
        raise InvalidCycle("geomean_requires_positive_finite_values")
    return math.exp(sum(math.log(v) for v in values) / len(values))


def percentile_ci(boots: list[float]) -> tuple[float, float]:
    ordered = sorted(boots)
    lo_i = int(0.025 * (BOOTSTRAP_B - 1))
    hi_i = int(0.975 * (BOOTSTRAP_B - 1))
    return ordered[lo_i], ordered[hi_i]


def position_cost_ratio(treatment_values: list[float], control_values: list[float]) -> float:
    if len(treatment_values) != N_TIMED_PAIRS or len(control_values) != N_TIMED_PAIRS:
        raise InvalidCycle("timed_block_mismatch")
    if any(not math.isfinite(v) or v <= 0 for v in treatment_values + control_values):
        raise InvalidCycle("missing_or_nonfinite_metric")
    control_mean = sum(control_values) / len(control_values)
    treatment_mean = sum(treatment_values) / len(treatment_values)
    if control_mean <= 0:
        raise InvalidCycle("missing_or_nonfinite_metric")
    return treatment_mean / control_mean


def position_regret(means: list[float], chosen_indices: list[int]) -> float:
    star = argmax_index(means)
    if any(index < 0 or index >= len(means) for index in chosen_indices):
        raise InvalidCycle("chosen_index_oob")
    regrets = [means[star] - means[index] for index in chosen_indices]
    if any(not math.isfinite(value) for value in regrets):
        raise InvalidCycle("missing_or_nonfinite_metric")
    return sum(regrets) / len(regrets)


def bootstrap_summary(positions: list[dict]) -> dict:
    if len(positions) != N_POSITIONS:
        raise InvalidCycle("n_lt_12")
    rng = random.Random(BOOTSTRAP_SEED)
    n = len(positions)
    delta_point = sum(p["delta"] for p in positions) / n
    trial_point = _geomean([p["trial_ratio"] for p in positions])
    wall_point = _geomean([p["wall_ratio"] for p in positions])
    cpu_point = _geomean([p["cpu_ratio"] for p in positions])
    delta_boots: list[float] = []
    trial_boots: list[float] = []
    wall_boots: list[float] = []
    cpu_boots: list[float] = []
    for _ in range(BOOTSTRAP_B):
        sample_idx = [rng.randrange(n) for _ in range(n)]
        deltas: list[float] = []
        trial_ratios: list[float] = []
        wall_ratios: list[float] = []
        cpu_ratios: list[float] = []
        for index in sample_idx:
            pos = positions[index]
            world_idx = [rng.randrange(N_ORACLE_WORLDS) for _ in range(N_ORACLE_WORLDS)]
            means = oracle_means(pos["oracle_matrix"], world_idx)
            r_control = position_regret(means, pos["control_chosen"])
            r_treatment = position_regret(means, pos["treatment_chosen"])
            deltas.append(r_control - r_treatment)
            trial_ratios.append(pos["trial_ratio"])
            wall_ratios.append(pos["wall_ratio"])
            cpu_ratios.append(pos["cpu_ratio"])
        delta_boots.append(sum(deltas) / n)
        trial_boots.append(_geomean(trial_ratios))
        wall_boots.append(_geomean(wall_ratios))
        cpu_boots.append(_geomean(cpu_ratios))
    d_lo, d_hi = percentile_ci(delta_boots)
    t_lo, t_hi = percentile_ci(trial_boots)
    w_lo, w_hi = percentile_ci(wall_boots)
    c_lo, c_hi = percentile_ci(cpu_boots)
    cost = {
        "folded_full_trial": (trial_point, t_lo, t_hi),
        "wall": (wall_point, w_lo, w_hi),
        "cpu": (cpu_point, c_lo, c_hi),
    }
    improvers = [
        name
        for name, (point, _lo, hi) in cost.items()
        if point <= 0.95 and hi < 1.00
    ]
    others_ok = all(
        hi <= 1.05 for name, (_point, _lo, hi) in cost.items() if name not in set(improvers)
    )
    gate_a = delta_point >= -0.5 and d_lo > -1.0
    gate_b = bool(improvers) and others_ok
    verdict = "SUPPORT" if gate_a and gate_b else "NOT_SUPPORTED"
    return {
        "mean_delta": delta_point,
        "delta_ci": [d_lo, d_hi],
        "folded_full_trial_geomean": trial_point,
        "folded_full_trial_ci": [t_lo, t_hi],
        "wall_geomean": wall_point,
        "wall_ci": [w_lo, w_hi],
        "cpu_process_time_geomean": cpu_point,
        "cpu_ci": [c_lo, c_hi],
        "efficiency_improvers": improvers,
        "gate_a": gate_a,
        "gate_b": gate_b,
        "verdict": verdict,
    }


def persistable_decision(row: dict) -> dict:
    return {
        key: row[key]
        for key in (
            "allocator",
            "timed",
            "chosen_index",
            "chosen_key_digest",
            "full_trials",
            "bai_samples_scheduled",
            "bai_samples_folded",
            "bai_trials_full",
            "bai_trials_fallback",
            "bai_stop_reason",
            "cap_hit",
            "visit_count",
            "root_id_digests",
            "wall_seconds",
            "process_time_seconds",
            "psutil_user_system_sum_seconds",
        )
        if key in row
    }


def atomic_write_outputs(rows: list[dict], md_text: str) -> None:
    for row in rows:
        assert_privacy(row)
    jsonl_text = "".join(json.dumps(row, sort_keys=True) + "\n" for row in rows)
    jsonl_tmp = JSONL_OUT.with_suffix(JSONL_OUT.suffix + ".tmp")
    md_tmp = MD_OUT.with_suffix(MD_OUT.suffix + ".tmp")
    try:
        jsonl_tmp.write_text(jsonl_text, encoding="utf-8")
        md_tmp.write_text(md_text, encoding="utf-8")
        md_tmp.replace(MD_OUT)
        jsonl_tmp.replace(JSONL_OUT)
    finally:
        if jsonl_tmp.exists():
            jsonl_tmp.unlink()
        if md_tmp.exists():
            md_tmp.unlink()


def write_md(status: str, payload: dict) -> str:
    lines = [
        "# 2026-12-11 Serial BAI (top-two IDS + GK16) frozen-position profile",
        "",
        f"status: {status}",
    ]
    if status == "INCOMPLETE":
        lines.extend(
            [
                f"elapsed_wall_s: {payload.get('elapsed_wall_s')}",
                f"stop_stage: {payload.get('stop_stage')}",
                "",
                "No regret, cost-ratio, or joint-gate numbers. Incomplete positions were not peeked into the mean.",
            ]
        )
    else:
        for key in (
            "invalid_reason",
            "verdict",
            "integrity",
            "n_positions",
            "mean_delta",
            "delta_ci",
            "folded_full_trial_geomean",
            "folded_full_trial_ci",
            "wall_geomean",
            "wall_ci",
            "cpu_process_time_geomean",
            "cpu_ci",
        ):
            if key in payload and payload[key] is not None:
                lines.append(f"{key}: {payload[key]}")
        lines.append(
            "oracle_outcome_matrix: 12 roots x 64 worlds; "
            f"rows={ORACLE_MATRIX_ROW_ORDER} aligned to candidate_key_digests; "
            f"cols={ORACLE_MATRIX_COL_ORDER} 0..63; cells={ORACLE_MATRIX_CELL} only"
        )
        lines.append(
            f"nested_oracle_bootstrap: B={BOOTSTRAP_B} seed={BOOTSTRAP_SEED}; "
            "outer resample positions with replacement; inner resample world columns "
            "of oracle_outcome_matrix with replacement; percentile CI on mean delta "
            "from resampled oracle means; gate functions unchanged"
        )
        cannot = payload.get("cannot_claim") or []
        if cannot:
            lines.append("cannot_claim: " + "; ".join(cannot))
    return "\n".join(lines) + "\n"


def execute() -> dict:
    from scrabble_engine.lexicon import get_cached_lexicon

    watchdog = {"start": time.monotonic()}
    if JSONL_OUT.exists() or MD_OUT.exists():
        return {
            "status": "INVALID",
            "invalid_reason": "refusing to overwrite result files",
            "wrote_artifacts": False,
        }

    rows: list[dict] = []
    try:
        errors = seed_exclusion_errors()
        if errors:
            raise InvalidCycle("; ".join(errors))
        lex = get_cached_lexicon(str(LEXICON_PATH.resolve()))
        if len(lex) != WORD_COUNT:
            raise InvalidCycle(f"lexicon word count {len(lex)} != {WORD_COUNT}")
        provenance_payload = provenance()
        fixtures = []
        for seed in ATTEMPT_SEEDS:
            check_watchdog(watchdog, "fixture_construction")
            if attempt_is_collision(seed):
                rows.append({"stage": "fixture_skip", "fixture_seed": seed, "reason": "collision"})
                continue
            game, meta = build_fixture(lex, seed, watchdog)
            if game is None:
                rows.append({"stage": "fixture_skip", "fixture_seed": seed, "eligibility": meta})
                continue
            frozen = freeze_roots(game, lex, watchdog)
            fixtures.append({"seed": seed, "frozen": frozen, "eligibility": meta})
            rows.append(
                {
                    "stage": "fixture_frozen",
                    "fixture_seed": seed,
                    "fixture_digest": frozen["digest"],
                    "candidate_key_digests": frozen["candidate_key_digests"],
                    "eligibility": meta,
                }
            )
            if len(fixtures) == N_POSITIONS:
                break
        if len(fixtures) < N_POSITIONS:
            raise InvalidCycle("n_lt_12")

        position_rows: list[dict] = []
        invalid_positions: list[str] = []
        for position_index, item in enumerate(fixtures):
            check_watchdog(watchdog, "oracle")
            frozen = item["frozen"]
            matrix = oracle_matrix(frozen, item["seed"], watchdog)
            means = oracle_means(matrix)
            rows.append(
                {
                    "stage": "oracle",
                    "position_index": position_index,
                    "fixture_seed": item["seed"],
                    "fixture_digest": frozen["digest"],
                    "oracle_mu": means,
                    **serialize_oracle_outcome_payload(
                        matrix, frozen["candidate_key_digests"]
                    ),
                }
            )
            warmup = run_decision(frozen, "uniform", item["seed"], False, watchdog)
            rows.append(
                {
                    "stage": "warmup",
                    "position_index": position_index,
                    "fixture_seed": item["seed"],
                    "fixture_digest": frozen["digest"],
                    **persistable_decision(warmup),
                }
            )
            if warmup["cap_hit"]:
                invalid_positions.append(f"warmup_cap_{item['seed']}")
                continue
            control_chosen: list[int] = []
            treatment_chosen: list[int] = []
            control_full: list[float] = []
            treatment_full: list[float] = []
            control_wall: list[float] = []
            treatment_wall: list[float] = []
            control_cpu: list[float] = []
            treatment_cpu: list[float] = []
            position_invalid = False
            for timed_index in range(N_TIMED_PAIRS):
                for arm in arm_order(timed_index):
                    allocator = "uniform" if arm == "control" else "serial_top_two_ids_gk16"
                    block = run_decision(frozen, allocator, item["seed"], True, watchdog)
                    rows.append(
                        {
                            "stage": "timed",
                            "position_index": position_index,
                            "fixture_seed": item["seed"],
                            "fixture_digest": frozen["digest"],
                            "timed_index": timed_index,
                            "arm": arm,
                            **persistable_decision(block),
                        }
                    )
                    if block["cap_hit"]:
                        position_invalid = True
                    if arm == "control":
                        control_chosen.append(block["chosen_index"])
                        control_full.append(float(block["full_trials"]))
                        control_wall.append(float(block["wall_seconds"]))
                        control_cpu.append(float(block["process_time_seconds"]))
                    else:
                        treatment_chosen.append(block["chosen_index"])
                        treatment_full.append(float(block["full_trials"]))
                        treatment_wall.append(float(block["wall_seconds"]))
                        treatment_cpu.append(float(block["process_time_seconds"]))
            if position_invalid:
                invalid_positions.append(f"cap_{item['seed']}")
                continue
            trial_ratio = position_cost_ratio(treatment_full, control_full)
            wall_ratio = position_cost_ratio(treatment_wall, control_wall)
            cpu_ratio = position_cost_ratio(treatment_cpu, control_cpu)
            r_control = position_regret(means, control_chosen)
            r_treatment = position_regret(means, treatment_chosen)
            delta = r_control - r_treatment
            position_rows.append(
                {
                    "oracle_matrix": matrix,
                    "control_chosen": control_chosen,
                    "treatment_chosen": treatment_chosen,
                    "trial_ratio": trial_ratio,
                    "wall_ratio": wall_ratio,
                    "cpu_ratio": cpu_ratio,
                    "delta": delta,
                }
            )
            rows.append(
                {
                    "stage": "position_summary",
                    "position_index": position_index,
                    "fixture_seed": item["seed"],
                    "fixture_digest": frozen["digest"],
                    "delta": delta,
                    "trial_ratio": trial_ratio,
                    "wall_ratio": wall_ratio,
                    "cpu_ratio": cpu_ratio,
                }
            )

        if invalid_positions:
            raise InvalidCycle("position_invalid:" + ",".join(invalid_positions))
        check_watchdog(watchdog, "summary")
        summary = bootstrap_summary(position_rows)
        report = {
            "stage": "summary",
            "integrity": "PASS",
            "n_positions": N_POSITIONS,
            "invalid_reason": None,
            **summary,
            "cannot_claim": [
                "Macondo/SIMMING strength",
                "champion/default change",
                "Moves/Sec",
                "heuristic score_rate",
                "matched-world CRN vs uniform",
                "PAC/coverage from delta",
            ],
            "provenance": provenance_payload,
            "elapsed_wall_s": time.monotonic() - watchdog["start"],
        }
        rows.append(report)
        CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
        atomic_write_outputs(rows, write_md(summary["verdict"], report))
        return {
            "status": summary["verdict"],
            "md": str(MD_OUT),
            "jsonl": str(JSONL_OUT),
            "wrote_artifacts": True,
        }
    except IncompleteCycle as exc:
        elapsed = time.monotonic() - watchdog["start"]
        payload = {
            "stage": "incomplete",
            "elapsed_wall_s": elapsed,
            "stop_stage": exc.stage,
            "integrity": "INCOMPLETE",
        }
        rows.append(payload)
        CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
        atomic_write_outputs(rows, write_md("INCOMPLETE", payload))
        return {
            "status": "INCOMPLETE",
            "stop_stage": exc.stage,
            "elapsed_wall_s": elapsed,
            "wrote_artifacts": True,
        }
    except InvalidCycle as exc:
        elapsed = time.monotonic() - watchdog["start"]
        payload = {
            "stage": "invalid",
            "invalid_reason": exc.reason,
            "integrity": "INVALID",
            "verdict": "INVALID",
            "elapsed_wall_s": elapsed,
            "n_positions": None,
        }
        rows.append(payload)
        CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
        atomic_write_outputs(rows, write_md("INVALID", payload))
        return {
            "status": "INVALID",
            "invalid_reason": exc.reason,
            "wrote_artifacts": True,
        }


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
