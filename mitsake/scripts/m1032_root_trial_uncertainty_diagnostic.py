"""M-1032 seedless diagnostic: root trial uncertainty and best-move rank error (no treatment arm)."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

PACKAGE = Path(__file__).resolve().parents[1]
REPO = PACKAGE.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXP / "M-1032_root_trial_uncertainty_diagnostic_preregistration.md"
AUDIT = EXP / "M-1032_source_allocation_audit.md"
JSON_OUT = EXP / "M-1032_diagnostic.json"
MD_OUT = EXP / "M-1032_diagnostic.md"
CLOSEOUT = EXP / "M-1032_closeout.md"
LEXICON_PATH = PACKAGE / "lexicons" / "nwl23.txt"

EXPERIMENT_ID = "M-1032"
FIXTURE_SEEDS = tuple(103210007 + 10 * i for i in range(12))
HELD_OUT_RNG_XOR = 0x1032B000
HELD_OUT_WORLDS = 32
SAMPLE_TRIALS = 8
BOOTSTRAP_REPS = 200
BOOTSTRAP_SEED = 0x1032C0DE
GREEDY_PLIES = 4
MIN_BAG = 7
CANDIDATE_POOL = "equity_score_union"
ROOT_CAP = 12


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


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


def seed_exclusion_errors() -> list[str]:
    errors: list[str] = []
    forbidden_prefixes = tuple(
        str(p)
        for p in (
            100110,
            100210,
            100310,
            100410,
            100510,
            100610,
            100710,
            100810,
            100910,
            101010,
            101110,
            101210,
            101310,
            101410,
            101510,
            101610,
            101710,
            101810,
            101910,
            102010,
            102110,
            102210,
            102310,
            102410,
            102510,
            102610,
            102710,
            102810,
            102910,
            103010,
            103110,
            9981,
            9971,
        )
    )
    for seed in FIXTURE_SEEDS:
        s = str(seed)
        if any(s.startswith(prefix) for prefix in forbidden_prefixes):
            errors.append(f"forbidden prior cohort seed: {seed}")
    return errors


def fixture_game(lexicon, seed: int):
    from scrabble_engine.agents import GreedyAgent
    from scrabble_engine.game import Game

    game = Game.new(lexicon, seed=seed)
    greedy = GreedyAgent()
    for _ in range(GREEDY_PLIES):
        game.apply(greedy.choose(game.public_view()))
    return game


def refill_seed(fixture_seed: int, rack_index: int, candidate_index: int) -> int:
    payload = f"{EXPERIMENT_ID}:{fixture_seed}:{rack_index}:{candidate_index}".encode(
        "ascii"
    )
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "little", signed=False)


def sample_se(values: list[float], n: int) -> float:
    if n < 2 or len(values) < n:
        return float("nan")
    subset = values[:n]
    return statistics.stdev(subset) / math.sqrt(n)


def rank_indices(means: list[float]) -> list[int]:
    order = sorted(range(len(means)), key=lambda i: (-means[i], i))
    ranks = [0] * len(means)
    for rank, idx in enumerate(order):
        ranks[idx] = rank
    return ranks


def analyze_position(game, *, fixture_seed: int) -> dict[str, Any]:
    from scrabble_engine.agents import _rank_search_candidates, diagnostic_shared_trial_racks
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value

    view = game.public_view(game.turn)
    if view.bag_count < MIN_BAG:
        raise RuntimeError(f"bag {view.bag_count} < {MIN_BAG}")

    plays = generate_plays(view.board, view.rack, view.lexicon)
    ranked = _rank_search_candidates(
        plays, view, candidates=12, candidate_pool=CANDIDATE_POOL
    )[:ROOT_CAP]
    if not ranked:
        raise RuntimeError("empty candidate pool")

    racks = diagnostic_shared_trial_racks(
        dict(view.unseen),
        view.opponent_rack_size,
        HELD_OUT_WORLDS,
        fixture_seed ^ HELD_OUT_RNG_XOR,
    )
    per_root_values: list[list[float]] = []
    for cand_index, move in enumerate(ranked):
        values: list[float] = []
        for rack_index, rack in enumerate(racks):
            seed = refill_seed(fixture_seed, rack_index, cand_index)
            val = native_diagnostic_depth2_trial_value(
                view, move, rack, seed=seed, transition="legacy"
            )
            if not math.isfinite(val):
                raise RuntimeError("non-finite held-out depth-2 utility")
            values.append(val)
        per_root_values.append(values)

    oracle_means = [statistics.mean(v) for v in per_root_values]
    oracle_best = max(range(len(oracle_means)), key=lambda i: (oracle_means[i], -i))
    sorted_means = sorted(oracle_means, reverse=True)
    oracle_margin = (
        sorted_means[0] - sorted_means[1] if len(sorted_means) > 1 else float("inf")
    )
    oracle_ranks = rank_indices(oracle_means)

    leader_vals = per_root_values[oracle_best]
    leader_se_8 = sample_se(leader_vals, SAMPLE_TRIALS)
    margin_noise_dominated = (
        math.isfinite(leader_se_8)
        and oracle_margin < 2.0 * leader_se_8
    )

    rng = random.Random(BOOTSTRAP_SEED ^ fixture_seed)
    wrong_top1 = 0
    rank_errors: list[int] = []
    for _ in range(BOOTSTRAP_REPS):
        sample_means: list[float] = []
        for values in per_root_values:
            draw = [values[rng.randrange(len(values))] for _ in range(SAMPLE_TRIALS)]
            sample_means.append(statistics.mean(draw))
        pick = max(range(len(sample_means)), key=lambda i: (sample_means[i], -i))
        if pick != oracle_best:
            wrong_top1 += 1
        sample_ranks = rank_indices(sample_means)
        rank_errors.append(
            abs(sample_ranks[oracle_best] - oracle_ranks[oracle_best])
        )
    wrong_top1_rate = wrong_top1 / BOOTSTRAP_REPS
    mean_abs_rank_error = statistics.mean(rank_errors)

    first8_means = [statistics.mean(v[:SAMPLE_TRIALS]) for v in per_root_values]
    first8_pick = max(range(len(first8_means)), key=lambda i: (first8_means[i], -i))
    first8_wrong = first8_pick != oracle_best

    return {
        "fixture_seed": fixture_seed,
        "bag_count": view.bag_count,
        "candidate_count": len(ranked),
        "oracle_best_index": oracle_best,
        "oracle_margin": oracle_margin,
        "leader_se_at_8": leader_se_8,
        "margin_noise_dominated": margin_noise_dominated,
        "bootstrap_wrong_top1_rate": wrong_top1_rate,
        "bootstrap_mean_abs_rank_error": mean_abs_rank_error,
        "first8_wrong_top1": first8_wrong,
        "uncertainty_activation": wrong_top1_rate >= 0.20,
    }


def validate_only() -> dict[str, Any]:
    errors = list(seed_exclusion_errors())
    if not PREREG.is_file():
        errors.append(f"missing prereg: {PREREG}")
    if not AUDIT.is_file():
        errors.append(f"missing audit: {AUDIT}")
    if not LEXICON_PATH.is_file():
        errors.append(f"missing lexicon: {LEXICON_PATH}")
    head, dirty = git_head_and_dirty()
    return {
        "experiment_id": EXPERIMENT_ID,
        "mode": "validate_only",
        "integrity_ready": not errors,
        "errors": errors,
        "git_head": head,
        "git_dirty": dirty,
        "fixture_seeds": list(FIXTURE_SEEDS),
        "prereg_sha256": sha256_file(PREREG) if PREREG.is_file() else None,
        "audit_sha256": sha256_file(AUDIT) if AUDIT.is_file() else None,
        "lexicon_sha256": sha256_file(LEXICON_PATH) if LEXICON_PATH.is_file() else None,
        "script_sha256": sha256_file(Path(__file__)),
    }


def execute() -> dict[str, Any]:
    from scrabble_engine.lexicon import get_cached_lexicon

    os.environ.setdefault("SCRABBLE_ENGINE", "rust")
    val = validate_only()
    if not val["integrity_ready"]:
        raise SystemExit(json.dumps(val, indent=2))

    lexicon = get_cached_lexicon(str(LEXICON_PATH.resolve()))
    positions: list[dict[str, Any]] = []
    started = time.perf_counter()
    for seed in FIXTURE_SEEDS:
        game = fixture_game(lexicon, seed)
        positions.append(analyze_position(game, fixture_seed=seed))

    elapsed = time.perf_counter() - started
    uncert_count = sum(1 for p in positions if p["uncertainty_activation"])
    margin_count = sum(1 for p in positions if p["margin_noise_dominated"])
    gates = {
        "g1_validate": True,
        "g2_all_eligible": len(positions) == 12,
        "g3_uncertainty_activation": uncert_count >= 6,
        "g4_margin_vs_noise": margin_count >= 6,
    }
    all_pass = all(gates.values())
    disposition = (
        "AUTHORIZE_FUTURE_PREREG"
        if all_pass
        else "NOMINATE_INNER_OR_EVAL"
    )
    summary = {
        "experiment_id": EXPERIMENT_ID,
        "route": "DIAGNOSTIC_NO_ENGINE_CHANGE",
        "audit_verdict": "NO_DISTINCT_IMPLEMENTATION_POLICY",
        "positions": len(positions),
        "uncertainty_activation_positions": uncert_count,
        "margin_noise_dominated_positions": margin_count,
        "median_bootstrap_wrong_top1": statistics.median(
            [p["bootstrap_wrong_top1_rate"] for p in positions]
        ),
        "median_oracle_margin": statistics.median(
            [p["oracle_margin"] for p in positions]
        ),
        "first8_wrong_top1_count": sum(1 for p in positions if p["first8_wrong_top1"]),
        "wall_seconds": elapsed,
        "disposition": disposition,
        "gates_pass": all_pass,
    }
    head, dirty = git_head_and_dirty()
    payload = {
        **summary,
        "gates": gates,
        "git_head": head,
        "git_dirty": dirty,
        "platform": platform.platform(),
        "fixture_seeds": list(FIXTURE_SEEDS),
        "positions": positions,
        "parameters": {
            "held_out_worlds": HELD_OUT_WORLDS,
            "sample_trials": SAMPLE_TRIALS,
            "bootstrap_reps": BOOTSTRAP_REPS,
            "candidate_pool": CANDIDATE_POOL,
        },
    }
    return payload


def write_md(payload: dict[str, Any]) -> None:
    lines = [
        f"# {EXPERIMENT_ID} — root trial uncertainty diagnostic",
        "",
        f"**Disposition:** {payload.get('disposition')}",
        f"**Gates pass:** {payload.get('gates_pass')}",
        "",
        f"- Uncertainty activation (≥0.20 wrong-top-1 @ 8): "
        f"{payload.get('uncertainty_activation_positions')}/12",
        f"- Margin noise-dominated: {payload.get('margin_noise_dominated_positions')}/12",
        f"- Median bootstrap wrong-top-1 rate: {payload.get('median_bootstrap_wrong_top1')}",
        f"- Median oracle margin: {payload.get('median_oracle_margin')}",
        f"- First-8 racks wrong top-1: {payload.get('first8_wrong_top1_count')}/12",
        f"- Wall s: {payload.get('wall_seconds')}",
        "",
    ]
    MD_OUT.write_text("\n".join(lines), encoding="utf-8")


def write_closeout(payload: dict[str, Any]) -> None:
    body = f"""# M-1032 closeout — allocation audit + root trial uncertainty diagnostic

## Audit

`M-1032_source_allocation_audit.md`: **NO_DISTINCT_IMPLEMENTATION_POLICY**. Excluded EX-199 rebalance, M-961 BAI, M-996 coarse budget, closed halving/UCB-V/PUCT families, M-1030/1031 admission. Owner example (paired variance + fixed schedule) duplicates existing `paired_sequential_halving` class.

## Diagnostic execute

- Fixtures **103210007–103210117**; **32**-rack oracle; **{SAMPLE_TRIALS}**-sample bootstrap × **{BOOTSTRAP_REPS}** reps.
- Uncertainty activation: **{payload.get('uncertainty_activation_positions')}/12**
- Margin vs noise: **{payload.get('margin_noise_dominated_positions')}/12**
- Median bootstrap wrong-top-1: **{payload.get('median_bootstrap_wrong_top1')}**
- Median oracle margin: **{payload.get('median_oracle_margin')}**
- First-8 deterministic wrong top-1: **{payload.get('first8_wrong_top1_count')}/12**
- Wall: **{payload.get('wall_seconds')}** s
- **Disposition:** {payload.get('disposition')}

## Next route

{
    'High sampling noise: future prereg must **not** repeat halving/UCB-V/rebalance; consider inner reply eval (M-1021-authorized spread_min on **new** cohort) or belief/draw mechanisms.'
    if payload.get('disposition') == 'AUTHORIZE_FUTURE_PREREG'
    else 'Low rank-error signal at 8 trials: deprioritize new allocators; nominate **depth-2 inner eval** or opponent-model levers (not M-1025/1029 retunes).'
}

**No** engine change. **No** Macondo/official seeds (**20301475** unchanged).
"""
    CLOSEOUT.write_text(body, encoding="utf-8")


def main() -> None:
    if str(PACKAGE) not in sys.path:
        sys.path.insert(0, str(PACKAGE))
    parser = argparse.ArgumentParser()
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    if args.validate_only:
        payload = validate_only()
        print(json.dumps(payload, indent=2))
        raise SystemExit(0 if payload["integrity_ready"] else 1)

    if not args.execute:
        parser.error("specify --validate-only or --execute")

    if JSON_OUT.is_file() and not args.overwrite:
        raise SystemExit(f"refusing to overwrite {JSON_OUT} without --overwrite")

    payload = execute()
    JSON_OUT.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    write_md(payload)
    write_closeout(payload)
    brief = {
        k: payload[k]
        for k in (
            "experiment_id",
            "disposition",
            "gates_pass",
            "uncertainty_activation_positions",
            "margin_noise_dominated_positions",
            "median_bootstrap_wrong_top1",
            "wall_seconds",
        )
        if k in payload
    }
    print(json.dumps(brief, indent=2))


if __name__ == "__main__":
    main()