"""Retrospective, outcome-blind root error decomposition on M1126 public traces.

This is a development diagnostic, not strength evidence. It separates instability
of the 6x4 one-ply choice, score-guard overrides, static-root admission, and
held-out value differences against a larger depth-2 reference.
"""
from __future__ import annotations

import hashlib
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"))

import M1127_static_exchange_opportunity_diagnostic as view_codec
from scrabble_engine.agents import (
    SearchAgent,
    _rank_search_candidates,
    diagnostic_shared_trial_racks,
)
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import _ensure_trie, native_diagnostic_depth2_trial_value
from scrabble_engine.tiles import Tile

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUTPUT = EXP / "M1254_dev_root_error_decomposition.json"
REPLICATES = 16
REFERENCE_WORLDS = 32
BOOTSTRAPS = 10_000
REFERENCE_SEED = 125403021


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def trace_positions() -> tuple[dict[str, list[dict]], dict[str, str]]:
    buckets: dict[str, list[dict]] = {"early": [], "middle": [], "late": []}
    hashes: dict[str, str] = {}
    for cluster in range(1, 41):
        summary_path = EXP / f"M1126_control_cluster{cluster:02d}.summary.json"
        summary = json.loads(summary_path.read_text(encoding="utf-8"))
        for game_index, game in enumerate(summary["games"]):
            trace_path = (EXP / game["trace"]).resolve()
            hashes[str(trace_path.relative_to(ROOT))] = sha(trace_path)
            pending = None
            for line in trace_path.open(encoding="utf-8"):
                event = json.loads(line)
                if event.get("engine") == "Mitsake" and event.get("event") == "decision_start":
                    pending = event.get("view")
                elif event.get("engine") == "Mitsake" and event.get("event") == "decision_complete" and pending:
                    bag = int(pending["bag_count"])
                    phase = "early" if bag >= 45 else "middle" if bag >= 20 else "late" if bag >= 7 else None
                    if phase and event.get("action", {}).get("kind") == "play":
                        buckets[phase].append({
                            "cluster": cluster,
                            "game_index": game_index,
                            "bag_count": bag,
                            "view": pending,
                        })
                    pending = None
    selected = {}
    for phase, values in buckets.items():
        values.sort(key=lambda x: (x["cluster"], x["game_index"], -x["bag_count"]))
        if len(values) < 4:
            raise RuntimeError(f"insufficient M1126 {phase} development positions: {len(values)}")
        indices = [round((len(values) - 1) * q) for q in (0.125, 0.375, 0.625, 0.875)]
        selected[phase] = [values[i] for i in indices]
    return selected, hashes


def move_key(move) -> tuple:
    return (move.kind, tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements)))


def bootstrap_interval(values: list[float], seed: int) -> list[float]:
    rng = random.Random(seed)
    n = len(values)
    draws = sorted(sum(values[rng.randrange(n)] for _ in range(n)) / n
                   for _ in range(BOOTSTRAPS))
    return [draws[int(0.025 * (BOOTSTRAPS - 1))], draws[int(0.975 * (BOOTSTRAPS - 1))]]


def run_position(position: dict, lexicon) -> dict:
    view = view_codec.parse_view(position["view"], lexicon)
    legal = generate_plays(view.board, view.rack, lexicon)
    if not legal:
        raise RuntimeError("selected development position has no legal play")
    roots = _rank_search_candidates(legal, view, candidates=6, candidate_pool="equity_score_union")
    current_roots = roots[:6]
    if len(current_roots) != 6:
        raise RuntimeError("development position did not produce six baseline roots")
    agent_rows = []
    for rep in range(REPLICATES):
        seed = REFERENCE_SEED ^ (position["cluster"] << 12) ^ (position["bag_count"] << 4) ^ rep
        variants = []
        for guard in (False, True):
            agent = SearchAgent(
                seed=seed,
                candidates=6,
                trials=4,
                rollout_depth=1,
                exact_endgame=True,
                candidate_pool="equity",
                decision_trace=True,
                reject_score_sacrifice_override=guard,
            )
            selected = agent.choose(view)
            trace = agent.last_decision_trace
            if trace is None:
                raise RuntimeError("decision trace missing for Python diagnostic path")
            raw = max(range(len(trace.candidates)), key=lambda i: (trace.candidates[i].mean_utility, -i))
            variants.append({
                "guard": guard,
                "raw_index": raw,
                "chosen_index": trace.selected_index,
                "raw_key": move_key(current_roots[raw]),
                "chosen_key": move_key(selected),
                "means": [float(c.mean_utility) for c in trace.candidates],
            })
        if variants[0]["means"] != variants[1]["means"]:
            raise RuntimeError("guard ablation changed trial values; paired mechanism invalid")
        agent_rows.append(variants)

    worlds = diagnostic_shared_trial_racks(
        dict(view.unseen), view.opponent_rack_size, REFERENCE_WORLDS,
        REFERENCE_SEED ^ (position["cluster"] << 8) ^ position["bag_count"],
    )
    reference = []
    for index, move in enumerate(roots):
        values = [
            float(native_diagnostic_depth2_trial_value(
                view, move, rack,
                seed=REFERENCE_SEED ^ (position["cluster"] << 20) ^ world,
                transition="legacy",
            ))
            for world, rack in enumerate(worlds)
        ]
        reference.append(values)
    discovery = [sum(values[:16]) / 16 for values in reference]
    depth1_values = []
    for move in roots:
        # Same public racks across roots; independent from each agent's 4-trial samples.
        from scrabble_engine.agents import _rollout_trial_value
        from scrabble_engine.search_stats import SearchStats

        after = view.board.copy()
        for placement in move.placements:
            after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
        values = [float(_rollout_trial_value(
            view, move, after, rack, reply_eval="max_score", rollout_utility="legacy", stats=SearchStats()
        )) for rack in worlds]
        depth1_values.append(values)
    depth1_discovery = [sum(values[:16]) / 16 for values in depth1_values]
    selected_depth2 = max(range(len(roots)), key=lambda i: (discovery[i], -i))
    selected_depth2_top6 = max(range(6), key=lambda i: (discovery[i], -i))
    selected_depth1 = max(range(len(roots)), key=lambda i: (depth1_discovery[i], -i))
    heldout_delta = [reference[selected_depth2][i] - reference[selected_depth2_top6][i]
                     for i in range(16, REFERENCE_WORLDS)]
    return {
        "cluster": position["cluster"], "game_index": position["game_index"],
        "bag_count": position["bag_count"], "legal_moves": len(legal),
        "candidate_count": len(roots), "candidate_root_keys": [move_key(m) for m in roots],
        "replicates": agent_rows,
        "raw_choice_counts": [sum(r[0]["raw_index"] == i for r in agent_rows) for i in range(6)],
        "guarded_choice_counts": [sum(r[1]["chosen_index"] == i for r in agent_rows) for i in range(6)],
        "guard_override_count": sum(r[1]["raw_index"] != r[1]["chosen_index"] for r in agent_rows),
        "reference_worlds": REFERENCE_WORLDS,
        "depth2_world_means": [sum(v) / len(v) for v in reference],
        "depth1_world_means": [sum(v) / len(v) for v in depth1_values],
        "depth1_vs_depth2_union_disagreement": selected_depth1 != selected_depth2,
        "depth2_union_selected_index": selected_depth2,
        "depth2_top6_selected_index": selected_depth2_top6,
        "union_pick_outside_top6": selected_depth2 >= 6,
        "heldout_union_minus_top6_depth2_value": sum(heldout_delta) / len(heldout_delta),
        "heldout_union_minus_top6_depth2_ci95": bootstrap_interval(
            heldout_delta, REFERENCE_SEED ^ (position["cluster"] << 8) ^ position["bag_count"]
        ),
        "heldout_world_deltas": heldout_delta,
    }


def main() -> int:
    if OUTPUT.exists():
        raise SystemExit(f"refusing to overwrite {OUTPUT}")
    lexicon_path = default_lexicon_path()
    lexicon = get_cached_lexicon(str(lexicon_path))
    _ensure_trie(lexicon)
    selected, hashes = trace_positions()
    rows = []
    for phase in ("early", "middle", "late"):
        for position in selected[phase]:
            row = run_position(position, lexicon)
            row["phase"] = phase
            rows.append(row)
            print(f"{phase} cluster={row['cluster']} bag={row['bag_count']} "
                  f"guard={row['guard_override_count']}/{REPLICATES} "
                  f"top12_outside={row['union_pick_outside_top6']}", flush=True)
    payload = {
        "experiment": "M1254", "stage": "retrospective_development_diagnostic",
        "choice_backend": "Python because decision_trace=True",
        "native_backend_eligible_without_trace": True,
        "strength_inference_permitted": False, "source_panel": "M1126_control",
        "positions": len(rows), "replicates_per_position": REPLICATES,
        "reference_worlds": REFERENCE_WORLDS, "bootstrap_resamples": BOOTSTRAPS,
        "reference_seed": REFERENCE_SEED,
        "lexicon_sha256": sha(lexicon_path), "trace_sha256": hashes,
        "means": {
            "guard_override_rate": sum(r["guard_override_count"] for r in rows) / (len(rows) * REPLICATES),
            "union_pick_outside_top6_rate": sum(r["union_pick_outside_top6"] for r in rows) / len(rows),
            "depth1_vs_depth2_disagreement_rate": sum(r["depth1_vs_depth2_union_disagreement"] for r in rows) / len(rows),
            "mean_heldout_union_minus_top6_depth2_value": sum(r["heldout_union_minus_top6_depth2_value"] for r in rows) / len(rows),
        },
        "rows": rows,
    }
    with OUTPUT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"output": str(OUTPUT), "means": payload["means"], "positions": len(rows)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
