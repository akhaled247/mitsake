"""Equal-or-lower-work equity vs score-diverse root admission diagnostic."""
from __future__ import annotations

import hashlib
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import (
    SearchAgent, _board_after, _rank_search_candidates, _rollout_trial_value, _sample_tiles,
)
from scrabble_engine.klv2_reader import configured_klv2_path, lexicon_uses_klv2
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.moves import generate_plays, notation
from scrabble_engine.search_sampling import stable_candidate_id
from scrabble_engine.search_stats import SearchStats

EXPERIMENTS = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXPERIMENTS / "M1198_score_diverse_root_admission_preregistration.md"
PROGRESS = EXPERIMENTS / "M1198_score_diverse_root_admission_progress.jsonl"
OUTPUT = EXPERIMENTS / "M1198_score_diverse_root_admission_results.json"
BOOTSTRAP_SEED = 11980001
HOLDOUTS = 128


def _normalize(raw: dict) -> dict:
    board = raw["board"]
    if not isinstance(board, list) or len(board) != 15:
        raise ValueError("invalid public board")
    grid = []
    for row in board:
        if isinstance(row, str) and len(row) == 15:
            grid.append([None if cell == "." else cell for cell in row])
        elif isinstance(row, list) and len(row) == 15:
            grid.append(row)
        else:
            raise ValueError("invalid public board row")
    return {
        "board": grid,
        "rack": list(raw["rack"]) if isinstance(raw["rack"], str) else raw["rack"],
        "unseen": raw["unseen"],
        "opponent_rack_size": int(raw["opponent_rack_size"]),
        "bag_count": int(raw["bag_count"]),
        "scores": [int(score) for score in raw["scores"]],
        "player": int(raw["actor_seat"]),
        "endgame_mode": "wespa_double",
        "consecutive_zeros": int(raw["consecutive_zeros"]),
    }


def _select(lexicon) -> tuple[list[dict], dict[str, str]]:
    selected, hashes = [], {}
    for cluster in range(31, 41):
        path = EXPERIMENTS / f"M1126_control_cluster{cluster:02d}_game0.trace.jsonl"
        if not path.is_file():
            raise FileNotFoundError(path)
        rel = str(path.relative_to(ROOT))
        hashes[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
        found = None
        for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not line:
                continue
            event = json.loads(line)
            if event.get("event") != "decision_start" or event.get("engine") != "Mitsake":
                continue
            raw = event.get("view")
            if not isinstance(raw, dict) or not 16 <= int(raw["bag_count"]) <= 45:
                continue
            public = _normalize(raw)
            view = deserialize_view(public, lexicon)
            if generate_plays(view.board, view.rack, lexicon):
                found = {"cluster": cluster, "path": rel, "line": line_no, "view": public}
                break
        if found is None:
            raise ValueError(f"cluster {cluster} has no eligible legal-play view")
        selected.append(found)
    return selected, hashes


def _choose(view, *, seed: int, roots: int, pool: str, lexicon) -> tuple[str, float, int, set[int]]:
    plays = generate_plays(view.board, view.rack, lexicon)
    ranked = _rank_search_candidates(plays, view, candidates=roots, candidate_pool=pool)
    agent = SearchAgent(
        seed=seed, candidates=roots, trials=4, rollout_depth=1,
        exact_endgame=True, exact_endgame_tile_threshold=6,
        reply_eval="max_score", rollout_utility="legacy", pair_trial_samples=True,
        candidate_pool=pool, reject_score_sacrifice_override=True,
    )
    started = time.perf_counter()
    move = agent.choose(view)
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    legal_keys = {candidate.placement_key() for candidate in plays}
    if move.kind != "play" or move.placement_key() not in legal_keys:
        raise ValueError("selected root is not a legal play")
    ids = {int(move_id) for move_id in (_stable_id(m) for m in ranked)}
    return notation(view.board, move), elapsed_ms, len(ranked), ids


def _stable_id(move) -> int:
    return stable_candidate_id(move)


def _ci(values: dict[int, float]) -> list[float]:
    rng = random.Random(BOOTSTRAP_SEED)
    keys = sorted(values)
    samples = sorted(sum(values[rng.choice(keys)] for _ in keys) / len(keys) for _ in range(20_000))
    return [samples[int(.025 * len(samples))], samples[min(len(samples) - 1, int(.975 * len(samples)))]]


def _source_hashes(native: Path, klv: Path) -> dict[str, str]:
    files = sorted((ROOT / "mitsake" / "scrabble_engine").glob("*.py")) + [native, default_lexicon_path(), klv]
    return {str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path):
            hashlib.sha256(path.read_bytes()).hexdigest() for path in files}


def main() -> int:
    if PROGRESS.exists() or OUTPUT.exists():
        raise FileExistsError("refusing to overwrite M1198 artifacts")
    lex = get_cached_lexicon(default_lexicon_path())
    if not lexicon_uses_klv2(lex.name):
        raise RuntimeError("M1198 requires local NWL23 KLV2")
    klv = configured_klv2_path()
    if not klv.is_file():
        raise FileNotFoundError(klv)
    native_dir = ROOT / "mitsake" / ".venv" / "Lib" / "site-packages" / "scrabble_native"
    native_files = sorted(native_dir.glob("scrabble_native*.pyd"))
    if len(native_files) != 1:
        raise RuntimeError(f"expected one native extension, found {len(native_files)}")
    positions, input_hashes = _select(lex)
    rows = []
    for index, item in enumerate(positions):
        view = deserialize_view(item["view"], lex)
        seed = 11980000 + item["cluster"] * 10 + 1
        control, control_ms, nc, cids = _choose(view, seed=seed, roots=6, pool="equity", lexicon=lex)
        treatment, treatment_ms, nt, tids = _choose(view, seed=seed, roots=3,
                                                     pool="equity_score_union", lexicon=lex)
        if nt > nc or nt > 6:
            raise ValueError(f"score-diverse pool exceeds control root work at cluster {item['cluster']}")
        legal_moves = generate_plays(view.board, view.rack, lex)
        action_map = {notation(view.board, move): move for move in legal_moves}
        if control not in action_map or treatment not in action_map:
            raise ValueError("root action failed independent legality map")
        holdout_seed = 11981000 + item["cluster"] * 10 + 1
        rng = random.Random(holdout_seed)
        sampled_racks = [_sample_tiles(view.unseen, view.opponent_rack_size, rng) for _ in range(HOLDOUTS)]
        cm, tm = action_map[control], action_map[treatment]
        cb, tb = _board_after(view.board, cm), _board_after(view.board, tm)
        deltas = []
        for rack in sampled_racks:
            cv = _rollout_trial_value(view, cm, cb, rack, reply_eval="max_score",
                                      rollout_utility="legacy", stats=SearchStats())
            tv = _rollout_trial_value(view, tm, tb, rack, reply_eval="max_score",
                                      rollout_utility="legacy", stats=SearchStats())
            deltas.append(tv - cv)
        row = {
            "cluster": item["cluster"], "trace_path": item["path"], "trace_line": item["line"],
            "view_sha256": hashlib.sha256(json.dumps(item["view"], sort_keys=True,
                                                       separators=(",", ":")).encode()).hexdigest(),
            "search_seed": seed, "holdout_seed": holdout_seed,
            "control_equity6": {"action": control, "candidate_count": nc, "root_ids": sorted(cids),
                                "elapsed_ms": control_ms},
            "treatment_union3plus3": {"action": treatment, "candidate_count": nt,
                                      "root_ids": sorted(tids), "elapsed_ms": treatment_ms},
            "root_overlap": len(cids & tids), "action_changed": control != treatment,
            "holdout_worlds": HOLDOUTS, "holdout_deltas": deltas,
            "heldout_delta_treatment_minus_control": sum(deltas) / HOLDOUTS,
        }
        rows.append(row)
        with PROGRESS.open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(json.dumps(row, separators=(",", ":")) + "\n")
            stream.flush()
            import os
            os.fsync(stream.fileno())
        print(f"completed {index + 1}/10 clusters", flush=True)

    cluster_values = {row["cluster"]: row["heldout_delta_treatment_minus_control"] for row in rows}
    mean_delta = sum(cluster_values.values()) / len(cluster_values)
    result = {
        "experiment_id": "M1198", "status": "COMPLETE_DIAGNOSTIC_ONLY",
        "preregistration_sha256": hashlib.sha256(PREREG.read_bytes()).hexdigest(),
        "input_file_sha256": input_hashes, "source_hashes": _source_hashes(native_files[0], klv),
        "clusters": 10, "positions": 10,
        "action_changes": sum(row["action_changed"] for row in rows),
        "mean_heldout_utility_delta_union_minus_equity": mean_delta,
        "cluster_bootstrap_95_ci": _ci(cluster_values),
        "bootstrap_seed": BOOTSTRAP_SEED, "bootstrap_replicates": 20_000,
        "holdout_worlds_per_position": HOLDOUTS, "position_results": rows,
        "interpretation": "One-reply utility only; no match-strength inference.",
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in (
        "status", "action_changes", "mean_heldout_utility_delta_union_minus_equity",
        "cluster_bootstrap_95_ci",
    )}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
