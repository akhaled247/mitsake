"""One-shot M828 real-position diagnostic for M827 cross-fitted controls."""
from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
MITSake = REPO / "mitsake"
EXP = Path(__file__).resolve().parent
PREREG = EXP / "M-828_real_position_crossfit_preregistration.md"
FREEZE = EXP / "M-828_source_freeze.json"
POSITIONS = EXP / "M-828_positions.json"
PROGRESS = EXP / "M-828_progress.jsonl"
RESULT = EXP / "M-828_results.json"
MANIFEST = EXP / "M-828_manifest.json"
SEEDS = range(8280101, 8280201)
QUOTAS = {"low": 0, "medium": 0, "high": 0}
CAP_TOTAL, CAP_ROOT = 300.0, 75.0
FEATURES = 4

sys.path.insert(0, str(MITSake))
sys.path.insert(0, str(MITSake / "scripts"))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                  ensure_ascii=True).encode("ascii")).hexdigest()


def atomic(path: Path, value) -> None:
    temp = path.with_name(path.name + f".{__import__('os').getpid()}.tmp")
    temp.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temp.replace(path)


def band(count: int):
    if 12 <= count <= 99:
        return "low"
    if 100 <= count <= 299:
        return "medium"
    if count >= 300:
        return "high"
    return None


class Capture:
    def __init__(self, game, seed: int):
        self.game, self.seed, self.row = game, seed, None

    def choose(self, view):
        if self.row is None and len(view.rack) == 7 and view.opponent_rack_size > 0 and 1 <= view.bag_count <= 20:
            from scrabble_engine.moves import generate_plays
            legal = generate_plays(view.board, view.rack, view.lexicon)
            group = band(len(legal))
            if group:
                player = int(view.player)
                rack_sizes = [0, 0]
                rack_sizes[player], rack_sizes[1 - player] = len(view.rack), int(view.opponent_rack_size)
                self.row = {
                    "seed": self.seed, "turn_index": len(self.game.history), "player": player,
                    "scores_before": list(view.scores),
                    "consecutive_zeros_before": int(self.game.consecutive_zeros),
                    "board_before": ["".join("." if c is None else c.token() for c in line)
                                     for line in view.board.grid],
                    "acting_rack_before": sorted(t.token() for t in view.rack),
                    "rack_sizes_before": rack_sizes, "bag_count_before": int(view.bag_count),
                    "legal_move_count": len(legal), "branch_band": group,
                    "public_history": [{"player": int(h["player"]), "notation": str(h["notation"]),
                                        "score": int(h["score"]), "scores": list(h["scores"])}
                                       for h in self.game.history],
                }
        from scrabble_engine.agents import RandomAgent
        if not hasattr(self, "delegates"):
            self.delegates = [RandomAgent(seed=self.seed * 2 + seat, mode="plays")
                              for seat in range(2)]
        return self.delegates[int(view.player)].choose(view)


def collect(lexicon):
    from scrabble_engine.game import Game, play_match
    quotas = dict(QUOTAS)
    roots, attempted = [], []
    for seed in SEEDS:
        rows = Capture(Game.new(lexicon, seed=seed), seed)
        game = rows.game
        play_match(game, lambda _player: rows, max_turns=120)
        if not game.over:
            raise RuntimeError(f"capture game {seed} did not terminate")
        game.assert_tile_invariant()
        row = rows.row
        if row is not None and quotas[row["branch_band"]] < 2:
            roots.append(row)
            quotas[row["branch_band"]] += 1
        attempted.append({"seed": seed, "terminal": True, "plies": len(game.history),
                          "eligible": row is not None,
                          "accepted": bool(row is not None and roots and roots[-1] is row)})
        if all(n == 2 for n in quotas.values()):
            break
    return {"status": "CAPTURED" if all(n == 2 for n in quotas.values()) else "CAPTURE_SHORTFALL",
            "seed_frame": [SEEDS.start, SEEDS.stop - 1], "games_attempted": attempted,
            "branch_quotas": quotas, "roots": roots}


def root_context(row, lexicon):
    from scrabble_engine.board import Board
    from scrabble_engine.game import PublicView
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.native_bridge import native_rank_search_candidates
    from scrabble_engine.agents import _rank_search_candidates
    from scrabble_engine.tiles import Tile
    from m377_paired_sequential_move_identification import _board, _rack, _public_unseen, _placements_key

    board, rack = _board(row["board_before"]), _rack(row["acting_rack_before"])
    player = int(row["player"])
    opp_size = int(row["rack_sizes_before"][1 - player])
    unseen = _public_unseen(row["board_before"], rack)
    if sum(unseen.values()) != opp_size + int(row["bag_count_before"]):
        raise ValueError("public unseen-tile accounting mismatch")
    view = PublicView(board, rack, unseen, opp_size, int(row["bag_count_before"]),
                      tuple(row["scores_before"]), player, lexicon, "wespa_double",
                      int(row["consecutive_zeros_before"]))
    py_moves = generate_plays(board, rack, lexicon)
    candidates = _rank_search_candidates(py_moves, view, candidates=12,
                                         candidate_pool="equity_score_union")[:12]
    native = native_rank_search_candidates(view, candidates=12,
                                           candidate_pool="equity_score_union")[:12]
    if [_placements_key(m) for m in candidates] != [_placements_key(m) for m in native]:
        raise RuntimeError("native/Python top-12 support mismatch")
    if len(candidates) != 12 or len({_placements_key(m) for m in candidates}) != 12:
        raise RuntimeError("candidate support is not 12 unique legal actions")
    keys = {_placements_key(m) for m in py_moves}
    if any(_placements_key(m) not in keys for m in candidates):
        raise RuntimeError("candidate is not legal")
    return view, candidates, [token for token, n in sorted(unseen.items()) for _ in range(n)], opp_size


def tile_features(token: str):
    from scrabble_engine.tiles import LETTER_VALUES
    blank = token == "?"
    face = 0 if blank else LETTER_VALUES[token.upper()]
    vowel = int(not blank and token.upper() in "AEIOU")
    high = int(not blank and token.upper() not in "AEIOU" and face >= 4)
    return (face, vowel, int(blank), high)


def exact_moments(unseen, rack_size):
    vectors = [tile_features(t) for t in unseen]
    n, N = rack_size, len(vectors)
    means, scales = [], []
    for j in range(FEATURES):
        popmean = sum(row[j] for row in vectors) / N
        popvar = sum((row[j] - popmean) ** 2 for row in vectors) / N
        means.append(n * popmean)
        variance = n * (N - n) / (N - 1) * popvar if N > 1 else 0.0
        scales.append(math.sqrt(variance) if variance > 1e-15 else 1.0)
    return means, scales


def check_exact_moments():
    import itertools
    tiny = ["A", "E", "?", "Q", "B"]
    n = 2
    means, scales = exact_moments(tiny, n)
    samples = [[sum(tile_features(t)[j] for t in rack) for j in range(FEATURES)]
               for rack in itertools.combinations(tiny, n)]
    for j in range(FEATURES):
        expected_mean = statistics.fmean(row[j] for row in samples)
        expected_var = statistics.fmean((row[j] - expected_mean) ** 2 for row in samples)
        if abs(means[j] - expected_mean) > 1e-12 or abs(scales[j] ** 2 - expected_var) > 1e-12:
            raise AssertionError("finite-population feature moments failed exhaustive check")


def solve(a, b):
    n = len(b)
    aug = [list(a[i]) + [b[i]] for i in range(n)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(aug[r][col]))
        if abs(aug[pivot][col]) < 1e-12:
            raise ArithmeticError("singular ridge system")
        aug[col], aug[pivot] = aug[pivot], aug[col]
        d = aug[col][col]
        aug[col] = [v / d for v in aug[col]]
        for row in range(n):
            if row != col:
                f = aug[row][col]
                aug[row] = [x - f * y for x, y in zip(aug[row], aug[col])]
    return [aug[i][-1] for i in range(n)]


def fit(x, y):
    p = FEATURES
    xm = [sum(r[j] for r in x) / len(x) for j in range(p)]
    ym = sum(y) / len(y)
    xc = [[r[j] - xm[j] for j in range(p)] for r in x]
    yc = [v - ym for v in y]
    gram = [[sum(r[i] * r[j] for r in xc) + (1.0 if i == j else 0.0)
             for j in range(p)] for i in range(p)]
    cross = [sum(r[j] * v for r, v in zip(xc, yc)) for j in range(p)]
    return solve(gram, cross)


def crossfit(values, z):
    fold = len(z) // 2
    estimates = []
    for train, test in ((range(0, fold), range(fold, 2 * fold)),
                        (range(fold, 2 * fold), range(0, fold))):
        action_est = []
        for y in values:
            beta = fit([z[i] for i in train], [y[i] for i in train])
            action_est.append(statistics.fmean(y[i] - sum(b * x for b, x in zip(beta, z[i]))
                                                for i in test))
        estimates.append(action_est)
    return [(a + b) / 2.0 for a, b in zip(*estimates)]


def run():
    outputs = (POSITIONS, PROGRESS, RESULT, MANIFEST)
    if any(p.exists() for p in outputs):
        raise FileExistsError("M828 output exists; refusing rerun or overwrite")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    body = dict(frozen)
    digest = body.pop("freeze_sha256", None)
    if digest != canonical(body) or frozen.get("status") != "FROZEN_PRE_CAPTURE":
        raise RuntimeError("M828 source freeze invalid")
    for item in frozen["files"]:
        path = REPO / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or sha(path) != item["sha256"]:
            raise RuntimeError(f"frozen source changed: {item['path']}")
    from scrabble_engine.lexicon import get_cached_lexicon
    check_exact_moments()
    started = time.monotonic()
    lexpath = MITSake / "lexicons" / "nwl23.txt"
    lexicon = get_cached_lexicon(str(lexpath))
    cohort = collect(lexicon)
    atomic(POSITIONS, cohort)
    if cohort["status"] != "CAPTURED":
        return {"experiment": "M828", "status": cohort["status"],
                "branch_quotas": cohort["branch_quotas"], "games_attempted": len(cohort["games_attempted"]),
                "elapsed_seconds": time.monotonic() - started,
                "interpretation": "capture feasibility only; no rollout or strength inference"}
    from m377_paired_sequential_move_identification import _root_context
    from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_values
    results, progress = [], []
    for index, row in enumerate(cohort["roots"]):
        root_started = time.monotonic()
        if time.monotonic() - started >= CAP_TOTAL:
            raise TimeoutError("M828 300-second total cap")
        view, candidates, unseen, opp_size = _root_context(row, lexicon)
        moments, scales = exact_moments(unseen, opp_size)
        # feature-moment sanity check: exact expectation is computed from the finite unseen multiset.
        # Root's identity is carried into seeds, preventing cross-root world reuse.
        rng_seed = int.from_bytes(hashlib.sha256(
            f"M828:{row['seed']}:{row['turn_index']}:{row['player']}".encode()).digest()[:8], "little")
        rng = random.Random(rng_seed)
        from scrabble_engine.tiles import Tile
        worlds, z = [], []
        for world_index in range(320):
            rack = rng.sample(unseen, opp_size)
            eval_seed = int.from_bytes(hashlib.sha256(
                f"M828:evaluator:{rng_seed}:{world_index}".encode()).digest()[:8], "little")
            worlds.append({"rack": [Tile("?", True) if t == "?" else Tile(t) for t in rack],
                           "evaluator_seed": eval_seed})
            f = [sum(tile_features(t)[j] for t in rack) for j in range(FEATURES)]
            z.append([(f[j] - moments[j]) / scales[j] for j in range(FEATURES)])
        if len({(tuple(w["rack"]), w["evaluator_seed"]) for w in worlds}) != 320:
            raise RuntimeError("duplicate worlds")
        from scrabble_engine.m692_public_data import serialize_view
        before = serialize_view(view)
        matrix = native_diagnostic_depth2_trial_values(view, candidates, worlds, transition="legal_state")
        if serialize_view(view) != before:
            raise RuntimeError("public view mutated")
        if len(matrix) != 12 or any(len(r) != 320 for r in matrix):
            raise RuntimeError("batch result shape mismatch")
        if any(not math.isfinite(x) for row_values in matrix for x in row_values):
            raise RuntimeError("non-finite value")
        raw = [statistics.fmean(v[:64]) for v in matrix]
        adj = crossfit([v[:64] for v in matrix], z[:64])
        ref = [statistics.fmean(v[64:]) for v in matrix]
        def center(v):
            m = statistics.fmean(v)
            return [x - m for x in v]
        raw_c, adj_c, ref_c = center(raw), center(adj), center(ref)
        raw_mse = statistics.fmean((a-b)**2 for a,b in zip(raw_c, ref_c))
        adj_mse = statistics.fmean((a-b)**2 for a,b in zip(adj_c, ref_c))
        raw_i = max(range(12), key=lambda i: (raw[i], -i))
        adj_i = max(range(12), key=lambda i: (adj[i], -i))
        ref_i = max(range(12), key=lambda i: (ref[i], -i))
        root_result = {
            "root_index": index, "seed": row["seed"], "turn_index": row["turn_index"],
            "branch_band": row["branch_band"], "legal_move_count": row["legal_move_count"],
            "candidate_count": len(candidates), "world_count": len(worlds),
            "raw_centered_contrast_mse": raw_mse, "crossfit_centered_contrast_mse": adj_mse,
            "mse_reduction_fraction": (raw_mse-adj_mse)/raw_mse if raw_mse else 0.0,
            "raw_selected_index": raw_i, "crossfit_selected_index": adj_i,
            "reference_best_index": ref_i,
            "raw_reference_regret": ref[ref_i]-ref[raw_i],
            "crossfit_reference_regret": ref[ref_i]-ref[adj_i],
            "reference_best_runner_gap": ref[ref_i]-sorted(ref)[-2],
            "feature_means": moments, "feature_scales": scales,
            "feature_coefficients_action0_fold0": fit(z[:32], matrix[0][:32]),
            "elapsed_seconds": time.monotonic()-root_started,
            "values": matrix,
        }
        if root_result["elapsed_seconds"] > CAP_ROOT:
            raise TimeoutError(f"M828 root {index} exceeded {CAP_ROOT}s cap")
        results.append(root_result)
        progress.append({k:v for k,v in root_result.items() if k != "values"})
        with PROGRESS.open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(progress[-1], sort_keys=True) + "\n")
        elapsed = time.monotonic() - started
        if elapsed >= CAP_TOTAL:
            raise TimeoutError("M828 total cap reached after complete root")
    raw_total = sum(x["raw_centered_contrast_mse"] for x in results)
    adj_total = sum(x["crossfit_centered_contrast_mse"] for x in results)
    better_mse = sum(x["crossfit_centered_contrast_mse"] < x["raw_centered_contrast_mse"] for x in results)
    worse_regret = sum(x["crossfit_reference_regret"] > x["raw_reference_regret"] for x in results)
    payload = {"experiment": "M828", "status": "COMPLETE_REAL_POSITION_MECHANISM_DIAGNOSTIC",
               "primary_family": "compute allocation and sampling", "root_count": 6,
               "raw_centered_contrast_mse_sum": raw_total,
               "crossfit_centered_contrast_mse_sum": adj_total,
               "aggregate_mse_reduction_fraction": (raw_total-adj_total)/raw_total if raw_total else 0.0,
               "roots_with_lower_crossfit_mse": better_mse,
               "roots_with_worse_crossfit_reference_regret": worse_regret,
               "registered_gate_pass": ((raw_total-adj_total)/raw_total >= .10 and better_mse >= 4 and worse_regret <= 2),
               "reference_limit": "256 independent common worlds; noisy Monte Carlo reference, not exact oracle",
               "strength_inference": "none; no competitive games or Macondo comparisons",
               "elapsed_seconds": time.monotonic()-started, "roots": [{k:v for k,v in x.items() if k != "values"} for x in results]}
    atomic(RESULT, payload)
    manifest_files = [PREREG, FREEZE, POSITIONS, PROGRESS, RESULT, Path(__file__).resolve()]
    manifest = {"experiment": "M828", "files": [{"path": str(p.relative_to(REPO)),
                 "bytes": p.stat().st_size, "sha256": sha(p)} for p in manifest_files],
                "generated_after_run": True}
    atomic(MANIFEST, manifest)
    return payload


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
