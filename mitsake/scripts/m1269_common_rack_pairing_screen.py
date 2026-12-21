"""Fixed-work native 6x4 independent-vs-common rack choice screen."""
from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))
sys.path.insert(0, str(ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"))

import M1127_static_exchange_opportunity_diagnostic as view_codec
from scrabble_engine.agents import SearchAgent, diagnostic_shared_trial_racks, _rank_search_candidates
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import _ensure_trie, native_diagnostic_depth2_trial_value

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M1269_common_rack_pairing_freeze.json"
OUTPUT = EXP / "M1269_common_rack_pairing_screen.json"
PROGRESS = EXP / "M1269_common_rack_pairing_progress.jsonl"
PREREG = "M1269_common_rack_pairing_preregistration.md"
CHOICE_SEED = 126903021
REFERENCE_SEED = 126903121
BOOTSTRAP_SEED = 126903221
REPLICATES = 16
WORLDS = 32
BOOTSTRAPS = 20_000
PHASES = ("early", "middle", "late")
TARGET_BAG = {"early": 50, "middle": 32, "late": 12}


def digest(value) -> str:
    data = json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def sha(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            hasher.update(block)
    return hasher.hexdigest()


def collect_game_views(path: Path) -> list[dict]:
    result, pending = [], None
    with path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            event = json.loads(line)
            if event.get("engine") == "Mitsake" and event.get("event") == "decision_start":
                pending = (event.get("view"), line_number)
            elif event.get("engine") == "Mitsake" and event.get("event") == "decision_complete" and pending:
                view, start_line = pending
                if view and int(view["bag_count"]) >= 7 and event.get("action", {}).get("kind") == "play":
                    result.append({"public_view": view, "line_number": start_line})
                pending = None
    return result


def move_key(move) -> list:
    return [move.kind, [list((p.row, p.col, p.letter, p.is_blank)) for p in move.placements]]


def phase(bag_count: int) -> str | None:
    if bag_count >= 45:
        return "early"
    if bag_count >= 20:
        return "middle"
    if bag_count >= 7:
        return "late"
    return None


def freeze() -> int:
    if FREEZE.exists():
        raise SystemExit(f"refusing to overwrite {FREEZE}")
    prior = json.loads((EXP / "M1265_pairwise_move_value_freeze.json").read_text(encoding="utf-8"))
    prior_lines = {
        (int(row["cluster"]), int(row["game_index"]), int(row["line_number"]))
        for row in prior["contexts"]
    }
    prior_1254 = json.loads((EXP / "M1254_dev_root_error_decomposition.json").read_text(encoding="utf-8-sig"))
    prior_bags = {(int(row["cluster"]), int(row["game_index"]), int(row["bag_count"]))
                  for row in prior_1254["rows"]}
    contexts, hashes = [], {}
    for cluster in range(1, 41):
        game_index = 0
        trace = EXP / f"M1126_control_cluster{cluster:02d}_game0.trace.jsonl"
        trace_rel = str(trace.relative_to(ROOT)).replace("\\", "/")
        views = collect_game_views(trace)
        assigned_phase = PHASES[(cluster - 1) % len(PHASES)]
        eligible = [row for row in views if phase(int(row["public_view"]["bag_count"])) == assigned_phase
                    and (cluster, game_index, int(row["line_number"])) not in prior_lines
                    and (cluster, game_index, int(row["public_view"]["bag_count"])) not in prior_bags]
        if not eligible:
            raise RuntimeError(f"no unused {assigned_phase} view in cluster {cluster}")
        selected = min(eligible, key=lambda row: (
            abs(int(row["public_view"]["bag_count"]) - TARGET_BAG[assigned_phase]),
            int(row["line_number"]),
        ))
        contexts.append({
            "cluster": cluster,
            "game_index": game_index,
            "phase": assigned_phase,
            "trace_path": trace_rel,
            "line_number": int(selected["line_number"]),
            "public_view": selected["public_view"],
            "public_view_sha256": digest(selected["public_view"]),
        })
        hashes[trace_rel] = sha(trace)
    payload = {
        "experiment": "M1269",
        "stage": "frozen_outcome_blind_public_development_views",
        "preregistration": PREREG,
        "selection": "one game0 view per M1126 control cluster; assigned phases cycle early/middle/late; nearest target bag count; exact M1254/M1265 views excluded",
        "contexts": contexts,
        "source_trace_sha256": hashes,
    }
    with FREEZE.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"freeze": str(FREEZE), "contexts": len(contexts),
                      "phase_counts": {name: sum(c["phase"] == name for c in contexts) for name in PHASES}}))
    return 0


def hierarchical_interval(rows: list[dict]) -> list[float]:
    rng = random.Random(BOOTSTRAP_SEED)
    n = len(rows)
    draws = []
    for _ in range(BOOTSTRAPS):
        chosen_rows = [rows[rng.randrange(n)] for _ in range(n)]
        position_means = []
        for row in chosen_rows:
            reps = [rng.randrange(REPLICATES) for _ in range(REPLICATES)]
            worlds = [rng.randrange(WORLDS) for _ in range(WORLDS)]
            position_means.append(statistics.mean(row["delta_by_replicate_world"][r][w]
                                                  for r in reps for w in worlds))
        draws.append(statistics.mean(position_means))
    draws.sort()
    return [draws[499], draws[19_499]]


def evaluate() -> int:
    if OUTPUT.exists() or PROGRESS.exists():
        raise SystemExit("refusing to overwrite M1269 output or progress")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    hashes = {name: sha(ROOT / name) for name in frozen["source_trace_sha256"]}
    if hashes != frozen["source_trace_sha256"]:
        raise RuntimeError("M1269 source trace hash mismatch")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lexicon)
    rows = []
    with PROGRESS.open("x", encoding="utf-8", newline="\n") as progress:
        for context in frozen["contexts"]:
            view = view_codec.parse_view(context["public_view"], lexicon)
            roots = _rank_search_candidates(generate_plays(view.board, view.rack, lexicon), view,
                                            candidates=6, candidate_pool="equity")
            if len(roots) != 6:
                raise RuntimeError(f"cluster {context['cluster']} expected six roots")
            root_ids = {json.dumps(move_key(move), separators=(",", ":")): i
                        for i, move in enumerate(roots)}
            selected, walls, work, legal = [], [], [], []
            for rep in range(REPLICATES):
                seed = CHOICE_SEED ^ (context["cluster"] << 16) ^ (context["line_number"] << 1) ^ rep
                pair = [False, True] if rep % 2 == 0 else [True, False]
                choices = [None, None]
                for arm in pair:
                    agent = SearchAgent(
                        seed=seed, candidates=6, trials=4, rollout_depth=1,
                        exact_endgame=True, candidate_pool="equity",
                        pair_trial_samples=arm, pair_trial_extra_roots=0,
                        reject_score_sacrifice_override=True,
                        total_decision_deadline_ms=2000.0,
                        search_decision_deadline_reserve_ms=20.0,
                        search_cooperative_movegen_deadline=True,
                    )
                    if not agent._rust_rollout_eligible():
                        raise RuntimeError("native depth-one path unavailable")
                    move = agent.choose(view)
                    root_index = root_ids.get(json.dumps(move_key(move), separators=(",", ":")))
                    if root_index is None:
                        raise RuntimeError("selected move outside frozen six-root support")
                    stats = agent.last_stats
                    if stats is None:
                        raise RuntimeError("missing SearchStats")
                    choices[1 if arm else 0] = root_index
                    walls.append({"replicate": rep, "arm": "common" if arm else "independent",
                                  "wall_ms": float(stats.full_decision_wall_ms),
                                  "native_ms": float(stats.native_search_call_ms)})
                    work.append({"replicate": rep, "arm": "common" if arm else "independent",
                                 "completed": int(stats.completed_trials),
                                 "deadline_overrun_ms": float(stats.decision_deadline_overrun_ms)})
                    legal.append(bool(root_index >= 0))
                selected.append(choices)

            ref_seed = REFERENCE_SEED ^ (context["cluster"] << 12) ^ context["line_number"]
            racks = diagnostic_shared_trial_racks(dict(view.unseen), view.opponent_rack_size,
                                                   WORLDS, ref_seed)
            ref = [[float(native_diagnostic_depth2_trial_value(
                view, move, rack,
                seed=ref_seed ^ (world * 0x9E3779B1), transition="legacy",
            )) for world, rack in enumerate(racks)] for move in roots]
            delta = [[ref[pair[1]][world] - ref[pair[0]][world] for world in range(WORLDS)]
                     for pair in selected]
            row = {
                "cluster": int(context["cluster"]), "phase": context["phase"],
                "line_number": int(context["line_number"]),
                "root_keys": [move_key(move) for move in roots],
                "selected_root_indices_independent_common": selected,
                "delta_by_replicate_world": delta,
                "choice_change_count": sum(a != b for a, b in selected),
                "walls": walls, "work": work, "all_legal": all(legal),
            }
            rows.append(row)
            progress.write(json.dumps({"cluster": row["cluster"], "phase": row["phase"],
                                       "choice_changes": row["choice_change_count"],
                                       "all_legal": row["all_legal"]}, allow_nan=False) + "\n")
            progress.flush()
            print(f"cluster={row['cluster']} phase={row['phase']} "
                  f"choice_changes={row['choice_change_count']}/{REPLICATES}", flush=True)

    deltas = [value for row in rows for replicate in row["delta_by_replicate_world"] for value in replicate]
    ratios = []
    wall_by_position = []
    all_work = True
    max_wall = 0.0
    for row in rows:
        by_rep = {}
        for record in row["walls"]:
            by_rep.setdefault(record["replicate"], {})[record["arm"]] = record["wall_ms"]
        pairs = [(v["common"], v["independent"]) for v in by_rep.values()]
        wall_by_position.append(statistics.mean(pair[0] for pair in pairs)
                                - statistics.mean(pair[1] for pair in pairs))
        ratios.extend(common / independent for common, independent in pairs)
        max_wall = max(max_wall, *(record["wall_ms"] for record in row["walls"]))
        all_work = all_work and all(record["completed"] == 24 and record["deadline_overrun_ms"] <= 0.0
                                    for record in row["work"])
    ci = hierarchical_interval(rows)
    ratio = math.exp(statistics.mean(math.log(value) for value in ratios))
    mean = statistics.mean(deltas)
    payload = {
        "experiment": "M1269", "stage": "fixed_work_native_root_choice_screen",
        "strength_inference_permitted": False,
        "preregistration": PREREG, "freeze": FREEZE.name,
        "configuration": {"roots": 6, "trials_per_root": 4,
                          "control": "independent opponent racks (24 completed evaluations)",
                          "treatment": "four common opponent racks across roots (24 completed evaluations)",
                          "score_sacrifice_guard": True, "decision_deadline_ms": 2000,
                          "reserve_ms": 20, "replicates_per_view": REPLICATES,
                          "reference_worlds_per_view": WORLDS},
        "seeds": {"choice": CHOICE_SEED, "reference": REFERENCE_SEED,
                  "bootstrap": BOOTSTRAP_SEED},
        "source_trace_sha256": hashes,
        "metrics": {"mean_reference_value_delta_common_minus_independent": mean,
                    "hierarchical_cluster_choice_world_ci95": ci,
                    "changed_choice_rate": sum(r["choice_change_count"] for r in rows) / (len(rows) * REPLICATES),
                    "all_legal": all(row["all_legal"] for row in rows),
                    "all_exact_24_work": all_work,
                    "wall_geometric_mean_ratio_common_over_independent": ratio,
                    "max_decision_wall_ms": max_wall,
                    "advance_gate": ci[0] > 0 and all(row["all_legal"] for row in rows)
                    and all_work and max_wall <= 2000.0 and ratio <= 1.05},
        "bootstrap_resamples": BOOTSTRAPS,
        "rows": rows,
    }
    with OUTPUT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"output": str(OUTPUT), "metrics": payload["metrics"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(freeze() if sys.argv[1:] == ["--freeze"] else evaluate())
