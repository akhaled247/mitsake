"""M1351 outcome-blind preflight for bag-emptying immediate rack-out exposure."""
from __future__ import annotations

import copy
import hashlib
import json
import os
import random
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble/AI_Vault/experiments"
PREREG = EXP / "M1351_bag_empty_boundary_preflight_preregistration.md"
OUT = EXP / "M1351_bag_empty_boundary_preflight.json"
INPUTS = {
    "control": EXP / "M1350_main_control_turns.jsonl",
    "treatment": EXP / "M1350_main_treatment_turns.jsonl",
}
AUDITS = {
    "control": EXP / "M1350_main_control_audit.json",
    "treatment": EXP / "M1350_main_treatment_audit.json",
}
sys.path.insert(0, str(ROOT))

from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.macondo_move import parse_macondo_play_line  # noqa: E402
from scrabble_engine.m692_public_data import deserialize_view  # noqa: E402
from scrabble_engine.moves import tie_key  # noqa: E402
from scrabble_engine.native_bridge import native_list_plays  # noqa: E402
from scrabble_engine.tiles import Tile  # noqa: E402


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def action_id(row: dict) -> str:
    public_id = f"{row['experiment_id']}:{row['seed']}:{row['game_index']}:{row['turn_index']}"
    return hashlib.sha256(public_id.encode("utf-8")).hexdigest()


def remove_placed(rack: tuple[Tile, ...], move) -> list[Tile]:
    remaining = list(rack)
    for placement in move.placements:
        used = Tile("?", True) if placement.is_blank else Tile(placement.letter, False)
        try:
            remaining.remove(used)
        except ValueError as exc:
            raise RuntimeError("visible move consumes a tile absent from its public rack") from exc
    return remaining


def main() -> int:
    if OUT.exists() or not PREREG.is_file():
        raise SystemExit("M1351 output exists or preregistration is missing")
    os.environ["SCRABBLE_ENGINE"] = "rust"
    lexicon_path = default_lexicon_path()
    lexicon = get_cached_lexicon(lexicon_path)
    import scrabble_native

    extension = sys.modules.get("scrabble_native.scrabble_native")
    extension_path = Path(getattr(extension, "__file__", ""))
    if not extension_path.is_file() or extension_path.suffix.lower() != ".pyd":
        raise RuntimeError("M1351 could not identify the loaded native extension binary")

    input_hashes = {}
    for arm, audit_path in AUDITS.items():
        audit = json.loads(audit_path.read_text(encoding="utf-8"))
        turn_path = INPUTS[arm]
        if audit.get("stage") != "integrity_pass" or audit.get("outcome_fields_excluded") is not True:
            raise RuntimeError(f"M1350 {arm} blind audit is not clean")
        if audit.get("input_sha256", {}).get(turn_path.name) != sha(turn_path):
            raise RuntimeError(f"M1350 {arm} turn telemetry changed after audit")
        input_hashes[turn_path.name] = sha(turn_path)

    frozen_paths = (
        Path(__file__).resolve(), PREREG, Path(__file__).with_name("m1247_view_generation_audit.py"),
        ROOT / "scrabble_engine/native_bridge.py", ROOT / "scrabble_engine/macondo_move.py",
        ROOT / "scrabble_engine/m692_public_data.py", ROOT / "scrabble_engine/moves.py",
        ROOT / "scrabble_engine/board.py", ROOT / "scrabble_engine/tiles.py",
        Path(scrabble_native.__file__).resolve(), extension_path, lexicon_path,
        *AUDITS.values(), *INPUTS.values(),
    )
    freeze = {str(path.relative_to(REPO)) if path.is_relative_to(REPO) else str(path): sha(path)
              for path in frozen_paths}

    candidates = []
    eligible_state_count = 0
    parsed_action_count = 0
    for arm, path in INPUTS.items():
        with path.open(encoding="utf-8-sig") as stream:
            for line_no, line in enumerate(stream, 1):
                row = json.loads(line)
                # Deliberately access only preregistered public-action fields.
                if row.get("agent_id") != "search" or row.get("public_view_before") is None:
                    continue
                view = deserialize_view(row["public_view_before"], lexicon)
                if not 1 <= int(view.bag_count) <= 6:
                    continue
                eligible_state_count += 1
                if int(row.get("bag_count_after", -1)) != 0:
                    continue
                move = parse_macondo_play_line(view.board, row["move_notation"], lexicon)
                parsed_action_count += 1
                if move.kind != "play" or len(move.placements) < view.bag_count:
                    raise RuntimeError(f"bag-emptying telemetry move mismatch at {path.name}:{line_no}")
                if len(move.placements) >= len(view.rack):
                    continue
                legal = native_list_plays(view.board, view.rack, lexicon)
                safe = [m for m in legal if len(m.placements) < view.bag_count]
                if not safe:
                    continue
                candidates.append({
                    "arm": arm, "seed": int(row["seed"]), "game_index": int(row["game_index"]),
                    "turn_index": int(row["turn_index"]), "root_id": action_id(row),
                    "view": view, "actual": move,
                    "safe": max(safe, key=lambda m: (m.score, tie_key(m))),
                })

    # Deterministic one-root-per-seed selection uses only the public root identifier.
    selected = {}
    for row in candidates:
        selected.setdefault(row["seed"], []).append(row)
    roots = [min(rows, key=lambda r: r["root_id"]) for _, rows in sorted(selected.items())]

    started = time.perf_counter()
    root_results = []
    for root in roots:
        view, move = root["view"], root["actual"]
        unseen = []
        for letter, count in sorted(view.unseen.items()):
            unseen.extend([Tile("?", True) if letter == "?" else Tile(letter, False)] * int(count))
        bag_size = int(view.bag_count)
        opponent_size = int(view.opponent_rack_size)
        if len(unseen) != bag_size + opponent_size:
            raise RuntimeError("public unseen-tile partition does not match rack and bag sizes")
        own_remaining = remove_placed(view.rack, move)
        if len(unseen) < opponent_size:
            raise RuntimeError("public unseen multiset is too small for opponent rack")

        after_board = copy.deepcopy(view.board)
        for placement in move.placements:
            after_board.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
        rng_seed = int(root["root_id"][:16], 16)
        rng = random.Random(rng_seed)
        threat_count = 0
        rackout_count = 0
        for _ in range(128):
            indices = set(rng.sample(range(len(unseen)), opponent_size))
            opponent_rack = [tile for i, tile in enumerate(unseen) if i in indices]
            drawn = [tile for i, tile in enumerate(unseen) if i not in indices]
            own_after = own_remaining + drawn
            replies = native_list_plays(after_board, opponent_rack, lexicon)
            rackout = any(len(reply.placements) == len(opponent_rack) for reply in replies)
            if rackout:
                rackout_count += 1
                root_spread = float(view.scores[view.player] + move.score - view.scores[1 - view.player])
                if root_spread - 2 * sum(tile.value for tile in own_after) < 0:
                    threat_count += 1

        root_results.append({
            "arm": root["arm"], "seed_cluster": root["seed"], "game_index": root["game_index"],
            "turn_index": root["turn_index"], "bag_before": bag_size,
            "actual_score": int(move.score), "safe_score": int(root["safe"].score),
            "safe_score_sacrifice": int(move.score - root["safe"].score),
            "rack_partitions": 128, "rackout_opportunities": rackout_count,
            "losing_rackout_opportunities": threat_count,
            "rackout_probability": rackout_count / 128,
            "losing_rackout_probability": threat_count / 128,
        })

    threat_clusters = sum(r["losing_rackout_opportunities"] > 0 for r in root_results)
    mean_risk = (sum(r["losing_rackout_probability"] for r in root_results) / len(root_results)
                 if root_results else 0.0)
    sacrifice = sorted(r["safe_score_sacrifice"] for r in root_results)
    median_sacrifice = ((sacrifice[(len(sacrifice) - 1) // 2] + sacrifice[len(sacrifice) // 2]) / 2
                        if sacrifice else None)
    advance = len(root_results) >= 10 and threat_clusters >= 5 and mean_risk >= 0.05 and median_sacrifice <= 10
    result = {
        "experiment": "M1351", "stage": "OUTCOME_BLIND_MECHANISM_PREFLIGHT",
        "source": "M1350 audited public turn telemetry; only preregistered public fields read",
        "eligible_public_search_states_bag_1_to_6": eligible_state_count,
        "visible_bag_emptying_actions_parsed": parsed_action_count,
        "selected_roots": len(root_results), "roots_with_sampled_losing_rackout": threat_clusters,
        "mean_sampled_losing_rackout_probability": mean_risk,
        "median_safe_score_sacrifice": median_sacrifice,
        "advance_to_terminal_value_screen": bool(advance),
        "decision_wall_ms": (time.perf_counter() - started) * 1000.0,
        "source_freeze_sha256": freeze, "turn_input_sha256": input_hashes,
        "roots": root_results,
    }
    with OUT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: value for key, value in result.items() if key != "roots"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
