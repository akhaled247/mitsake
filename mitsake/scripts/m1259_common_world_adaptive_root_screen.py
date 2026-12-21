"""Native 6x4 independent vs 4-common + one top-three common trial screen."""
from __future__ import annotations

import hashlib
import json
import math
import random
from pathlib import Path

import m1254_dev_root_error_decomposition as prior
from M1127_static_exchange_opportunity_diagnostic import parse_view
from scrabble_engine.agents import SearchAgent, diagnostic_shared_trial_racks, _rank_search_candidates
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import _ensure_trie, native_diagnostic_depth2_trial_value

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUTPUT = EXP / "M1259_common_world_adaptive_root_screen.json"
CHOICE_SEED = 125903021
REFERENCE_SEED = 125903121
BOOTSTRAP_SEED = 125903221
REPLICATES = 16
WORLDS = 32
BOOTSTRAPS = 20_000


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def key(move) -> list:
    return [move.kind, [list((p.row, p.col, p.letter, p.is_blank)) for p in move.placements]]


def hierarchical_interval(rows: list[dict]) -> list[float]:
    rng = random.Random(BOOTSTRAP_SEED)
    n = len(rows)
    draws = []
    for _ in range(BOOTSTRAPS):
        sampled_rows = [rows[rng.randrange(n)] for _ in range(n)]
        position_means = []
        for row in sampled_rows:
            rep_indices = [rng.randrange(REPLICATES) for _ in range(REPLICATES)]
            world_indices = [rng.randrange(WORLDS) for _ in range(WORLDS)]
            total = sum(row["value_delta_by_rep_world"][r][w]
                        for r in rep_indices for w in world_indices)
            position_means.append(total / (REPLICATES * WORLDS))
        draws.append(sum(position_means) / n)
    draws.sort()
    return [draws[499], draws[19_499]]


def main() -> int:
    if OUTPUT.exists():
        raise SystemExit(f"refusing to overwrite {OUTPUT}")
    selected, trace_hashes = prior.trace_positions()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lexicon)
    rows = []
    for phase in ("early", "middle", "late"):
        for position in selected[phase]:
            view = parse_view(position["view"], lexicon)
            equity_roots = _rank_search_candidates(
                generate_plays(view.board, view.rack, lexicon), view,
                candidates=6, candidate_pool="equity",
            )
            if len(equity_roots) != 6:
                raise RuntimeError("expected six legal equity roots")
            root_index = {json.dumps(key(move), separators=(",", ":")): i
                          for i, move in enumerate(equity_roots)}
            paired_choices = []
            paired_times = []
            completed = []
            for rep in range(REPLICATES):
                seed = CHOICE_SEED ^ (position["cluster"] << 12) ^ (position["bag_count"] << 4) ^ rep
                pair_indices = []
                pair_times = []
                pair_work = []
                for paired in (False, True):
                    agent = SearchAgent(
                        seed=seed, candidates=6, trials=4, rollout_depth=1,
                        exact_endgame=True, candidate_pool="equity",
                        pair_trial_samples=paired, pair_trial_extra_roots=3 if paired else 0,
                        reject_score_sacrifice_override=True,
                        total_decision_deadline_ms=2000.0,
                        search_decision_deadline_reserve_ms=20.0,
                        search_cooperative_movegen_deadline=True,
                    )
                    if not agent._rust_rollout_eligible():
                        raise RuntimeError("native SearchAgent path unavailable")
                    move = agent.choose(view)
                    selected_index = root_index.get(json.dumps(key(move), separators=(",", ":")))
                    if selected_index is None:
                        raise RuntimeError("selected action outside legal equity root pool")
                    if agent.last_stats is None:
                        raise RuntimeError("SearchAgent omitted stats")
                    pair_indices.append(selected_index)
                    pair_times.append(float(agent.last_stats.full_decision_wall_ms))
                    pair_work.append(int(agent.last_stats.completed_trials))
                paired_choices.append(pair_indices)
                paired_times.append(pair_times)
                completed.append(pair_work)

            worlds = diagnostic_shared_trial_racks(
                dict(view.unseen), view.opponent_rack_size, WORLDS,
                REFERENCE_SEED ^ (position["cluster"] << 8) ^ position["bag_count"],
            )
            reference = [[float(native_diagnostic_depth2_trial_value(
                view, move, rack,
                seed=REFERENCE_SEED ^ (position["cluster"] << 20) ^ world,
                transition="legacy",
            )) for world, rack in enumerate(worlds)] for move in equity_roots]
            value_delta = [
                [reference[pair[1]][world] - reference[pair[0]][world] for world in range(WORLDS)]
                for pair in paired_choices
            ]
            work_ok = all(pair == [24, 27] for pair in completed)
            rows.append({
                "phase": phase, "cluster": position["cluster"],
                "game_index": position["game_index"], "bag_count": position["bag_count"],
                "paired_root_indices_control_treatment": paired_choices,
                "completed_work_control_treatment": completed,
                "paired_wall_ms_control_treatment": paired_times,
                "changed_choices": sum(a != b for a, b in paired_choices),
                "work_exact": work_ok,
                "value_delta_by_rep_world": value_delta,
                "mean_value_delta": sum(sum(x) for x in value_delta) / (REPLICATES * WORLDS),
            })
            print(f"{phase} cluster={position['cluster']} bag={position['bag_count']} "
                  f"changes={rows[-1]['changed_choices']}/{REPLICATES} "
                  f"work_exact={work_ok}", flush=True)

    ratios = [treatment / control for row in rows for pair in row["paired_wall_ms_control_treatment"]
              for control, treatment in [pair]]
    geo_ratio = math.exp(sum(math.log(x) for x in ratios) / len(ratios))
    means = [r["mean_value_delta"] for r in rows]
    ci = hierarchical_interval(rows)
    legal = all(r["work_exact"] for r in rows)
    payload = {
        "experiment": "M1259", "stage": "development_frozen_position_screen",
        "strength_inference_permitted": False,
        "source_cohort": "M1126 control traces; 12 outcome-blind selected positions",
        "trace_sha256": trace_hashes,
        "configuration": {"backend": "Rust native", "workers_env": 4,
                          "control": "six equity roots, four independent trials/root",
                          "treatment": "six equity roots, four common trials/root plus one common trial on top three",
                          "choice_replicates_per_position": REPLICATES,
                          "reference_worlds_per_position": WORLDS,
                          "decision_deadline_ms": 2000, "reserve_ms": 20},
        "seeds": {"choice": CHOICE_SEED, "reference": REFERENCE_SEED,
                  "bootstrap": BOOTSTRAP_SEED},
        "positions": len(rows),
        "metrics": {
            "mean_independent_value_delta_treatment_minus_control": sum(means) / len(means),
            "hierarchical_position_choice_world_ci95": ci,
            "treatment_control_wall_geometric_mean_ratio": geo_ratio,
            "changed_choice_rate": sum(r["changed_choices"] for r in rows) / (len(rows) * REPLICATES),
            "all_work_exact_24_vs_27": legal,
            "advance_gate": ci[0] > 0 and geo_ratio <= 1.05 and legal,
        },
        "bootstrap_resamples": BOOTSTRAPS,
        "rows": rows,
    }
    OUTPUT.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(OUTPUT), "metrics": payload["metrics"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
