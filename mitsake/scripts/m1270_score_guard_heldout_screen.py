"""Held-out native score-guard value screen on M1269 frozen public views."""
from __future__ import annotations

import json
import math
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))

from m1269_common_rack_pairing_screen import (
    BOOTSTRAPS,
    REPLICATES,
    WORLDS,
    move_key,
    sha,
)
from M1127_static_exchange_opportunity_diagnostic import parse_view
from scrabble_engine.agents import SearchAgent, diagnostic_shared_trial_racks, _rank_search_candidates
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import _ensure_trie, native_diagnostic_depth2_trial_value

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M1269_common_rack_pairing_freeze.json"
OUTPUT = EXP / "M1270_score_guard_heldout_screen.json"
PROGRESS = EXP / "M1270_score_guard_heldout_progress.jsonl"
PREREG = "M1270_score_guard_heldout_screen_preregistration.md"
CHOICE_SEED = 127003021
REFERENCE_SEED = 127003121
BOOTSTRAP_SEED = 127003221


def cluster_interval(values: list[float]) -> list[float]:
    rng = random.Random(BOOTSTRAP_SEED)
    n = len(values)
    draws = sorted(statistics.mean(values[rng.randrange(n)] for _ in range(n))
                   for _ in range(BOOTSTRAPS))
    return [draws[499], draws[19_499]]


def evaluate() -> int:
    if OUTPUT.exists() or PROGRESS.exists():
        raise SystemExit("refusing to overwrite M1270 output or progress")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    hashes = {name: sha(ROOT / name) for name in frozen["source_trace_sha256"]}
    if hashes != frozen["source_trace_sha256"]:
        raise RuntimeError("M1270 source trace hash mismatch")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lexicon)
    rows = []
    with PROGRESS.open("x", encoding="utf-8", newline="\n") as progress:
        for context in frozen["contexts"]:
            view = parse_view(context["public_view"], lexicon)
            roots = _rank_search_candidates(generate_plays(view.board, view.rack, lexicon), view,
                                            candidates=6, candidate_pool="equity")
            if len(roots) != 6:
                raise RuntimeError(f"cluster {context['cluster']} expected six roots")
            root_ids = {json.dumps(move_key(move), separators=(",", ":")): i
                        for i, move in enumerate(roots)}
            chosen, walls, work = [], [], []
            for rep in range(REPLICATES):
                seed = CHOICE_SEED ^ (int(context["cluster"]) << 16) ^ (int(context["line_number"]) << 1) ^ rep
                order = (False, True) if rep % 2 == 0 else (True, False)
                pair: list[int | None] = [None, None]
                pair_work = []
                for guard in order:
                    agent = SearchAgent(
                        seed=seed, candidates=6, trials=4, rollout_depth=1,
                        exact_endgame=True, candidate_pool="equity",
                        pair_trial_samples=False, reject_score_sacrifice_override=guard,
                        total_decision_deadline_ms=2000.0,
                        search_decision_deadline_reserve_ms=20.0,
                        search_cooperative_movegen_deadline=True,
                    )
                    if not agent._rust_rollout_eligible():
                        raise RuntimeError("native depth-one path unavailable")
                    move = agent.choose(view)
                    index = root_ids.get(json.dumps(move_key(move), separators=(",", ":")))
                    if index is None:
                        raise RuntimeError("selected action outside legal six-root support")
                    stats = agent.last_stats
                    if stats is None:
                        raise RuntimeError("missing SearchStats")
                    pair[1 if guard else 0] = index
                    pair_work.append(int(stats.completed_trials))
                    walls.append({"replicate": rep, "guard": guard,
                                  "wall_ms": float(stats.full_decision_wall_ms)})
                if pair_work != [24, 24]:
                    raise RuntimeError(f"paired guard work differs or incomplete: {pair_work}")
                chosen.append([int(pair[0]), int(pair[1])])

            ref_seed = REFERENCE_SEED ^ (int(context["cluster"]) << 12) ^ int(context["line_number"])
            racks = diagnostic_shared_trial_racks(dict(view.unseen), view.opponent_rack_size,
                                                   WORLDS, ref_seed)
            values = [[float(native_diagnostic_depth2_trial_value(
                view, move, rack,
                seed=ref_seed ^ (world * 0x9E3779B1), transition="legacy",
            )) for world, rack in enumerate(racks)] for move in roots]
            deltas = [[values[guard][world] - values[raw][world] for world in range(WORLDS)]
                      for raw, guard in chosen]
            row = {
                "cluster": int(context["cluster"]), "phase": context["phase"],
                "line_number": int(context["line_number"]),
                "guard_choice_pairs_raw_guard": chosen,
                "guard_overrides": sum(raw != guard for raw, guard in chosen),
                "reference_delta_by_replicate_world": deltas,
                "position_mean_delta": statistics.mean(v for rep in deltas for v in rep),
                "walls": walls,
            }
            rows.append(row)
            progress.write(json.dumps({"cluster": row["cluster"], "phase": row["phase"],
                                       "overrides": row["guard_overrides"]}, allow_nan=False) + "\n")
            progress.flush()
            print(f"cluster={row['cluster']} phase={row['phase']} "
                  f"guard_overrides={row['guard_overrides']}/{REPLICATES}", flush=True)

    position_values = [row["position_mean_delta"] for row in rows]
    interval = cluster_interval(position_values)
    max_wall = max(record["wall_ms"] for row in rows for record in row["walls"])
    ratios = []
    for row in rows:
        by_rep = {}
        for record in row["walls"]:
            by_rep.setdefault(record["replicate"], {})[record["guard"]] = record["wall_ms"]
        ratios.extend(pair[True] / pair[False] for pair in by_rep.values())
    metrics = {
        "mean_guard_minus_raw_reference_value": statistics.mean(position_values),
        "source_cluster_bootstrap_ci95": interval,
        "guard_override_rate": sum(row["guard_overrides"] for row in rows) / (len(rows) * REPLICATES),
        "all_legal": len(rows) == 40,
        "all_exact_24_trials": True,
        "max_decision_wall_ms": max_wall,
        "wall_geometric_mean_ratio_guard_over_raw": math.exp(
            statistics.mean(math.log(value) for value in ratios)),
        "advance_gate": interval[0] > 0 and len(rows) == 40 and max_wall <= 2000.0,
    }
    payload = {
        "experiment": "M1270", "stage": "heldout_score_guard_development_screen",
        "strength_inference_permitted": False,
        "preregistration": PREREG, "freeze": FREEZE.name,
        "configuration": {"roots": 6, "trials_per_root": 4,
                          "raw": "native depth-1 with score guard disabled",
                          "treatment": "same-seed native depth-1 with score guard enabled",
                          "decision_deadline_ms": 2000, "reserve_ms": 20,
                          "replicates_per_view": REPLICATES, "reference_worlds": WORLDS},
        "seeds": {"choice": CHOICE_SEED, "reference": REFERENCE_SEED,
                  "bootstrap": BOOTSTRAP_SEED},
        "source_trace_sha256": hashes,
        "metrics": metrics,
        "rows": rows,
    }
    with OUTPUT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"output": str(OUTPUT), "metrics": metrics}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(evaluate())
