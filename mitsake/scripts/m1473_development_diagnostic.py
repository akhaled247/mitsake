"""M1473 development diagnostic: reproduce M1472 clock overrun states and verify repair.

Reads only archived M1472 public pre-move states and recorded timing fields;
does not read or compare outcome fields and uses no official seeds.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MITS = ROOT / "mitsake"
if str(MITS) not in sys.path:
    sys.path.insert(0, str(MITS))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.m692_public_data import deserialize_view  # noqa: E402
from scrabble_engine.native_bridge import _ensure_trie  # noqa: E402

EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
TURNS = EXP / "M1472_main_candidate_turns.jsonl"
OUT = EXP / "M1473_development_diagnostic.json"
TARGETS = {(28, 6), (28, 8), (29, 7)}


def agent(pool: str) -> SearchAgent:
    return SearchAgent(
        seed=1,
        candidates=6,
        trials=4,
        rollout_depth=1,
        rollout_depth_ms_cap=2500.0,
        rollout_utility="legacy",
        reply_eval="max_score",
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        candidate_pool=pool,
        total_decision_deadline_ms=2000.0,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
        reject_score_sacrifice_override=True,
    )


def main() -> int:
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    selected: dict[tuple[int, int], dict] = {}
    for line in TURNS.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if row.get("event_type") != "completed_decision":
            continue
        key = (int(row["game_index"]), int(row["turn_index"]))
        if key in TARGETS:
            selected[key] = row
    if set(selected) != TARGETS:
        raise SystemExit(f"missing target archived states: {sorted(TARGETS - set(selected))}")
    states = []
    for key in sorted(selected):
        row = selected[key]
        view = deserialize_view(row["public_view_before"], lex)
        control = agent("equity")
        control._active_decision_started = time.perf_counter()
        t0 = time.perf_counter()
        control.choose(view)
        control_ms = (time.perf_counter() - t0) * 1000.0
        candidate = agent("pareto_score_leave_exposure")
        candidate._active_decision_started = time.perf_counter()
        t0 = time.perf_counter()
        candidate.choose(view)
        candidate_ms = (time.perf_counter() - t0) * 1000.0
        states.append(
            {
                "game_index": key[0],
                "turn_index": key[1],
                "recorded_m1472_candidate_decision_ms": float(row["decision_elapsed_ms"]),
                "recorded_m1472_candidate_native_call_ms": float(row["search_native_call_ms"]),
                "repaired_equity_ms": round(control_ms, 3),
                "repaired_pareto_ms": round(candidate_ms, 3),
                "repaired_pareto_over_2000": candidate_ms > 2000.0,
                "repaired_pareto_over_2100": candidate_ms > 2100.0,
            }
        )
    ok = all(
        s["repaired_pareto_ms"] < 2000.0
        and not s["repaired_pareto_over_2000"]
        and not s["repaired_pareto_over_2100"]
        for s in states
    )
    result = {
        "experiment": "M1473",
        "stage": "development_clock_diagnostic",
        "source": "archived M1472 main candidate public pre-move states and timing fields only",
        "outcome_fields_read": False,
        "official_seeds_used": False,
        "local_agent_seed": 1,
        "targets": [
            {"game_index": k[0], "turn_index": k[1]} for k in sorted(TARGETS)
        ],
        "states": states,
        "all_overruns_removed_under_2000ms": ok,
        "fix_tests": [
            "cargo test --release --manifest-path mitsake/scrabble_native/Cargo.toml --lib pareto_support_tests",
            "tests/test_search_candidate_pool.py::test_pareto_front_peeling_matches_full_dominance_reference",
            "tests/test_search_candidate_pool.py::test_native_pareto_candidate_support_matches_python_order",
        ],
        "source_sha256": {
            rel: hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
            for rel in (
                "mitsake/scrabble_native/src/search.rs",
                "mitsake/scrabble_engine/agents.py",
                "mitsake/tests/test_search_candidate_pool.py",
            )
        },
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
