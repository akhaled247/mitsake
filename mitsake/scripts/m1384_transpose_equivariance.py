"""M1384: outcome-blind transpose-equivariance screen for root selection."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "mitsake"), str(ROOT / "mitsake" / "scripts")]
import m1381_empirical_wdl_objective as m1381  # noqa: E402
import m1383_conditional_depth2 as m1383  # noqa: E402
from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.m692_public_data import deserialize_view, serialize_view  # noqa: E402
from scrabble_engine.native_bridge import native_rank_search_candidates, native_topk_static_equity  # noqa: E402

ROOTDIR = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = ROOTDIR / "M1384_transpose_equivariance_preregistration.md"
FREEZE = ROOTDIR / "M1384_source_freeze.json"
RESULT = ROOTDIR / "M1384_screen.json"
M1350_SOURCE = ROOTDIR / "M1350_main_control_turns.jsonl"
ENGINE_START = 138440001
NROOTS = 40


def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def identity(move, transpose_back: bool = False) -> str:
    placements = []
    for p in move.placements:
        row, col = (p.col, p.row) if transpose_back else (p.row, p.col)
        placements.append((int(row), int(col), str(p.letter), bool(p.is_blank)))
    payload = {"kind": move.kind, "placements": sorted(placements),
               "exchange": sorted(str(x) for x in move.exchange)}
    return json.dumps(payload, sort_keys=True, separators=(",", ":"))


def transpose_view(view):
    data = serialize_view(view)
    board = data["board"]
    data["board"] = [list(row) for row in zip(*board)]
    return deserialize_view(data, m1381.LEXICON)


def make_agent(view, seed: int):
    agent = SearchAgent(seed=seed, candidates=6, trials=4, exact_endgame=True,
        exact_endgame_tile_threshold=6, reply_eval="max_score", rollout_depth=1,
        rollout_depth_ms_cap=1800.0, reject_score_sacrifice_override=True,
        candidate_pool="equity")
    started = time.perf_counter_ns()
    chosen = agent.choose(view)
    elapsed = (time.perf_counter_ns() - started) / 1e6
    return chosen, float(elapsed), int(getattr(agent.last_stats, "simulations", 0))


def main() -> None:
    if RESULT.exists():
        raise FileExistsError(RESULT)
    m1381.load_freeze(require_model=False)
    freeze = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
    for relative, expected in freeze["files"].items():
        if file_sha(ROOT / relative) != expected:
            raise RuntimeError(f"M1384 source changed: {relative}")
    m1381.load_lexicon()
    strata, eligible = m1381.load_eligible()
    smoke, pilot, confirm = m1381.select_cohorts(strata, eligible)
    old_used = {int(smoke["source_cluster"])} | {
        int(row["source_cluster"]) for row in pilot + confirm
    }
    m1383_roots = m1383.cohorts()
    excluded = old_used | {int(row["source_cluster"]) for row in m1383_roots}
    by_cluster = {}
    for rows in strata.values():
        for row in rows:
            cluster = int(row["source_cluster"])
            if cluster in excluded:
                continue
            row = dict(row, source_dataset="M1372")
            key = hashlib.sha256(f"M1384|root|M1372|{cluster}|{row['source_turn']}".encode()).hexdigest()
            current = by_cluster.get(("M1372", cluster))
            if current is None or key < current[0]:
                by_cluster[("M1372", cluster)] = (key, row)
    hidden = {"opponent_rack", "opponent_tiles", "hidden_rack", "actual_rack", "ordered_bag", "bag_order"}
    with M1350_SOURCE.open(encoding="utf-8") as source:
        for line in source:
            raw = json.loads(line)
            public = raw.get("public_view_before")
            if (raw.get("event_type") != "completed_decision" or not isinstance(public, dict)
                    or int(raw.get("player", -1)) != int(raw.get("search_seat", -2))):
                continue
            if hidden.intersection(public):
                raise RuntimeError("M1350 public-view hidden-field violation")
            view = serialize_view(deserialize_view(public, m1381.LEXICON))
            stratum = m1381.root_stratum(view)
            if stratum is None:
                continue
            cluster = int(raw["seed"])
            row = {"source_cluster": cluster, "source_turn": int(raw["turn_index"]),
                   "public_view": view, "stratum": stratum, "source_dataset": "M1350"}
            key = hashlib.sha256(f"M1384|root|M1350|{cluster}|{row['source_turn']}".encode()).hexdigest()
            old = by_cluster.get(("M1350", cluster))
            if old is None or key < old[0]:
                by_cluster[("M1350", cluster)] = (key, row)
    selected_keys = sorted(by_cluster, key=lambda x: hashlib.sha256(
        f"M1384|cluster|{x[0]}|{x[1]}".encode()).hexdigest())[:NROOTS]
    selected = [by_cluster[k][1] for k in selected_keys]
    if len(selected) < NROOTS:
        raise RuntimeError(f"M1384 unused public roots infeasible: {len(selected)}/{NROOTS}")
    rows = []
    for i, row in enumerate(selected):
        view = deserialize_view(row["public_view"], m1381.LEXICON)
        transposed = transpose_view(view)
        ranked_values = native_topk_static_equity(view.board, view.rack, view.lexicon, k=7)
        support_a = native_rank_search_candidates(view, candidates=6, candidate_pool="equity")
        support_b = native_rank_search_candidates(transposed, candidates=6, candidate_pool="equity")
        chosen_a, ms_a, trials_a = make_agent(view, ENGINE_START + i)
        chosen_b, ms_b, trials_b = make_agent(transposed, ENGINE_START + i)
        a_ids = [identity(mv) for mv in support_a]
        b_ids = [identity(mv, transpose_back=True) for mv in support_b]
        support_set_equal = set(a_ids) == set(b_ids)
        action_a, action_b = identity(chosen_a), identity(chosen_b, transpose_back=True)
        rows.append({
            "index": i, "source_dataset": row["source_dataset"],
            "source_cluster": int(row["source_cluster"]),
            "source_turn": int(row["source_turn"]), "stratum": row["stratum"],
            "public_root_sha256": m1381.root_id(row),
            "rank6_rank7_value_delta": (float(ranked_values[5][0] - ranked_values[6][0])
                                         if len(ranked_values) >= 7 else None),
            "boundary_tie_multiplicity": sum(
                abs(float(item[0]) - float(ranked_values[5][0])) <= 1e-9
                for item in ranked_values[5:]) if len(ranked_values) >= 7 else None,
            "support_set_equal_after_mapping": support_set_equal,
            "support_order_equal_after_mapping": a_ids == b_ids,
            "mapped_action_equal": action_a == action_b,
            "decision_ms": [ms_a, ms_b], "completed_trials": [trials_a, trials_b],
        })
    elapsed = [v for row in rows for v in row["decision_ms"]]
    result = {"experiment": "M1384", "stage": "outcome_blind_screen_complete",
        "source_turns_sha256": file_sha(m1381.SOURCE),
        "m1350_source_sha256": file_sha(M1350_SOURCE),
        "preregistration_sha256": file_sha(PREREG),
        "roots": NROOTS,
        "boundary_tie_roots": sum(r["rank6_rank7_value_delta"] == 0.0 for r in rows),
        "support_set_equal": sum(r["support_set_equal_after_mapping"] for r in rows),
        "support_order_equal": sum(r["support_order_equal_after_mapping"] for r in rows),
        "mapped_action_equal": sum(r["mapped_action_equal"] for r in rows),
        "support_mismatch_action_match": sum(not r["support_set_equal_after_mapping"] and r["mapped_action_equal"] for r in rows),
        "support_match_action_mismatch": sum(r["support_set_equal_after_mapping"] and not r["mapped_action_equal"] for r in rows),
        "latency_ms": {"p50": float(np.percentile(elapsed,50)),
                       "p95": float(np.percentile(elapsed,95)), "max": float(max(elapsed))},
        "actions_differ": NROOTS - sum(r["mapped_action_equal"] for r in rows),
        "advance_to_terminal": NROOTS - sum(r["mapped_action_equal"] for r in rows) > 4,
        "rows": rows}
    RESULT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k != "rows"}, indent=2))


if __name__ == "__main__":
    main()
