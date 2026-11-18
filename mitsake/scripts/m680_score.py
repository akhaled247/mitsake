"""Score sealed M680 heldout rack labels after prediction freeze."""
from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move
from scrabble_engine.rules import Placement
from scrabble_engine.tiles import rack_token

EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
TURN_PATH = EXP / "bench-external/M-680_macondo_simming_20296238_180games_turns.jsonl"
PANEL_PATH = EXP / "bench-external/M-680_macondo_simming_20296238_180games.json"
MANIFEST = EXP / "M-680_collection_manifest.json"
IMPLEMENTATION_FREEZE = EXP / "M-680_implementation_freeze.json"
PREDICTIONS = EXP / "M-680_label_blind_predictions.json"
PREDICTION_FREEZE = EXP / "M-680_prediction_freeze.json"
OUT = EXP / "M-680_exact_low_bag_composition_results.json"
REPORT = EXP / "M-680_exact_low_bag_composition_results.md"
FIRST_SEED = 20296238
GAMES = 180
TILE_TYPES = tuple("ABCDEFGHIJKLMNOPQRSTUVWXYZ?")
REPS = 20_000


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def board_rows(game: Game) -> list[str]:
    return ["".join("." if tile is None else tile.letter.lower() if tile.is_blank else tile.letter
                    for tile in row) for row in game.board.grid]


def move_from_row(row: dict) -> Move:
    kind = row["move_kind"]
    if kind == "pass":
        return Move(kind="pass")
    if kind == "exchange":
        notation = row["move_notation"]
        if not notation.startswith("EXCH "):
            raise AssertionError(("bad exchange notation", notation))
        return Move(kind="exchange", exchange=tuple(notation[5:].replace(" ", "")))
    if kind != "play":
        raise AssertionError(("unknown move kind", kind))
    placements = []
    for r, (before, after) in enumerate(zip(row["board_before"], row["board_after"])):
        for c, (old, new) in enumerate(zip(before, after)):
            if old == "." and new != ".":
                placements.append(Placement(r, c, new.upper(), new.islower()))
            elif old != new:
                raise AssertionError(("board overwrite", r, c, old, new))
    if not placements:
        raise AssertionError(("play without board delta", row["seed"], row["turn_index"]))
    return Move(kind="play", placements=tuple(placements))


def brier(probabilities: list[float], actual: Counter[str], rack_size: int) -> float:
    if len(probabilities) != len(TILE_TYPES) or rack_size <= 0:
        raise AssertionError("invalid probability vector or rack size")
    if any(not np.isfinite(value) or value < 0.0 for value in probabilities):
        raise AssertionError("invalid probability value")
    if abs(sum(probabilities) - 1.0) > 1e-8:
        raise AssertionError(("probability vector not normalized", sum(probabilities)))
    return sum((probabilities[i] - actual[token] / rack_size) ** 2
               for i, token in enumerate(TILE_TYPES)) / len(TILE_TYPES)


def main() -> None:
    if OUT.exists() or REPORT.exists():
        raise SystemExit("refusing to overwrite M680 scoring artifacts")
    implementation = json.loads(IMPLEMENTATION_FREEZE.read_text(encoding="utf-8"))
    if implementation.get("status") != "FROZEN_PRE_COLLECTION":
        raise SystemExit("M680 implementation freeze missing")
    for row in implementation["frozen_files"]:
        path = Path(row["path"])
        if not path.is_absolute():
            path = ROOT / path
        raw = path.read_bytes()
        if sha(raw) != row["sha256"] or len(raw) != row["bytes"]:
            raise SystemExit(("frozen source mismatch", row["path"]))
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    freeze = json.loads(PREDICTION_FREEZE.read_text(encoding="utf-8"))
    pred_bytes, turns_bytes, panel_bytes = PREDICTIONS.read_bytes(), TURN_PATH.read_bytes(), PANEL_PATH.read_bytes()
    if (manifest.get("status") != "COMPLETE"
            or manifest.get("seed_range") != [FIRST_SEED, FIRST_SEED + GAMES]
            or manifest.get("implementation_freeze_sha256") != sha(IMPLEMENTATION_FREEZE.read_bytes())
            or manifest.get("turns", {}).get("sha256") != sha(turns_bytes)
            or manifest.get("panel", {}).get("sha256") != sha(panel_bytes)):
        raise SystemExit("M680 collection manifest/hash mismatch")
    if (freeze.get("status") != "PREDICTIONS_FROZEN_BEFORE_LABEL_SCORING"
            or freeze.get("prediction_sha256") != sha(pred_bytes)
            or freeze.get("turn_stream_sha256") != sha(turns_bytes)
            or freeze.get("panel_sha256") != sha(panel_bytes)
            or freeze.get("implementation_freeze_sha256") != sha(IMPLEMENTATION_FREEZE.read_bytes())):
        raise SystemExit("M680 prediction freeze mismatch; labels remain unopened")
    predictions = json.loads(pred_bytes)
    if predictions.get("status") != "LABEL_BLIND_PREDICTIONS_FROZEN":
        raise SystemExit("predictions are not a frozen label-blind artifact")
    panel = json.loads(panel_bytes)
    expected_seeds = list(range(FIRST_SEED, FIRST_SEED + GAMES))
    if ([int(row["seed"]) for row in panel["games"]] != expected_seeds
            or [int(row["game_index"]) for row in panel["games"]] != list(range(GAMES))
            or any(row.get("truncated") for row in panel["games"])):
        raise AssertionError("M680 full-game seed coverage failure")

    turns = [json.loads(line) for line in turns_bytes.decode("utf-8").splitlines() if line.strip()]
    by_game: dict[int, list[dict]] = defaultdict(list)
    for row in turns:
        by_game[int(row["game_index"])].append(row)
    if sorted(by_game) != list(range(GAMES)):
        raise AssertionError("M680 turn-stream game coverage failure")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    selected = {int(row["game_index"]): row for row in predictions["predictions"]}
    if len(selected) != len(predictions["predictions"]):
        raise AssertionError("duplicate selected game group")
    observations = []
    replay_summary = []
    for game_index in range(GAMES):
        records = sorted(by_game[game_index], key=lambda row: int(row["turn_index"]))
        seed = FIRST_SEED + game_index
        if [int(row["turn_index"]) for row in records] != list(range(len(records))):
            raise AssertionError(("noncontiguous turns", seed))
        if not records or not records[-1]["game_over"]:
            raise AssertionError(("incomplete game", seed))
        game = Game.new(lexicon, seed=seed)
        search_seat = int(records[0]["search_seat"])
        label = None
        for row in records:
            player = int(row["player"])
            if (game.turn != player or game.scores != row["scores_before"]
                    or board_rows(game) != row["board_before"]
                    or len(game.bag) != int(row["bag_count_before"])
                    or [len(r) for r in game.racks] != row["rack_sizes_before"]):
                raise AssertionError(("pre-state mismatch", seed, row["turn_index"]))
            if player == search_seat:
                if "acting_rack_before" in row:
                    raise AssertionError(("search-rack leakage", seed, row["turn_index"]))
            elif row.get("acting_rack_before") != rack_token(game.racks[player]):
                raise AssertionError(("Macondo rack-label replay mismatch", seed, row["turn_index"]))

            pred = selected.get(game_index)
            if pred is not None and int(pred["turn_index"]) == int(row["turn_index"]):
                if player != search_seat or len(game.bag) != int(pred["current_bag"]):
                    raise AssertionError(("selected public state mismatch", seed, row["turn_index"]))
                actual = Counter("?" if tile.is_blank else tile.letter for tile in game.racks[1 - player])
                if sum(actual.values()) != int(pred["target_rack_size"]):
                    raise AssertionError(("actual hidden rack size mismatch", seed, row["turn_index"]))
                label = actual

            move = move_from_row(row)
            game.apply(move)
            if (board_rows(game) != row["board_after"] or game.scores != row["scores_after"]
                    or len(game.bag) != int(row["bag_count_after"])
                    or [len(r) for r in game.racks] != row["rack_sizes_after"]):
                raise AssertionError(("post-state mismatch", seed, row["turn_index"]))

        if game_index in selected:
            pred = selected[game_index]
            if label is None:
                raise AssertionError(("selected rack label missing", seed))
            rack_size = int(pred["target_rack_size"])
            p_control = brier(pred["control"]["probabilities"], label, rack_size)
            p_treatment = brier(pred["treatment"]["probabilities"], label, rack_size)
            p_uniform = brier(pred["uniform_probabilities"], label, rack_size)
            observations.append({
                "game_index": game_index, "seed": seed,
                "turn_index": int(pred["turn_index"]), "split": pred["split"],
                "current_bag": int(pred["current_bag"]),
                "brier_treatment_minus_control": p_treatment - p_control,
                "brier_control": p_control, "brier_treatment": p_treatment,
                "brier_uniform": p_uniform,
                "updated_control": bool(pred["control"]["updated"]),
                "updated_treatment": bool(pred["treatment"]["updated"]),
                "elapsed_ms_control": float(pred["control"]["elapsed_ms"]),
                "elapsed_ms_treatment": float(pred["treatment"]["elapsed_ms"]),
                "fallback_control": pred["control"]["fallback_reason"],
                "fallback_treatment": pred["treatment"]["fallback_reason"],
            })
        replay_summary.append({"game_index": game_index, "seed": seed,
                               "turn_rows": len(records), "complete": True})

    held = [row for row in observations if row["split"] == "heldout"]
    if len(held) < 30:
        raise AssertionError("heldout group minimum not met")
    delta = np.asarray([row["brier_treatment_minus_control"] for row in held], dtype=float)
    rng = np.random.default_rng(68050001)
    sample_indices = rng.integers(0, len(delta), size=(REPS, len(delta)))
    bootstrap = delta[sample_indices].mean(axis=1)
    ci = [float(value) for value in np.quantile(bootstrap, [0.025, 0.975])]
    mean_delta = float(delta.mean())
    uniform_delta = float(np.mean([row["brier_treatment"] - row["brier_uniform"] for row in held]))
    updated_control = float(np.mean([row["updated_control"] for row in held]))
    updated_treatment = float(np.mean([row["updated_treatment"] for row in held]))
    treatment_latencies = [row["elapsed_ms_treatment"] for row in held]
    within_deadline = float(np.mean([row["updated_treatment"] for row in held]))
    primary_pass = mean_delta <= -0.00001 and ci[1] < 0.0
    runtime_pass = within_deadline >= 0.75
    uniform_pass = uniform_delta <= 0.00010
    output = {
        "experiment_id": "M-680", "status": "SCORED_INTEGRITY_PASS",
        "interpretation": "low-bag rack-composition prediction only; no playing-strength claim",
        "primary_family": "Belief state, rack inference, and hidden-information modeling",
        "replay_integrity": {"games": replay_summary, "game_count": GAMES,
                             "turn_rows": sum(len(by_game[i]) for i in range(GAMES)),
                             "status": "PASS"},
        "prediction_sha256": freeze["prediction_sha256"],
        "turn_stream_sha256": sha(turns_bytes), "heldout_groups": len(held),
        "split_groups": {name: sum(row["split"] == name for row in observations)
                         for name in ("development", "validation", "heldout")},
        "observations": observations,
        "primary": {
            "mean_brier_exact_minus_particle": mean_delta,
            "game_cluster_bootstrap_ci95": ci,
            "bootstrap_replicates": REPS, "bootstrap_seed": 68050001,
            "passes_mean_and_ci": primary_pass,
            "updated_fraction_control": updated_control,
            "updated_fraction_treatment": updated_treatment,
            "treatment_minus_uniform_mean_brier": uniform_delta,
            "uniform_safeguard_pass": uniform_pass,
            "treatment_latency_ms_median": float(np.median(treatment_latencies)),
            "treatment_latency_ms_p95": float(np.quantile(treatment_latencies, 0.95)),
            "treatment_latency_ms_max": float(max(treatment_latencies)),
            "treatment_within_1200ms_fraction": within_deadline,
            "runtime_gate_pass": runtime_pass,
        },
    }
    output["decision"] = (
        "PREDICTIVE_GATE_PASS" if primary_pass and runtime_pass and uniform_pass
        and updated_control >= 0.75 and updated_treatment >= 0.75
        else "EVIDENCE_AGAINST_USEFUL_EFFECT" if ci[0] > -0.00001
        else "INCONCLUSIVE_OR_GATE_FAILURE"
    )
    encoded = (json.dumps(output, indent=2) + "\n").encode("utf-8")
    OUT.write_bytes(encoded)
    REPORT.write_text(
        "# M680 result: exact low-bag rack-composition prediction\n\n"
        f"Decision: **{output['decision']}**.\n\n"
        f"Heldout groups: {len(held)}. Exact-minus-particle normalized Brier: "
        f"{mean_delta:.8f}; source-game bootstrap 95% CI [{ci[0]:.8f}, {ci[1]:.8f}].\n\n"
        f"Exact-minus-uniform Brier: {uniform_delta:.8f}. Control/treatment update fractions: "
        f"{updated_control:.3f}/{updated_treatment:.3f}. Exact update <=1.2s fraction: "
        f"{within_deadline:.3f}; median/p95/max latency: "
        f"{np.median(treatment_latencies):.2f}/{np.quantile(treatment_latencies, 0.95):.2f}/"
        f"{max(treatment_latencies):.2f}ms.\n\n"
        "This is a hidden-rack prediction result only. It does not establish stronger play or "
        "authorize production/default/champion changes. See the JSON result for full replay, "
        "hash, and per-game artifacts.\n",
        encoding="utf-8",
    )
    print(json.dumps({"decision": output["decision"], "heldout_groups": len(held),
                      "mean_delta": mean_delta, "ci95": ci,
                      "uniform_delta": uniform_delta}, indent=2))


if __name__ == "__main__":
    main()
