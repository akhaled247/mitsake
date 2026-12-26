"""Native 6x4 root-choice diagnostic on unused M1126 public development views.

M1253 protocol outcomes are not inputs. This screen uses only M1126 control
public views and excludes the exact 12 views previously used by M1254/1255.
It is descriptive development evidence, not a strength or adoption test.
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

import M1127_static_exchange_opportunity_diagnostic as codec
import m1254_dev_root_error_decomposition as prior
from scrabble_engine.agents import (
    SearchAgent,
    _rank_search_candidates,
    diagnostic_shared_trial_racks,
)
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import (
    _ensure_trie,
    native_diagnostic_depth2_trial_value,
)

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUTPUT = EXP / "M1273_native_root_error_decomposition.json"
POSITIONS_PER_PHASE = 4
REPLICATES = 16
REFERENCE_WORLDS = 64
SEED = 127303021


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def key(move) -> str:
    return json.dumps(
        [move.kind, sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements)],
        separators=(",", ":"),
    )


def collect_positions():
    buckets = {"early": [], "middle": [], "late": []}
    hashes: dict[str, str] = {}
    prior_selected, _ = prior.trace_positions()
    excluded = {
        (p["cluster"], p["game_index"], p["bag_count"])
        for positions in prior_selected.values()
        for p in positions
    }
    for cluster in range(1, 41):
        summary_path = EXP / f"M1126_control_cluster{cluster:02d}.summary.json"
        summary = json.loads(summary_path.read_text(encoding="utf-8-sig"))
        for game_index, game in enumerate(summary["games"]):
            trace_path = (EXP / game["trace"]).resolve()
            hashes[str(trace_path.relative_to(ROOT))] = sha(trace_path)
            pending = None
            with trace_path.open(encoding="utf-8") as stream:
                for line in stream:
                    event = json.loads(line)
                    if event.get("engine") == "Mitsake" and event.get("event") == "decision_start":
                        pending = event.get("view")
                    elif event.get("engine") == "Mitsake" and event.get("event") == "decision_complete" and pending:
                        bag = int(pending["bag_count"])
                        phase = "early" if bag >= 45 else "middle" if bag >= 20 else "late" if bag >= 7 else None
                        identity = (cluster, game_index, bag)
                        if phase and event.get("action", {}).get("kind") == "play" and identity not in excluded:
                            buckets[phase].append({
                                "cluster": cluster,
                                "game_index": game_index,
                                "bag_count": bag,
                                "view": pending,
                            })
                        pending = None
    selected = {}
    for phase, values in buckets.items():
        values.sort(key=lambda p: (p["cluster"], p["game_index"], -p["bag_count"]))
        if len(values) < POSITIONS_PER_PHASE:
            raise RuntimeError(f"not enough unused {phase} positions: {len(values)}")
        indices = [round((len(values) - 1) * q) for q in (0.12, 0.38, 0.62, 0.88)]
        selected[phase] = [values[i] for i in indices]
    return selected, hashes


def run_position(position, lexicon):
    view = codec.parse_view(position["view"], lexicon)
    legal = generate_plays(view.board, view.rack, lexicon)
    production = _rank_search_candidates(legal, view, candidates=6, candidate_pool="equity")
    union = _rank_search_candidates(legal, view, candidates=6, candidate_pool="equity_score_union")
    prod_ids = [key(move) for move in production]
    union_ids = [key(move) for move in union]
    if len(set(union_ids)) != len(union_ids) or len(prod_ids) != 6:
        raise RuntimeError("root reconstruction failed uniqueness/count check")

    paired_choices = []
    for rep in range(REPLICATES):
        stream_seed = SEED ^ (position["cluster"] << 13) ^ (position["bag_count"] << 5) ^ rep
        pair = []
        for guard in (False, True):
            agent = SearchAgent(
                seed=stream_seed,
                candidates=6,
                trials=4,
                rollout_depth=1,
                exact_endgame=True,
                candidate_pool="equity",
                decision_trace=False,
                reject_score_sacrifice_override=guard,
            )
            if not agent._rust_rollout_eligible():
                raise RuntimeError("native production 6x4 path is unavailable")
            move = agent.choose(view)
            if agent.last_stats is None or agent.last_stats.simulations != 24:
                raise RuntimeError("native 6x4 work did not complete")
            selected_id = key(move)
            if selected_id not in union_ids:
                raise RuntimeError("selected root is outside reconstructed legal support")
            pair.append({
                "index": union_ids.index(selected_id),
                "in_production_equity6": selected_id in prod_ids,
            })
        paired_choices.append(pair)

    worlds = diagnostic_shared_trial_racks(
        dict(view.unseen), view.opponent_rack_size, REFERENCE_WORLDS,
        SEED ^ (position["cluster"] << 19) ^ (position["bag_count"] << 7),
    )
    values = []
    for root_index, move in enumerate(union):
        values.append([
            float(native_diagnostic_depth2_trial_value(
                view, move, rack,
                seed=SEED ^ (position["cluster"] << 21) ^ (position["bag_count"] << 9) ^ world,
                transition="legacy",
            ))
            for world, rack in enumerate(worlds)
        ])
    discovery_means = [sum(v[:32]) / 32 for v in values]
    holdout_means = [sum(v[32:]) / 32 for v in values]
    discovery_best = max(range(len(union)), key=lambda i: (discovery_means[i], -i))
    best_prod_discovery = max(
        (union_ids.index(root_id) for root_id in prod_ids),
        key=lambda i: (discovery_means[i], -i),
    )
    counts = [[0] * len(union) for _ in range(2)]
    for pair in paired_choices:
        for arm in range(2):
            counts[arm][pair[arm]["index"]] += 1
    choice_holdout_gains = [
        holdout_means[pair[arm]["index"]] - holdout_means[best_prod_discovery]
        for pair in paired_choices for arm in range(2)
    ]
    return {
        "phase": "early" if position["bag_count"] >= 45 else "middle" if position["bag_count"] >= 20 else "late",
        "cluster": position["cluster"],
        "game_index": position["game_index"],
        "bag_count": position["bag_count"],
        "legal_moves": len(legal),
        "production_equity6_root_ids": prod_ids,
        "union_root_ids": union_ids,
        "native_choices_guard_off_on": paired_choices,
        "native_choice_counts_guard_off_on": counts,
        "native_modal_share_guard_off_on": [max(c) / REPLICATES for c in counts],
        "native_guard_override_replicates": sum(a["index"] != b["index"] for a, b in paired_choices),
        "discovery_best_union_index": discovery_best,
        "discovery_best_outside_production6": union_ids[discovery_best] not in prod_ids,
        "discovery_best_outside_production6_holdout_delta": (
            holdout_means[discovery_best] - holdout_means[best_prod_discovery]
        ),
        "choice_holdout_gain_vs_discovery_best_production6_mean": sum(choice_holdout_gains) / len(choice_holdout_gains),
        "reference_discovery_means": discovery_means,
        "reference_holdout_means": holdout_means,
    }


def main() -> int:
    if OUTPUT.exists():
        raise SystemExit(f"refusing to overwrite {OUTPUT}")
    lexicon_path = default_lexicon_path()
    lexicon = get_cached_lexicon(str(lexicon_path))
    _ensure_trie(lexicon)
    positions, trace_hashes = collect_positions()
    rows = []
    for phase in ("early", "middle", "late"):
        for position in positions[phase]:
            row = run_position(position, lexicon)
            rows.append(row)
            print(
                f"{phase} cluster={row['cluster']} bag={row['bag_count']} "
                f"modal={row['native_modal_share_guard_off_on']} "
                f"omit={row['discovery_best_outside_production6']}",
                flush=True,
            )
    payload = {
        "experiment": "M1273",
        "stage": "outcome_blind_native_root_error_decomposition",
        "strength_inference_permitted": False,
        "protocol_outcomes_read": False,
        "development_source": "M1126 control public views; exact M1254 positions excluded",
        "backend": "Rust native SearchAgent depth1, six equity roots, four trials; guard off/on",
        "reference": "64 common worlds/root; 32 discovery and 32 heldout depth2 legacy values",
        "positions": len(rows),
        "replicates_per_position": REPLICATES,
        "reference_worlds_per_position": REFERENCE_WORLDS,
        "seed": SEED,
        "lexicon_sha256": sha(lexicon_path),
        "trace_sha256": trace_hashes,
        "metrics": {
            "raw_modal_share_mean": sum(r["native_modal_share_guard_off_on"][0] for r in rows) / len(rows),
            "guarded_modal_share_mean": sum(r["native_modal_share_guard_off_on"][1] for r in rows) / len(rows),
            "guard_override_rate": sum(r["native_guard_override_replicates"] for r in rows) / (len(rows) * REPLICATES),
            "discovery_best_outside_production6_positions": sum(r["discovery_best_outside_production6"] for r in rows),
            "mean_omission_holdout_delta": sum(r["discovery_best_outside_production6_holdout_delta"] for r in rows) / len(rows),
            "mean_choice_holdout_gain_vs_discovery_best_production6": sum(r["choice_holdout_gain_vs_discovery_best_production6_mean"] for r in rows) / len(rows),
        },
        "rows": rows,
    }
    with OUTPUT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"output": str(OUTPUT), "metrics": payload["metrics"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
