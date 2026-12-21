"""Paired retrospective M1253 opening/reply root-value audit."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"))

import M1127_static_exchange_opportunity_diagnostic as view_codec
from scrabble_engine.agents import diagnostic_shared_trial_racks, _rank_search_candidates
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move, generate_plays
from scrabble_engine.native_bridge import _ensure_trie, native_diagnostic_depth2_trial_value
from scrabble_engine.rules import Placement

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PANEL = EXP / "M1253_panel.json"
TURNS = EXP / "M1253_turns.jsonl"
FREEZE = EXP / "M1261_M1253_opening_reply_sample_freeze.json"
OUTPUT = EXP / "M1261_M1253_opening_reply_choice_audit.json"
REFERENCE_SEED = 126103121
BOOTSTRAP_SEED = 126103221
CORRECTED_REFERENCE_SEED = 126203121
CORRECTED_BOOTSTRAP_SEED = 126203221
WORLDS = 64
BOOTSTRAPS = 20_000


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def mk(raw: dict) -> Move:
    placements = tuple(Placement(int(p["row"]), int(p["col"]), str(p["letter"]),
                                 bool(p.get("is_blank", False)))
                       for p in raw.get("placements", []))
    return Move(kind=str(raw["kind"]), placements=placements,
                exchange=tuple(raw.get("exchange", [])))


def key(move: Move) -> tuple:
    return (move.kind, tuple(sorted((p.row, p.col, p.letter, p.is_blank)
                                    for p in move.placements),), tuple(move.exchange))


def make_pairs(panel: dict, turns: list[dict]) -> list[dict]:
    games = {int(g["index"]): g for g in panel["games_detail"]}
    first: dict[int, dict] = {}
    for turn in turns:
        game = int(turn["game_index"])
        if turn["player"] == turn["search_seat"] and game not in first:
            first[game] = turn
    clusters: dict[int, list[int]] = defaultdict(list)
    for idx, game in games.items():
        clusters[int(game["pairing_key"])].append(idx)
    pairs = []
    for cluster in sorted(clusters):
        ids = clusters[cluster]
        starts = [i for i in ids if games[i]["agent_a_starts"]]
        replies = [i for i in ids if not games[i]["agent_a_starts"]]
        if len(starts) != 1 or len(replies) != 1:
            raise RuntimeError(f"cluster {cluster} is not a unique seat-swapped pair")
        start_idx, reply_idx = starts[0], replies[0]
        a, b = first[start_idx], first[reply_idx]
        fingerprint_fields = ["initial_search_rack_fingerprint",
                              "initial_opponent_rack_fingerprint",
                              "initial_remaining_bag_fingerprint"]
        if not all(a[f] == b[f] for f in fingerprint_fields):
            raise RuntimeError(f"initial deal fingerprints differ in cluster {cluster}")
        pairs.append({"pairing_key": cluster, "start_game_index": start_idx,
                      "reply_game_index": reply_idx,
                      "start_turn_index": int(a["turn_index"]),
                      "reply_turn_index": int(b["turn_index"]),
                      "fingerprints": {f: a[f] for f in fingerprint_fields}})
    if len(pairs) != 40:
        raise RuntimeError(f"expected 40 seat-swapped pairs, found {len(pairs)}")
    return pairs


def bootstrap(rows: list[dict], bootstrap_seed: int) -> dict:
    rng = random.Random(bootstrap_seed)
    sampled_means = {k: [] for k in ("opening", "reply", "reply_minus_opening")}
    for _ in range(BOOTSTRAPS):
        pairs = [rows[rng.randrange(len(rows))] for _ in rows]
        starts, replies = [], []
        for pair in pairs:
            world_ids = [rng.randrange(WORLDS // 2) for _ in range(WORLDS // 2)]
            starts.append(statistics.mean(pair["opening_delta"][i] for i in world_ids))
            replies.append(statistics.mean(pair["reply_delta"][i] for i in world_ids))
        a, b = statistics.mean(starts), statistics.mean(replies)
        sampled_means["opening"].append(a)
        sampled_means["reply"].append(b)
        sampled_means["reply_minus_opening"].append(b - a)
    return {k: [sorted(v)[499], sorted(v)[19_499]] for k, v in sampled_means.items()}


def evaluate(turn: dict, lexicon, pairing_key: int, role: str,
             candidates: int, reference_seed: int) -> dict:
    view = view_codec.parse_view(turn["public_view_before"], lexicon)
    roots = _rank_search_candidates(generate_plays(view.board, view.rack, lexicon), view,
                                    candidates=candidates, candidate_pool="equity_score_union")
    if not roots:
        raise RuntimeError(f"empty legal candidate pool for cluster {pairing_key} {role}")
    actual = mk(turn["move_before"])
    actual_key = key(actual)
    root_keys = [key(m) for m in roots]
    included = actual_key in root_keys
    if not included:
        raise RuntimeError(f"played action omitted from candidate union for cluster {pairing_key} {role}")
    if len(roots) > 2 * candidates:
        raise RuntimeError(f"candidate union exceeds registered cap for cluster {pairing_key} {role}")
    actions = list(roots)
    seed = reference_seed ^ (pairing_key << 9)
    racks = diagnostic_shared_trial_racks(dict(view.unseen), view.opponent_rack_size,
                                          WORLDS, seed)
    values = [[float(native_diagnostic_depth2_trial_value(
        view, move, rack, seed=seed ^ world, transition="legacy"))
        for world, rack in enumerate(racks)] for move in actions]
    best = max(range(len(roots)), key=lambda i: (statistics.mean(values[i][:32]), -i))
    actual_index = root_keys.index(actual_key)
    delta = [values[best][w] - values[actual_index][w] for w in range(32, WORLDS)]
    return {"game_index": int(turn["game_index"]), "turn_index": int(turn["turn_index"]),
            "actual_action_in_candidate_union": included, "root_count": len(roots),
            "discovery_best_index": best, "heldout_delta": delta,
            "mean_heldout_delta": statistics.mean(delta)}


def main() -> int:
    panel = json.loads(PANEL.read_text(encoding="utf-8"))
    turns = [json.loads(line) for line in TURNS.read_text(encoding="utf-8").splitlines()]
    source_hashes = {PANEL.name: sha(PANEL), TURNS.name: sha(TURNS)}
    turns_by_id = {(int(t["game_index"]), int(t["turn_index"])): t for t in turns
                   if t["player"] == t["search_seat"]}
    if sys.argv[1:] == ["--freeze"]:
        if FREEZE.exists():
            raise SystemExit(f"refusing to overwrite {FREEZE}")
        pairs = make_pairs(panel, turns)
        FREEZE.write_text(json.dumps({"experiment": "M1261",
            "stage": "sample_frozen_before_reference_evaluation",
            "source_sha256": source_hashes, "pairs": pairs}, indent=2) + "\n", encoding="utf-8")
        print(f"frozen {len(pairs)} same-deal start/reply pairs; source hashes recorded")
        return 0
    corrected = sys.argv[1:] == ["--corrected"]
    if sys.argv[1:] and not corrected:
        raise SystemExit("usage: m1261_m1253_opening_reply_choice_audit.py [--freeze|--corrected]")
    if corrected:
        corrected_output = EXP / "M1262_M1253_opening_reply_choice_audit.json"
        if corrected_output.exists():
            raise SystemExit(f"refusing to overwrite {corrected_output}")
    else:
        corrected_output = OUTPUT
    if not corrected and OUTPUT.exists():
        raise SystemExit(f"refusing to overwrite {OUTPUT}")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if frozen["source_sha256"] != source_hashes:
        raise RuntimeError("source hashes differ from frozen M1261 sample")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lexicon)
    wall0, cpu0 = time.perf_counter(), time.process_time()
    rows = []
    ref_seed = CORRECTED_REFERENCE_SEED if corrected else REFERENCE_SEED
    boot_seed = CORRECTED_BOOTSTRAP_SEED if corrected else BOOTSTRAP_SEED
    candidates = 6 if corrected else 12
    for pair in frozen["pairs"]:
        opening = evaluate(turns_by_id[(pair["start_game_index"], pair["start_turn_index"])],
                           lexicon, int(pair["pairing_key"]), "opening", candidates, ref_seed)
        reply = evaluate(turns_by_id[(pair["reply_game_index"], pair["reply_turn_index"])],
                         lexicon, int(pair["pairing_key"]), "reply", candidates, ref_seed)
        rows.append({"pairing_key": pair["pairing_key"], "opening": opening,
                     "reply": reply, "opening_delta": opening["heldout_delta"],
                     "reply_delta": reply["heldout_delta"]})
        print(f"cluster={pair['pairing_key']} opening={opening['mean_heldout_delta']:.2f} "
              f"reply={reply['mean_heldout_delta']:.2f}", flush=True)
    cis = bootstrap(rows, boot_seed)
    opening_mean = statistics.mean(r["opening"]["mean_heldout_delta"] for r in rows)
    reply_mean = statistics.mean(r["reply"]["mean_heldout_delta"] for r in rows)
    payload = {
        "experiment": "M1262" if corrected else "M1261",
        "stage": "corrected_retrospective_opening_reply_audit" if corrected else
                 "retrospective_paired_opening_reply_forensic_audit",
        "strength_inference_permitted": False,
        "preregistration": "M1262_M1253_opening_reply_choice_audit_preregistration.md" if corrected else
                           "M1261_M1253_opening_reply_choice_audit_preregistration.md",
        "protocol_status": "corrected_fresh_reference" if corrected else
                           "INVALID_ROOT_POOL_COUNT_12_TO_24_NOT_12",
        "sample_freeze": FREEZE.name, "source_sha256": source_hashes,
        "candidate_roots_per_source": candidates, "maximum_union_root_count": 2 * candidates,
        "reference_seed": ref_seed, "bootstrap_seed": boot_seed,
        "bootstrap_resamples": BOOTSTRAPS, "pairs": len(rows), "worlds_per_position": WORLDS,
        "metrics": {"opening_mean_heldout_delta": opening_mean,
                    "reply_mean_heldout_delta": reply_mean,
                    "reply_minus_opening": reply_mean - opening_mean,
                    "paired_cluster_world_bootstrap_ci95": cis,
        "actual_action_outside_candidate_union": sum(
                        not r[role]["actual_action_in_candidate_union"]
                        for r in rows for role in ("opening", "reply"))},
        "wall_seconds": time.perf_counter() - wall0,
        "cpu_seconds": time.process_time() - cpu0,
        "rows": rows,
    }
    corrected_output.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(corrected_output), "metrics": payload["metrics"],
                      "wall_seconds": payload["wall_seconds"], "cpu_seconds": payload["cpu_seconds"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
