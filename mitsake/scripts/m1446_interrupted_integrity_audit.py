"""Integrity-only closeout for the interrupted M1446 confirmation.

This audit intentionally parses only root/seed/world/action-hash prefixes from
partial progress lines. It never reads, prints, aggregates, or classifies MP or
spread values.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
SOURCE = EXP / "M1446_source_freeze_v2.json"
LOCK = EXP / "M1446_actions_locked.json"
ACTION_FREEZE = EXP / "M1446_actions_freeze.json"
SMOKE = EXP / "M1446_smoke_nativefreeze_verified.json"
PROGRESS = EXP / "M1446_progress.jsonl"
RESULT = EXP / "M1446_results.json"
OUTPUT = EXP / "M1446_interrupted_audit.json"

PREFIX = re.compile(
    rb'^\{"root":([0-9]+),"seed":([0-9]+),"world":([0-9]+),'
    rb'"action_hash":"([0-9a-f]{64})"'
)


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def action_hash(move: dict) -> str:
    payload = {
        "kind": move["kind"],
        "placements": sorted((int(p["row"]), int(p["col"]), str(p["letter"]),
                               bool(p["is_blank"])) for p in move["placements"]),
        "exchange": list(move["exchange"]),
    }
    data = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def check_move_shape(move: dict) -> None:
    require(move["kind"] in ("play", "exchange", "pass"), "unknown locked move kind")
    placements = move["placements"]
    exchange = move["exchange"]
    if move["kind"] == "play":
        require(bool(placements) and not exchange, "malformed locked play")
        for p in placements:
            require(0 <= int(p["row"]) < 15 and 0 <= int(p["col"]) < 15,
                    "locked placement outside board")
            require(len(str(p["letter"])) == 1, "malformed locked letter")
    elif move["kind"] == "exchange":
        require(not placements and bool(exchange), "malformed locked exchange")
    else:
        require(not placements and not exchange, "malformed locked pass")


def main() -> int:
    require(not RESULT.exists(), "unexpected completed result; use completion audit")
    source = json.loads(SOURCE.read_text(encoding="utf-8"))
    source_hashes = source["sha256"]
    current_hashes = {name: sha(ROOT / Path(name)) for name in source_hashes}
    source_match = current_hashes == source_hashes

    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    action_freeze = json.loads(ACTION_FREEZE.read_text(encoding="utf-8"))
    action_hash_match = action_freeze["action_lock_sha256"] == sha(LOCK)
    source_freeze_match = action_freeze["source_freeze_sha256"] == sha(SOURCE)
    require(source_match, "frozen source/build/lexicon mismatch; cannot replay locked actions safely")
    require(action_hash_match and source_freeze_match, "action-lock freeze mismatch")
    require(lock["stage"] == "actions_locked", "unexpected formal lock stage")
    roots = lock["roots"]
    require(len(roots) == 24, "formal root lock count mismatch")
    require(len({int(r["seed"]) for r in roots}) == 24, "duplicate locked root seed")

    smoke = json.loads(SMOKE.read_text(encoding="utf-8"))
    require(smoke["stage"] == "smoke_actions", "smoke stage mismatch")
    require(smoke["summary"]["roots"] == 6, "smoke root count mismatch")
    require({r["phase"] for r in smoke["roots"]} == {"early", "middle"},
            "smoke phase coverage mismatch")
    replay = smoke["smoke_replay"]
    require(replay["terminal_branches_replayed"] == 8, "smoke terminal replay count mismatch")
    require(replay["public_unseen_conservation"] is True, "smoke unseen conservation failed")
    require(replay["shared_world_per_root"] is True, "smoke world pairing failed")

    expected_keys: set[tuple[int, int, str]] = set()
    action_counts: list[int] = []
    policy_action_count = 0
    unique_action_count = 0
    for root_index, root in enumerate(roots):
        actions = {a["action_hash"]: a for a in root["unique_actions"]}
        require(actions, f"root {root_index} has no locked action")
        require(len(actions) == len(root["unique_actions"]), "duplicate unique action hash")
        action_counts.append(len(actions))
        for action_hash_value, action in actions.items():
            check_move_shape(action["move"])
            require(action_hash(action["move"]) == action_hash_value,
                    "unique move/hash mismatch")
            unique_action_count += 1
        for policy, row in root["policies"].items():
            check_move_shape(row["move"])
            computed = action_hash(row["move"])
            require(computed == row["action_hash"], f"{policy} move/hash mismatch")
            require(computed in actions, f"{policy} move absent from unique action lock")
            policy_action_count += 1
        for world in range(8):
            expected_keys.update((root_index, world, locked_hash) for locked_hash in actions)

    seen: set[tuple[int, int, str]] = set()
    pair_action_counts: Counter[tuple[int, int]] = Counter()
    duplicate_rows = 0
    malformed_rows = 0
    row_count = 0
    with PROGRESS.open("rb") as stream:
        for line in stream:
            row_count += 1
            match = PREFIX.match(line)
            if match is None:
                malformed_rows += 1
                continue
            root_index, seed, world = map(int, match.group(1, 2, 3))
            row_action_hash = match.group(4).decode("ascii")
            if not (0 <= root_index < len(roots)) or not (0 <= world < 8):
                malformed_rows += 1
                continue
            if seed != int(roots[root_index]["seed"]):
                malformed_rows += 1
                continue
            key = (root_index, world, row_action_hash)
            if key not in expected_keys:
                malformed_rows += 1
                continue
            if key in seen:
                duplicate_rows += 1
            else:
                seen.add(key)
                pair_action_counts[(root_index, world)] += 1
    require(malformed_rows == 0, "partial progress key integrity failure")
    missing = expected_keys - seen
    complete_world_pairs = sum(
        pair_action_counts[(root_index, world)] == action_counts[root_index]
        for root_index in range(len(roots)) for world in range(8)
    )
    partial_world_pairs = sum(
        0 < pair_action_counts[(root_index, world)] < action_counts[root_index]
        for root_index in range(len(roots)) for world in range(8)
    )
    started_world_pairs = len(pair_action_counts)
    expected_world_pairs = len(roots) * 8
    require(len(seen) + len(missing) == len(expected_keys), "missing-key arithmetic mismatch")
    require(row_count == len(seen) + duplicate_rows, "progress row/duplicate arithmetic mismatch")

    audit = {
        "experiment": "M1446",
        "status": "INTERRUPTED / NO CONFIRMATION",
        "reason": "Owner-directed stop before all terminal continuations completed; serial static continuations were consuming excessive wall time. No confirmation gate or strength result was evaluated.",
        "source_freeze_matches": source_match,
        "action_lock_hash_matches": action_hash_match,
        "action_source_freeze_matches": source_freeze_match,
        "locked_roots": len(roots),
        "locked_distinct_action_count": unique_action_count,
        "locked_policy_outputs_hash_checked": policy_action_count,
        "locked_action_shape_checks": unique_action_count + policy_action_count,
        "locked_action_legality_provenance": "Each locked action is a serialized output from the hash-frozen SearchAgent/native move generators. The disjoint smoke replay applied all 8 distinct policy-action branches successfully. This closeout does not rerun all-root move generation.",
        "smoke_roots": len(smoke["roots"]),
        "smoke_terminal_branches_replayed": replay["terminal_branches_replayed"],
        "expected_action_world_rows": len(expected_keys),
        "recorded_progress_rows": row_count,
        "unique_recorded_action_world_rows": len(seen),
        "duplicate_progress_rows": duplicate_rows,
        "missing_action_world_rows": len(missing),
        "expected_root_world_pairs": expected_world_pairs,
        "started_root_world_pairs": started_world_pairs,
        "complete_root_world_pairs": complete_world_pairs,
        "partial_root_world_pairs": partial_world_pairs,
        "unstarted_root_world_pairs": expected_world_pairs - started_world_pairs,
        "progress_keys_only_examined": True,
        "outcome_values_read_or_aggregated": False,
        "undisclosed_disposition": "All partial outcome rows remain unreported and unaggregated. The entire M1446 confirmation world grid is retired; neither recorded nor missing worlds may be resumed or reused.",
        "confirmation_world_grid_retired": True,
    }
    OUTPUT.write_text(json.dumps(audit, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(audit, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
