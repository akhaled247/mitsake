"""M1482: root-level exchange selection with paired terminal playouts."""
from __future__ import annotations

import hashlib
import json
import os
import random
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "mitsake"), str(ROOT / "mitsake" / "scripts")]
os.environ.setdefault("SCRABBLE_ENGINE", "rust")
import m1381_empirical_wdl_objective as m1381  # noqa: E402
from scrabble_engine.agents import GreedyAgent, SearchAgent  # noqa: E402
from scrabble_engine.evaluate import leave_value  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.m692_public_data import serialize_view  # noqa: E402
from scrabble_engine.moves import generate_exchanges  # noqa: E402
from scrabble_engine.native_bridge import native_topk_static_equity  # noqa: E402

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M1482_development_diagnostic.json"
SEED_START = 914802001
SEED_LIMIT = 914802120
TARGET = 48
WORLD_START = 148220000
NWORLDS = 4
BOOTSTRAP_SEED = 148200123
BOOTSTRAPS = 20_000
CHAMPION_SEED_BASE = 148200000


def digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def move_key(move) -> tuple:
    return (
        move.kind,
        tuple(sorted((p.row, p.col, p.letter, bool(p.is_blank)) for p in move.placements)),
        tuple(sorted(move.exchange)),
    )


def boot_ci(values: list[float], seed: int) -> list[float]:
    rng = random.Random(seed)
    n = len(values)
    draws = sorted(statistics.fmean(values[rng.randrange(n)] for _ in range(n))
                   for _ in range(BOOTSTRAPS))
    return [draws[int(0.025 * BOOTSTRAPS) - 1], draws[int(0.975 * BOOTSTRAPS)]]


def kept_letters(rack, exchange: tuple[str, ...]) -> list[str]:
    counts = Counter("?" if t.is_blank else t.letter for t in rack)
    for letter in exchange:
        counts[letter] -= 1
        if counts[letter] < 0:
            raise ValueError(letter)
    kept = []
    for letter, count in sorted(counts.items()):
        kept.extend([letter] * count)
    return kept


def evaluate_action(view, move, world_seed: int) -> tuple[float, int]:
    game = m1381.terminal.make_world(view, world_seed)
    game.apply(move)
    scores = m1381.terminal.finish(game, random.Random(world_seed ^ 0x4D313438))
    actor = int(view.player)
    diff = int(scores[actor]) - int(scores[1 - actor])
    mp = 1.0 if diff > 0 else 0.5 if diff == 0 else 0.0
    return mp, diff


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")
    lex_path = default_lexicon_path()
    lex = Lexicon(lex_path.read_text(encoding="utf-8").splitlines(), name="NWL23", path=lex_path)
    m1381.LEXICON = lex
    m1381.terminal.LEXICON = lex
    m1381.terminal.native_topk_static_equity = native_topk_static_equity

    greedy = GreedyAgent()
    roots = []
    for seed in range(SEED_START, SEED_LIMIT + 1):
        if len(roots) >= TARGET:
            break
        game = Game.new(lex, seed=seed)
        for _ in range(3):
            if game.over:
                break
            game.apply(greedy.choose(game.public_view()))
        if game.over:
            continue
        roots.append((seed, game.public_view(game.turn)))
    if len(roots) != TARGET:
        raise SystemExit(f"expected {TARGET} roots, got {len(roots)}")

    started = time.perf_counter()
    rows = []
    changed = 0
    for index, (seed, view) in enumerate(roots):
        agent = SearchAgent(
            seed=CHAMPION_SEED_BASE + index,
            candidates=6, trials=4, rollout_depth=1,
            rollout_depth_ms_cap=2500.0, exact_endgame=True,
            exact_endgame_tile_threshold=6, candidate_pool="equity",
            reply_eval="max_score", rollout_utility="legacy",
            reject_score_sacrifice_override=True,
            total_decision_deadline_ms=2000.0,
            search_decision_deadline_reserve_ms=20.0,
            search_cooperative_movegen_deadline=True,
        )
        champion = agent.choose(view)
        exchanges = generate_exchanges(view.rack, view.bag_count)
        ranked_ex = sorted(
            exchanges,
            key=lambda m: (-leave_value(kept_letters(view.rack, m.exchange),
                                      lexicon_name=view.lexicon.name), m.exchange),
        )[:3]
        candidates = [champion] + ranked_ex
        unique_candidates = []
        seen_keys = set()
        for move in candidates:
            key = move_key(move)
            if key in seen_keys:
                continue
            seen_keys.add(key)
            unique_candidates.append(move)

        sel_start = time.perf_counter()
        discovery = []
        for ci, move in enumerate(unique_candidates):
            vals = [evaluate_action(view, move, WORLD_START + index * 8 + wi)
                    for wi in range(NWORLDS)]
            discovery.append((
                statistics.fmean(x[0] for x in vals),
                statistics.fmean(x[1] for x in vals),
                -ci, ci,
            ))
        best = max(discovery)
        selected_idx = best[3]
        selected = unique_candidates[selected_idx]
        selection_wall_ms = (time.perf_counter() - sel_start) * 1000.0

        differs = move_key(selected) != move_key(champion)
        changed += int(differs)
        if differs:
            mp_deltas, spread_deltas = [], []
            for wi in range(NWORLDS):
                wseed = WORLD_START + index * 8 + NWORLDS + wi
                cm, cd = evaluate_action(view, champion, wseed)
                sm, sd = evaluate_action(view, selected, wseed)
                mp_deltas.append(sm - cm)
                spread_deltas.append(sd - cd)
            mp_delta = statistics.fmean(mp_deltas)
            spread_delta = statistics.fmean(spread_deltas)
        else:
            mp_delta = 0.0
            spread_delta = 0.0
        public = serialize_view(view)
        rows.append({
            "index": index, "seed": seed,
            "root_sha256": digest(json.dumps(public, sort_keys=True, separators=(",", ":"))),
            "bag_count": int(view.bag_count), "scores": [int(x) for x in view.scores],
            "candidate_count": len(unique_candidates),
            "candidate_actions": [digest(json.dumps(list(move_key(m)), separators=(",", ":")))
                                  for m in unique_candidates],
            "selected_idx": selected_idx,
            "selected_kind": selected.kind,
            "changed": differs,
            "selection_wall_ms": round(selection_wall_ms, 3),
            "mp_delta": mp_delta,
            "spread_delta": spread_delta,
        })
        print(json.dumps({"root": index, "seed": seed, "changed": differs,
                          "selected_idx": selected_idx,
                          "candidates": len(unique_candidates),
                          "selection_ms": rows[-1]["selection_wall_ms"]}), flush=True)

    mp = [r["mp_delta"] for r in rows]
    spread = [r["spread_delta"] for r in rows]
    sel_walls = [r["selection_wall_ms"] for r in rows]
    selected_counts = Counter(r["selected_kind"] for r in rows)
    result = {
        "experiment": "M1482",
        "stage": "development_root_exchange_diagnostic",
        "roots": len(rows),
        "paired_worlds_per_root": NWORLDS * 2,
        "action_changes": changed,
        "selected_kinds": dict(selected_counts),
        "mp_delta_mean": statistics.fmean(mp),
        "mp_delta_ci95": boot_ci(mp, BOOTSTRAP_SEED),
        "spread_delta_mean": statistics.fmean(spread),
        "spread_delta_ci95": boot_ci(spread, BOOTSTRAP_SEED + 1),
        "selection_wall_ms": {
            "mean": round(statistics.fmean(sel_walls), 3),
            "max": round(max(sel_walls), 3),
        },
        "official_seeds_used": False,
        "strength_inference_permitted": False,
        "elapsed_seconds": round(time.perf_counter() - started, 2),
        "rows": rows,
    }
    gate = {
        "action_changes_at_least_5": changed >= 5,
        "mp_delta_at_least_0_02": result["mp_delta_mean"] >= 0.02,
        "mp_ci_lower_positive": result["mp_delta_ci95"][0] > 0.0,
    }
    result["gate"] = gate
    result["advance_to_native_implementation_consideration"] = all(gate.values())
    OUT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2))
    return 0 if result["advance_to_native_implementation_consideration"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
