"""Run M642's frozen public predictor after a prelabel manifest-field correction."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "mitsake/scripts"))
import m642_predict as frozen
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon

EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
TURN_PATH = EXP / "bench-external/M-642_macondo_simming_20271143_80games_turns.jsonl"
PANEL_PATH = EXP / "bench-external/M-642_macondo_simming_20271143_80games.json"
MANIFEST_PATH = EXP / "M-642_collection_manifest.json"
CORRECTION_NOTE = EXP / "M-642_prelabel_manifest_metadata_correction.md"
CORRECTED_MANIFEST = EXP / "M-642_collection_manifest_prelabel_corrected.json"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    if (frozen.PREDICTIONS.exists() or frozen.PREDICTION_FREEZE.exists()
            or CORRECTED_MANIFEST.exists()):
        raise SystemExit("refusing to overwrite M642 prediction artifacts")
    if not CORRECTION_NOTE.is_file():
        raise SystemExit("prelabel correction note missing")
    implementation = frozen.verify_frozen_inputs()
    implementation_bytes = frozen.IMPLEMENTATION_FREEZE.read_bytes()
    original_manifest_bytes = MANIFEST_PATH.read_bytes()
    manifest = json.loads(original_manifest_bytes)
    turn_bytes = TURN_PATH.read_bytes()
    panel_bytes = PANEL_PATH.read_bytes()
    if (manifest.get("experiment_id") != "M-642"
            or manifest.get("status") != "COMPLETE"
            or manifest.get("seed_range") != [20271143, 20271223]
            or manifest.get("games") != 80):
        raise AssertionError("M642 manifest identity/coverage mismatch")
    # The frozen collector verified all 43 implementation inputs before launch.
    # Its manifest omitted only this derived reference; validate its recorded
    # public artifacts against the bytes now present and retain the freeze hash.
    if "freeze_sha256" in manifest:
        raise AssertionError("unexpected manifest schema; correction is inapplicable")
    for name, raw in (("turns", turn_bytes), ("panel", panel_bytes)):
        record = manifest.get(name, {})
        if record.get("sha256") != sha(raw) or record.get("bytes") != len(raw):
            raise AssertionError(("collection artifact hash mismatch", name))
    corrected_manifest = dict(manifest)
    corrected_manifest["freeze_sha256"] = sha(implementation_bytes)
    corrected_manifest["prelabel_correction"] = {
        "reason": "frozen collector omitted derived freeze_sha256 field",
        "original_manifest_sha256": sha(original_manifest_bytes),
        "correction_script_sha256": sha(Path(__file__).read_bytes()),
        "rack_labels_opened": False,
    }
    corrected_manifest_bytes = (json.dumps(corrected_manifest, indent=2) + "\n").encode("utf-8")
    CORRECTED_MANIFEST.write_bytes(corrected_manifest_bytes)
    panel = json.loads(panel_bytes)
    expected_seeds = list(range(20271143, 20271223))
    if ([int(row["seed"]) for row in panel.get("games", [])] != expected_seeds
            or [int(row["game_index"]) for row in panel.get("games", [])] != list(range(80))):
        raise AssertionError("M642 panel seed/game coverage mismatch")

    turns = []
    for line in turn_bytes.decode("utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        game_index = int(row["game_index"])
        if (row.get("experiment_id") != "M-642"
                or int(row["seed"]) != 20271143 + game_index
                or not 0 <= game_index < 80):
            raise AssertionError(("turn identity mismatch", game_index, row.get("seed")))
        # The downstream frozen replay receives public fields only.
        turns.append({key: value for key, value in row.items() if key != "acting_rack_before"})

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    replay, states = frozen.replay_and_select(turns, lexicon)
    correction_hash = sha(Path(__file__).read_bytes())
    if replay["selected_game_groups"] < 60:
        report = {
            "experiment_id": "M-642", "status": "COHORT_INFEASIBLE",
            "metrics_computed": False, "replay": replay,
            "turn_stream_sha256": sha(turn_bytes),
            "implementation_freeze_sha256": sha(implementation_bytes),
            "collection_manifest_sha256": sha(corrected_manifest_bytes),
            "original_collection_manifest_sha256": sha(original_manifest_bytes),
            "prelabel_manifest_correction_sha256": correction_hash,
            "rack_labels_opened": False,
        }
        frozen.PREDICTIONS.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        raise SystemExit("fewer than 60 eligible game groups; labels remain unopened")

    predictions = [frozen.predict_one(state) for state in states]
    output = {
        "experiment_id": "M-642", "status": "LABEL_BLIND_PREDICTIONS_FROZEN",
        "primary_family": "Belief state, rack inference, and hidden-information modeling",
        "replay": replay, "tile_type_order": list(frozen.TILE_TYPES),
        "particle_budget": 64, "inference_deadline_ms": 500,
        "inference_batch_size": 64, "control_gamma": 1.0,
        "treatment_gamma": 1.25, "temperature": 6.0,
        "predictions": predictions, "turn_stream_sha256": sha(turn_bytes),
        "implementation_freeze_sha256": sha(implementation_bytes),
        "collection_manifest_sha256": sha(corrected_manifest_bytes),
        "original_collection_manifest_sha256": sha(original_manifest_bytes),
        "prelabel_manifest_correction_sha256": correction_hash,
    }
    payload = (json.dumps(output, indent=2) + "\n").encode("utf-8")
    frozen.PREDICTIONS.write_bytes(payload)
    prediction_freeze = {
        "experiment_id": "M-642", "status": "PREDICTIONS_FROZEN_BEFORE_LABEL_SCORING",
        "prediction_file": frozen.PREDICTIONS.name,
        "prediction_sha256": sha(payload), "prediction_bytes": len(payload),
        "turn_stream_sha256": sha(turn_bytes),
        "implementation_freeze_sha256": sha(implementation_bytes),
        "collection_manifest_sha256": sha(corrected_manifest_bytes),
        "original_collection_manifest_sha256": sha(original_manifest_bytes),
        "prelabel_manifest_correction_sha256": correction_hash,
        "selected_state_count": len(predictions),
        "selected_game_groups": replay["selected_game_groups"],
        "rack_labels_opened": False,
    }
    frozen.PREDICTION_FREEZE.write_text(
        json.dumps(prediction_freeze, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "status": output["status"], "selected_states": len(predictions),
        "selected_game_groups": replay["selected_game_groups"],
        "prediction_sha256": prediction_freeze["prediction_sha256"],
        "implementation_freeze_sha256": sha(implementation_bytes),
        "prelabel_manifest_correction_sha256": correction_hash,
    }, indent=2))


if __name__ == "__main__":
    main()
