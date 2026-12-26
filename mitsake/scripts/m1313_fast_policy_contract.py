"""M1313 outcome-free comparison of fast self-play and production static ranks."""
from __future__ import annotations

import dataclasses
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SEEDS = tuple(range(13113001, 13113009))
K = 6

sys.path.insert(0, str(ROOT))
from scrabble_engine.agents import GreedyAgent, SearchAgent  # noqa: E402
from scrabble_engine.evaluate import equity  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.klv2_reader import configured_klv2_path  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.moves import tie_key  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    native_list_plays,
    native_rank_search_candidates,
    native_topk_static_equity,
    _ensure_trie,
)
from scrabble_engine.tiles import Tile  # noqa: E402


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def move_key(move) -> tuple:
    return tuple(sorted((int(p.row), int(p.col), str(p.letter), bool(p.is_blank))
                        for p in move.placements))


def collect_root(lexicon, seed: int):
    game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
    agents = {0: SearchAgent(seed=seed * 31, candidates=6, trials=4, rollout_depth=1,
                             candidate_pool="equity", reply_eval="max_score",
                             rollout_utility="legacy", total_decision_deadline_ms=2000.0,
                             search_cooperative_movegen_deadline=True,
                             search_decision_deadline_reserve_ms=20.0),
              1: GreedyAgent()}
    for ply in range(100):
        if game.over:
            return None
        view = game.public_view()
        if view.player == 0 and 20 <= view.bag_count <= 45 and view.board.tile_count() >= 10:
            return view, ply
        game.apply(agents[view.player].choose(view))
    return None


def compare_case(view, label: str, lexicon) -> dict:
    _ensure_trie(lexicon)
    fast = native_topk_static_equity(view.board, view.rack, lexicon, k=K)
    production = native_rank_search_candidates(view, candidates=K, candidate_pool="equity")
    all_plays = native_list_plays(view.board, view.rack, lexicon)
    expected = sorted(all_plays,
                      key=lambda move: (equity(view.board, view.rack, move,
                                               lexicon_name=lexicon.name),
                                        move.score, tie_key(move)), reverse=True)[:K]
    fast_keys = [move_key(move) for _, move in fast]
    prod_keys = [move_key(move) for move in production]
    expected_keys = [move_key(move) for move in expected]
    prod_equities = [equity(view.board, view.rack, move, lexicon_name=lexicon.name)
                     for move in production]
    fast_value_match = all(abs(value - equity(view.board, view.rack, move,
                                              lexicon_name=lexicon.name)) <= 1e-6
                           for value, move in fast)
    monotone = all(fast[i][0] >= fast[i + 1][0] - 1e-9 for i in range(len(fast) - 1))
    fast_set, prod_set = set(fast_keys), set(prod_keys)
    fast_only, prod_only = fast_set - prod_set, prod_set - fast_set
    boundary_tie = False
    if fast_only and prod_only and len(fast_only) == len(prod_only):
        values = {move_key(move): value for value, move in fast}
        values.update({move_key(move): equity(view.board, view.rack, move,
                                               lexicon_name=lexicon.name)
                       for move in production})
        boundary_values = {values[key] for key in fast_only | prod_only}
        boundary_tie = len(boundary_values) == 1 and all(
            abs(values[key] - fast[-1][0]) <= 1e-6 for key in fast_only | prod_only
        )
    return {
        "case": label,
        "legal_play_count": len(all_plays),
        "fast_values_match_declared_equity": fast_value_match,
        "fast_values_nonincreasing": monotone,
        "production_matches_independent_full_sort": prod_keys == expected_keys,
        "sequences_equal": fast_keys == prod_keys,
        "top_action_equal": bool(fast_keys and prod_keys and fast_keys[0] == prod_keys[0]),
        "support_equal": fast_set == prod_set,
        "differences_are_equal_value_boundary_ties": boundary_tie,
        "fast_only_count": len(fast_only),
        "production_only_count": len(prod_only),
        "fast_top_values": [round(float(v), 6) for v, _ in fast],
        "production_top_values": [round(float(v), 6) for v in prod_equities],
        "fast_top_keys": fast_keys,
        "production_top_keys": prod_keys,
    }


def main() -> int:
    output = EXP / "M1313_policy_contract.json"
    if output.exists():
        raise SystemExit(f"refusing output overwrite: {output}")
    started = time.perf_counter()
    lex_path = default_lexicon_path()
    klv_path = configured_klv2_path()
    lexicon = get_cached_lexicon(lex_path)
    roots = []
    for seed in SEEDS:
        result = collect_root(lexicon, seed)
        if result is not None:
            roots.append((seed, *result))
    if len(roots) != len(SEEDS):
        raise SystemExit(f"collected {len(roots)}/{len(SEEDS)} fresh roots")

    import scrabble_native

    if not klv_path.is_file() or not scrabble_native.nwl23_klv2_loaded():
        raise SystemExit("configured NWL23 KLV2 is not loaded")
    cases = []
    for seed, view, ply in roots:
        case = compare_case(view, f"public_seed_{seed}_ply_{ply}", lexicon)
        case["game_seed"] = seed
        case["bag_count"] = view.bag_count
        case["board_tiles"] = view.board.tile_count()
        cases.append(case)
        synthetic_rack = (Tile("A", False), Tile("A", False), Tile("E", False),
                          Tile("E", False), Tile("R", False), Tile("S", False),
                          Tile("?", True))
        synthetic = dataclasses.replace(view, rack=synthetic_rack)
        synthetic_case = compare_case(synthetic, f"duplicate_blank_seed_{seed}", lexicon)
        synthetic_case["game_seed"] = seed
        cases.append(synthetic_case)

    production_ok = all(case["production_matches_independent_full_sort"] for case in cases)
    fast_contract_ok = all(case["fast_values_match_declared_equity"]
                           and case["fast_values_nonincreasing"] for case in cases)
    mismatches = [case for case in cases if not case["sequences_equal"]]
    non_tie = [case for case in mismatches if not case["differences_are_equal_value_boundary_ties"]
               and not (case["support_equal"] and case["fast_values_match_declared_equity"])]
    payload = {
        "experiment": "M1313", "stage": "PARITY_PASS_API_TIE_DIFFERENCES_ONLY"
            if production_ok and fast_contract_ok and not non_tie else "ACTIONABLE_MISMATCH_OR_CONTRACT_FAILURE",
        "game_seeds": list(SEEDS), "public_roots": len(roots),
        "cases_including_duplicate_blank": len(cases), "k": K,
        "production_full_sort_parity": production_ok,
        "fast_static_equity_contract_parity": fast_contract_ok,
        "sequence_mismatches": len(mismatches),
        "non_tie_mismatches": len(non_tie),
        "actual_root_top_action_mismatches": sum(
            not case["top_action_equal"] for case in cases if case["case"].startswith("public_")
        ),
        "cases": cases,
        "inputs": {"lexicon": str(lex_path), "lexicon_sha256": sha(lex_path),
                   "klv2": str(klv_path), "klv2_sha256": sha(klv_path),
                   "native_extension": str(Path(scrabble_native.__file__).resolve()),
                   "native_extension_sha256": sha(Path(scrabble_native.__file__).resolve()),
                   "runner_sha256": sha(Path(__file__).resolve())},
        "elapsed_seconds": time.perf_counter() - started,
        "strength_inference": False,
    }
    with output.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: value for key, value in payload.items() if key != "cases"}, indent=2))
    return 0 if production_ok and fast_contract_ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
