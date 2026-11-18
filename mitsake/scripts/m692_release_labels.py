"""Release only selected rack compositions after the M692 prediction freeze."""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
COHORT = EXP / "M-692_public_cohort.json"
PREDICTIONS = EXP / "M-692_predictions.json"
PREDICTION_FREEZE = EXP / "M-692_prediction_freeze.json"
OUT = EXP / "M-692_labels.json"
sys.path.insert(0, str(ENGINE))

from scrabble_engine.agents import RandomAgent  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.m692_public_data import (  # noqa: E402
    public_transition_hash, serialize_move, serialize_view,
)
TILE_TYPES = tuple("ABCDEFGHIJKLMNOPQRSTUVWXYZ?")


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _verify_prediction_freeze() -> tuple[dict, dict, dict]:
    prediction_bytes = PREDICTIONS.read_bytes()
    predictions = json.loads(prediction_bytes)
    freeze = json.loads(PREDICTION_FREEZE.read_text(encoding="utf-8"))
    freeze_payload = dict(freeze)
    freeze_hash = freeze_payload.pop("freeze_sha256", None)
    if freeze_hash != _sha(json.dumps(
            freeze_payload, sort_keys=True, separators=(",", ":")).encode()):
        raise RuntimeError("M692 prediction-freeze self-hash mismatch")
    if freeze.get("predictions_file_sha256") != _sha(prediction_bytes):
        raise RuntimeError("M692 predictions changed after label freeze")
    if freeze.get("predictions_sha256") != predictions.get("predictions_sha256"):
        raise RuntimeError("M692 prediction payload hash mismatch")
    if predictions.get("status") != "PREDICTIONS_FROZEN":
        raise RuntimeError("M692 predictions were not frozen before labels")
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    if predictions.get("public_cohort_sha256") != cohort.get("collection_sha256"):
        raise RuntimeError("M692 frozen predictions do not match public cohort")
    return predictions, freeze, cohort


def _coverage_preflight(pred_rows: list[dict], min_pairs: int = 20) -> tuple[int, int, int]:
    count = len(pred_rows)
    if count < min_pairs:
        raise RuntimeError("M692 selected group floor failed; labels remain unopened")
    minimum_coverage = math.ceil(0.75 * count)
    exact_ok = sum(row["exact"]["status"] == "PASS" for row in pred_rows)
    particle_ok = sum(row["particle"]["status"] == "PASS" for row in pred_rows)
    complete_pairs = sum(row["exact"]["status"] == row["particle"]["status"] == "PASS"
                         for row in pred_rows)
    if min(exact_ok, particle_ok) < minimum_coverage or complete_pairs < min_pairs:
        raise RuntimeError("M692 prediction coverage/paired-group gate failed; labels remain unopened")
    if any(float(row["exact"].get("elapsed_ms", 0.0)) > 2000.0
           for row in pred_rows if row["exact"]["status"] == "PASS"):
        raise RuntimeError("M692 exact hard maximum failed; labels remain unopened")
    return exact_ok, particle_ok, complete_pairs


def main() -> None:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite one-shot M692 labels")
    predictions, freeze, cohort = _verify_prediction_freeze()
    if len(cohort["rows"]) < 20:
        raise RuntimeError("M692 group floor failed; labels remain unopened")
    rows_by_id = {f"{row['source_seed']}:{row['turn_index']}:{row['observer_seat']}": row
                  for row in cohort["rows"]}
    pred_rows = predictions["predictions"]
    if len(rows_by_id) != len(cohort["rows"]) or len(pred_rows) != len(rows_by_id):
        raise RuntimeError("M692 cohort/prediction identities are not one-to-one")
    _coverage_preflight(pred_rows)

    lexicon = get_cached_lexicon(default_lexicon_path())
    labels = []
    for pred in pred_rows:
        state_id = pred["state_id"]
        public = rows_by_id.get(state_id)
        if public is None:
            raise RuntimeError(f"M692 prediction references unknown state {state_id}")
        if pred["exact"]["status"] != "PASS" or pred["particle"]["status"] != "PASS":
            continue
        seed = int(public["source_seed"])
        target_turn = int(public["turn_index"])
        observer = int(public["observer_seat"])
        game = Game.new(lexicon, seed=seed)
        agents = [RandomAgent(seed=seed * 2 + seat) for seat in (0, 1)]
        prev_views = [None, None]
        prev_moves = [None, None]
        label = None
        while not game.over and len(game.history) <= target_turn:
            seat = game.turn
            view = game.public_view(seat)
            turn = len(game.history)
            if turn == target_turn:
                if seat != observer or serialize_view(view) != public["current_view"]:
                    raise RuntimeError(f"M692 current public replay mismatch for {state_id}")
                if prev_views[seat] is None or prev_moves[seat] is None:
                    raise RuntimeError(f"M692 prior public state unavailable for {state_id}")
                if (serialize_view(prev_views[seat]) != public["previous_view"]
                        or serialize_move(prev_moves[seat]) != public["previous_move"]):
                    raise RuntimeError(f"M692 previous transition replay mismatch for {state_id}")
                actual = [0] * len(TILE_TYPES)
                rack = game.racks[1 - seat]
                if len(rack) != view.opponent_rack_size:
                    raise RuntimeError(f"M692 hidden rack size mismatch for {state_id}")
                counts = {}
                for tile in rack:
                    token = "?" if tile.is_blank else tile.letter
                    counts[token] = counts.get(token, 0) + 1
                for index, token in enumerate(TILE_TYPES):
                    actual[index] = counts.get(token, 0) / len(rack)
                label = actual
                break
            move = agents[seat].choose(view)
            prev_views[seat] = view
            prev_moves[seat] = move
            game.apply(move)
        if label is None:
            raise RuntimeError(f"M692 deterministic replay did not reach {state_id}")
        labels.append({"state_id": state_id, "rack_size": len(rack),
                       "composition": label,
                       "replayed_public_transition_sha256": public_transition_hash(public)})

    payload = {
        "experiment": "M692", "kind": "post-freeze rack composition labels",
        "prediction_freeze_sha256": freeze["freeze_sha256"],
        "predictions_file_sha256": freeze["predictions_file_sha256"],
        "labels": labels,
        "rack_order_or_contents_persisted": False,
        "replayed_games": len({row["state_id"].split(":")[0] for row in labels}),
    }
    payload["labels_sha256"] = _sha(json.dumps(
        payload, sort_keys=True, separators=(",", ":")).encode())
    OUT.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in payload.items() if key != "labels"}, indent=2))


if __name__ == "__main__":
    main()
