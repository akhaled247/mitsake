"""Outcome-blind root-transfer screen for Macondo's local public value net.

The Macondo Zig binary builds exact feature rows with its `mlvec` command.
Model weights and feature implementation remain external; no model is bundled
or integrated into Mitsake by this diagnostic.
"""

from __future__ import annotations

import hashlib
import argparse
import json
import math
import random
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
MITSAKE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUTPUT = EXP / "M1277_macondo_model_root_transfer.json"
PREREG = EXP / "M1277_macondo_value_net_root_transfer_preregistration.md"
if str(MITSAKE) not in sys.path:
    sys.path.insert(0, str(MITSAKE))
if str(EXP) not in sys.path:
    sys.path.insert(0, str(EXP))

import M1127_static_exchange_opportunity_diagnostic as codec
import m1254_dev_root_error_decomposition as prior
from scrabble_engine.agents import _rank_search_candidates, diagnostic_shared_trial_racks
from scrabble_engine.board import Board
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_cgp import _encode_row, _rack_string
from scrabble_engine.macondo_siu import MacondoSiuClient
from scrabble_engine.moves import Move, generate_plays, notation
from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value
from scrabble_engine.tiles import Tile

MODEL_REVISION = "b8ccb8a"
MODEL_SHA256 = "14e9dc41f2f5a245409d8e222569747d5b9db0f7a1dd329b3dfd423aa56cee52"
MODEL = ROOT / ".tools" / "macondo-v1.0.8" / "unpacked" / "data" / "strategy" / "default" / "models" / "macondo-tf" / "1" / "model.onnx"
MACONDO = ROOT / ".tools" / "macondo-v1.0.8" / "unpacked" / "macondo-zig.exe"
MACONDO_DATA = ROOT / ".tools" / "macondo-v1.0.8" / "unpacked" / "data"
INFER_SCRIPT = MITSAKE / "scripts" / "m1277_model_infer.py"
THREADS = 8
WORLDS = 64
WORLD_SEED = 127707041
BOOTSTRAPS = 20_000
PHASE_CLUSTERS = {
    "early": (1, 10, 11),
    "middle": (20, 21, 30),
    "late": (31, 40),
}
TARGET_BAG = {"early": 65, "middle": 32, "late": 13}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def move_key(move: Move) -> str:
    if move.kind == "play":
        value = [move.kind, sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements)]
    elif move.kind == "exchange":
        value = [move.kind, list(move.exchange)]
    else:
        value = [move.kind]
    return json.dumps(value, separators=(",", ":"))


def move_siu(board: Board, move: Move) -> str:
    if move.kind == "pass":
        return "pass"
    if move.kind == "exchange":
        return "ex." + "".join("?" if tile == "?" else tile for tile in move.exchange)
    display = notation(board, move)
    coord = display.split(" ", 1)[0]
    placed = {(item.row, item.col): item for item in move.placements}
    chars: list[str] = []
    through = False
    for index in range(len(move.main_word)):
        row = move.row + (index if move.direction == "V" else 0)
        col = move.col + (index if move.direction == "H" else 0)
        item = placed.get((row, col))
        if item is None:
            if not through:
                chars.append("(")
                through = True
            tile = board.grid[row][col]
            if tile is None:
                raise ValueError("move word crosses an empty square without a placement")
            token = tile.letter.lower() if tile.is_blank else tile.letter
        else:
            if through:
                chars.append(")")
                through = False
            token = item.letter.lower() if item.is_blank else item.letter
        chars.append(token)
    if through:
        chars.append(")")
    return f"{coord}.{''.join(chars)}"


def prior_action_siu(event: dict[str, Any], board: Board) -> str:
    action = event["action"]
    kind = action["kind"]
    if kind == "pass":
        return "pass"
    if kind == "exchange":
        notation_text = str(event.get("notation", ""))
        letters = notation_text.split(maxsplit=1)[1] if " " in notation_text else ""
        return "ex." + "".join("?" if tile.lower() == "?" else tile.upper() for tile in letters)
    if kind != "play":
        raise ValueError(f"unsupported prior action kind {kind}")
    text = str(event["notation"])
    coord, word = text.split(" ", 1)
    word = word.rsplit(" ", 1)[0]
    row = int(action["row"])
    col = int(action["col"])
    direction = action["direction"]
    placed = {(int(p["row"]), int(p["col"])) for p in action.get("placements", [])}
    chars: list[str] = []
    through = False
    for index in range(len(word)):
        rr = row + (index if direction == "V" else 0)
        cc = col + (index if direction == "H" else 0)
        tile = board.grid[rr][cc]
        if tile is None:
            raise ValueError("prior play notation crosses an empty square")
        is_through = (rr, cc) not in placed
        if is_through and not through:
            chars.append("(")
            through = True
        elif not is_through and through:
            chars.append(")")
            through = False
        chars.append(tile.letter.lower() if tile.is_blank else tile.letter)
    if through:
        chars.append(")")
    return f"{coord}.{''.join(chars)}"


def cgp_for_view(view: PublicView, raw: dict[str, Any], history: list[dict[str, Any]]) -> tuple[str, int, dict[str, Any] | None]:
    actor = int(raw["actor_seat"])
    scores = raw["scores"]
    rows = "/".join(_encode_row(view.board.grid[row]) for row in range(15))
    rack = _rack_string(list(view.rack))
    cgp = f"{rows} {rack}/ {int(scores[actor])}/{int(scores[1 - actor])} {view.consecutive_zeros} lex NWL23; ld english;"

    last_opp = next((event for event in reversed(history)
                     if int(event.get("actor_seat", actor)) != actor), None)
    opp_bingos_since = 0
    for event in reversed(history):
        if int(event.get("actor_seat", actor)) == actor:
            continue
        action = event.get("action", {})
        if action.get("kind") == "play" and event.get("valid", True) and len(action.get("placements", [])) == 7:
            break
        opp_bingos_since += 1
    if last_opp is not None:
        cgp += f" lm {prior_action_siu(last_opp, view.board)} {int(last_opp.get('score', 0))};"
    return cgp, opp_bingos_since, last_opp


def trace_positions(cluster: int) -> tuple[list[dict[str, Any]], dict[str, str]]:
    summary = json.loads((EXP / f"M1126_control_cluster{cluster:02d}.summary.json").read_text(encoding="utf-8-sig"))
    output: list[dict[str, Any]] = []
    trace_hashes: dict[str, str] = {}
    for game_index, game in enumerate(summary["games"]):
        trace_path = (EXP / game["trace"]).resolve()
        trace_hashes[str(trace_path.relative_to(ROOT))] = sha256(trace_path)
        history: list[dict[str, Any]] = []
        pending: tuple[dict[str, Any], list[dict[str, Any]], int] | None = None
        for trace_index, line in enumerate(trace_path.open(encoding="utf-8")):
            event = json.loads(line)
            if event.get("event") == "decision_start" and event.get("engine") == "Mitsake":
                pending = (event["view"], list(history), trace_index)
            elif event.get("event") == "decision_complete":
                if pending is not None and event.get("engine") == "Mitsake":
                    raw, before, start_index = pending
                    bag = int(raw["bag_count"])
                    phase = "early" if bag >= 45 else "middle" if bag >= 20 else "late" if bag >= 7 else None
                    if phase and event.get("action", {}).get("kind") in ("play", "exchange"):
                        output.append({
                            "cluster": cluster,
                            "game_index": game_index,
                            "trace_index": start_index,
                            "bag_count": bag,
                            "phase": phase,
                            "view_raw": raw,
                            "history": before,
                            "trace_path": trace_path,
                        })
                    pending = None
                history.append(event)
    return output, trace_hashes


def used_clusters() -> set[int]:
    prior_positions, _ = prior.trace_positions()
    used = {int(row["cluster"]) for rows in prior_positions.values() for row in rows}
    for experiment, suffix in (
        (1273, "native_root_error_decomposition"),
        (1274, "candidate_pool_confirmation"),
        (1275, "depth2_clocked_development"),
    ):
        data = json.loads((EXP / f"M{experiment}_{suffix}.json").read_text(encoding="utf-8-sig"))
        rows = data.get("rows", data.get("positions", []))
        used.update(int(row["cluster"]) for row in rows if "cluster" in row)
    return used


def select_positions() -> tuple[list[dict[str, Any]], dict[str, str]]:
    used = used_clusters()
    declared = {cluster for values in PHASE_CLUSTERS.values() for cluster in values}
    overlap = sorted(declared & used)
    if overlap:
        raise RuntimeError(f"registered M1277 clusters overlap previous screens: {overlap}")
    selected: list[dict[str, Any]] = []
    hashes: dict[str, str] = {}
    for phase, clusters in PHASE_CLUSTERS.items():
        for cluster in clusters:
            rows, trace_hash = trace_positions(cluster)
            hashes.update(trace_hash)
            eligible = [row for row in rows if row["phase"] == phase]
            if not eligible:
                raise RuntimeError(f"registered M1277 cluster {cluster} has no {phase} row")
            chosen = min(eligible, key=lambda row: (
                abs(int(row["bag_count"]) - TARGET_BAG[phase]),
                int(row["game_index"]), int(row["trace_index"]),
            ))
            selected.append(chosen)
    return selected, hashes


def bootstrap_ci(values: list[float]) -> list[float]:
    rng = random.Random(WORLD_SEED ^ 0xB00757A9)
    draws = sorted(statistics.mean(rng.choices(values, k=len(values))) for _ in range(BOOTSTRAPS))
    return [draws[int(0.025 * (BOOTSTRAPS - 1))], draws[int(0.975 * (BOOTSTRAPS - 1))]]


def parse_mlvec(lines: list[str]) -> dict[str, Any]:
    planes: list[int] | None = None
    scalars: list[float] | None = None
    import struct

    for line in lines:
        if line.startswith("mlvec planes"):
            planes = [int(value) for value in line.split()[2:]]
        elif line.startswith("mlvec scalars"):
            scalars = [struct.unpack(">f", struct.pack(">I", int(value, 16)))[0]
                       for value in line.split()[2:]]
    if planes is None or scalars is None or len(scalars) != 72:
        raise RuntimeError(f"Macondo mlvec omitted a complete feature row: {lines}")
    if len(set(planes)) != len(planes) or any(index < 0 or index >= 85 * 225 for index in planes):
        raise RuntimeError("Macondo mlvec returned invalid board-plane indices")
    if not all(math.isfinite(value) for value in scalars):
        raise RuntimeError("Macondo mlvec returned nonfinite scalars")
    return {"planes": planes, "scalars": scalars}


def validate_feature_semantics(
    feature: dict[str, Any], view: PublicView, raw: dict[str, Any],
    move: Move, last_opp: dict[str, Any] | None,
) -> None:
    active = set(feature["planes"])
    candidate_squares = {
        index % 225 for index in active if index // 225 == 83
    }
    expected_candidate = {
        placement.row * 15 + placement.col for placement in move.placements
    } if move.kind == "play" else set()
    if candidate_squares != expected_candidate:
        raise RuntimeError("Macondo ML history plane 83 disagrees with candidate placement")
    opponent_squares = {
        index % 225 for index in active if index // 225 == 84
    }
    expected_opponent = set()
    if last_opp is not None and last_opp.get("action", {}).get("kind") == "play":
        expected_opponent = {
            int(item["row"]) * 15 + int(item["col"])
            for item in last_opp.get("action", {}).get("placements", [])
        }
    if opponent_squares != expected_opponent:
        raise RuntimeError("Macondo ML history plane 84 disagrees with prior opponent placement")

    own = {"?": 0, **{chr(65 + index): 0 for index in range(26)}}
    for tile in view.rack:
        own["?" if tile.is_blank else tile.letter] += 1
    if move.kind == "play":
        for placement in move.placements:
            own["?" if placement.is_blank else placement.letter] -= 1
    elif move.kind == "exchange":
        for tile in move.exchange:
            own[tile] -= 1
    if any(count < 0 for count in own.values()):
        raise RuntimeError("candidate leave exceeds the visible rack")
    letters = "?ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    expected_rack = [own[letter] / 7.0 for letter in letters]
    actual_rack = feature["scalars"][:27]
    if any(not math.isclose(a, b, rel_tol=0.0, abs_tol=1e-6)
           for a, b in zip(actual_rack, expected_rack, strict=True)):
        raise RuntimeError("Macondo ML rack scalars disagree with candidate leave")
    unseen_total = sum(view.unseen.values())
    expected_unseen = [view.unseen[letter] / max(1, unseen_total) for letter in letters]
    actual_unseen = feature["scalars"][27:54]
    if any(not math.isclose(a, b, rel_tol=0.0, abs_tol=1e-6)
           for a, b in zip(actual_unseen, expected_unseen, strict=True)):
        raise RuntimeError("Macondo ML unseen scalars disagree with public unseen tiles")
    actor = int(raw["actor_seat"])
    scores = raw["scores"]
    expected_spread = int(scores[actor]) - int(scores[1 - actor])
    expected_spread += int(move.score) if move.kind == "play" else 0
    expected_scalar = math.tanh(expected_spread / 130.0)
    if not math.isclose(feature["scalars"][71], expected_scalar, rel_tol=0.0, abs_tol=2e-6):
        raise RuntimeError("Macondo ML score scalar has the wrong actor/candidate perspective")


def infer(
    features: list[dict[str, Any]], inference_python: str, *, check_parity: bool = False
) -> list[dict[str, Any]]:
    payload = {"positions": features}
    with tempfile.TemporaryDirectory(prefix="mitsake-m1277-") as directory:
        base = Path(directory)
        inputs, outputs = base / "features.json", base / "outputs.json"
        inputs.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
        completed = subprocess.run(
            [inference_python, str(INFER_SCRIPT), "--model", str(MODEL),
             "--input", str(inputs), "--output", str(outputs), "--threads", str(THREADS),
             *( ["--check-parity"] if check_parity else [] )],
            cwd=ROOT, capture_output=True, text=True, timeout=180,
        )
        if completed.returncode != 0 or not outputs.is_file():
            raise RuntimeError(
                f"ONNX inference helper failed ({completed.returncode}): "
                f"{completed.stderr[-4000:]} {completed.stdout[-1000:]}"
            )
        return json.loads(outputs.read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true", help="one excluded M1126 cluster-2 position; no reference values")
    parser.add_argument("--plan-only", action="store_true", help="verify frozen sample routing without scoring candidates")
    parser.add_argument("--inference-python", default="python3.13")
    args = parser.parse_args()
    if OUTPUT.exists():
        if not args.smoke:
            raise SystemExit(f"refusing to overwrite {OUTPUT}")
    if not PREREG.is_file():
        raise SystemExit("M1277 preregistration is missing")
    if sha256(MODEL) != MODEL_SHA256:
        raise SystemExit("local model hash does not match the pinned preregistration")
    for required in (MACONDO, MACONDO_DATA / "lexica" / "NWL23.wmp"):
        if not required.is_file():
            raise SystemExit(f"required local Macondo asset is missing: {required}")

    if args.plan_only:
        selected, trace_hashes = select_positions()
        print(json.dumps({
            "status": "M1277_PLAN_PREFLIGHT_ONLY",
            "positions": [{key: row[key] for key in ("phase", "cluster", "game_index", "bag_count", "trace_index")} for row in selected],
            "trace_hash_count": len(trace_hashes),
        }, indent=2))
        return 0
    if args.smoke:
        rows, trace_hashes = trace_positions(2)
        eligible = [row for row in rows if row["phase"] == "middle"]
        if not eligible:
            raise RuntimeError("excluded cluster-2 smoke has no middle-game position")
        selected = [min(eligible, key=lambda row: (row["game_index"], row["trace_index"]))]
    else:
        selected, trace_hashes = select_positions()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    groups: list[dict[str, Any]] = []
    feature_time_by_position: dict[int, float] = {}
    root_sets: list[list[Move]] = []
    views: list[PublicView] = []
    raw_views: list[dict[str, Any]] = []
    start_all = time.perf_counter()

    with MacondoSiuClient(
        MACONDO,
        data_path=MACONDO_DATA,
        lexicon="NWL23",
        letter_distribution="english",
        threads=1,
        model="macondo-tf",
        onnx_threads=THREADS,
        startup_timeout=60.0,
    ) as client:
        for index, selected_position in enumerate(selected):
            raw = selected_position["view_raw"]
            view = codec.parse_view(raw, lexicon)
            legal = generate_plays(view.board, view.rack, lexicon)
            roots = _rank_search_candidates(legal, view, candidates=6, candidate_pool="equity")
            if len(roots) != 6:
                raise RuntimeError(f"M1277 position {index} has {len(roots)} production roots, expected 6")
            cgp, oppbingo, last_opp = cgp_for_view(view, raw, selected_position["history"])
            feature_rows = []
            feature_start = time.perf_counter()
            for move in roots:
                client.prepare_position(cgp, timeout=30.0)
                command = move_siu(view.board, move)
                client._send(f"mlvec oppbingo {oppbingo} {command}")
                client._send("isready")
                lines = client._read_until(lambda line: line == "readyok", 30.0)
                errors = [line for line in lines if line.startswith("info string error ")]
                if errors:
                    raise RuntimeError("Macondo mlvec error: " + "; ".join(errors))
                feature = parse_mlvec(lines)
                validate_feature_semantics(feature, view, raw, move, last_opp)
                feature_rows.append({"root_id": move_key(move), **feature})
            feature_time_by_position[index] = (time.perf_counter() - feature_start) * 1000.0
            groups.append({"position_id": str(index), "features": feature_rows})
            root_sets.append(roots)
            views.append(view)
            raw_views.append(raw)

    inference_rows = infer(groups, args.inference_python, check_parity=args.smoke)
    if len(inference_rows) != len(selected):
        raise RuntimeError("inference returned the wrong number of position batches")
    model_indices: list[int] = []
    model_values: list[list[float]] = []
    inference_ms: list[float] = []
    for index, result in enumerate(inference_rows):
        values = [float(value) for value in result["value"]]
        if result["position_id"] != str(index) or len(values) != 6:
            raise RuntimeError("model output does not match its six-root input batch")
        model_indices.append(max(range(6), key=lambda root: (values[root], -root)))
        model_values.append(values)
        inference_ms.append(float(result["inference_ms"]))

    if args.smoke:
        print(json.dumps({
            "status": "M1277_EXCLUDED_SMOKE_ONLY",
            "cluster": int(selected[0]["cluster"]),
            "root_count": len(root_sets[0]),
            "model_values": model_values[0],
            "batch_single_value_max_abs_delta": inference_rows[0].get("max_batch_single_value_delta"),
            "feature_ms": feature_time_by_position[0],
            "inference_ms": inference_ms[0],
        }, indent=2))
        return 0

    all_rows: list[dict[str, Any]] = []
    position_deltas: list[float] = []
    for index, (selected_position, view, roots) in enumerate(zip(selected, views, root_sets, strict=True)):
        common_racks = diagnostic_shared_trial_racks(
            dict(view.unseen), view.opponent_rack_size, WORLDS,
            WORLD_SEED ^ 0x40000000 ^ (int(selected_position["cluster"]) << 19) ^ (int(selected_position["bag_count"]) << 7),
        )
        matrix: list[list[float]] = []
        for root_index, move in enumerate(roots):
            values = [float(native_diagnostic_depth2_trial_value(
                view, move, rack,
                seed=WORLD_SEED ^ 0x50000000 ^ (int(selected_position["cluster"]) << 21)
                ^ (int(selected_position["bag_count"]) << 9) ^ world,
                transition="legacy",
            )) for world, rack in enumerate(common_racks)]
            matrix.append(values)
        means = [statistics.mean(values) for values in matrix]
        equity_index = 0
        model_index = model_indices[index]
        delta = means[model_index] - means[equity_index]
        position_deltas.append(delta)
        total_model_ms = feature_time_by_position[index] + inference_ms[index]
        all_rows.append({
            "phase": selected_position["phase"],
            "cluster": int(selected_position["cluster"]),
            "game_index": int(selected_position["game_index"]),
            "bag_count": int(selected_position["bag_count"]),
            "trace_index": int(selected_position["trace_index"]),
            "trace_path": str(selected_position["trace_path"].relative_to(ROOT)),
            "candidate_root_ids": [move_key(move) for move in roots],
            "feature_input_sha256": hashlib.sha256(json.dumps(
                groups[index]["features"], sort_keys=True, separators=(",", ":")
            ).encode("utf-8")).hexdigest(),
            "model_values": model_values[index],
            "model_choice_index": model_index,
            "equity_choice_index": equity_index,
            "reference_root_means": means,
            "reference_root_world_values": matrix,
            "model_minus_equity_reference_value": delta,
            "feature_time_ms": feature_time_by_position[index],
            "inference_time_ms": inference_ms[index],
            "model_decision_compute_ms": total_model_ms,
            "clock_gate_pass": total_model_ms < 2000.0,
        })

    ci = bootstrap_ci(position_deltas)
    output = {
        "experiment": "M1277",
        "status": "CLOSED_SCREEN",
        "preregistration": str(PREREG.relative_to(ROOT)),
        "model_repository_revision": MODEL_REVISION,
        "model_sha256": MODEL_SHA256,
        "model_path_local_untracked": str(MODEL.relative_to(ROOT)),
        "model_license": "GPL-3.0",
        "macondo_engine": str(MACONDO.relative_to(ROOT)),
        "macondo_data_path": str(MACONDO_DATA.relative_to(ROOT)),
        "onnx_runtime": "Python ONNX Runtime CPUExecutionProvider",
        "onnx_threads": THREADS,
        "worlds_per_position": WORLDS,
        "world_seed_namespace": WORLD_SEED,
        "trace_hashes": trace_hashes,
        "n_positions": len(all_rows),
        "n_clusters": len({row["cluster"] for row in all_rows}),
        "model_choice_change_rate": sum(row["model_choice_index"] != row["equity_choice_index"] for row in all_rows) / len(all_rows),
        "mean_model_minus_equity_reference_value": statistics.mean(position_deltas),
        "cluster_bootstrap_ci95": ci,
        "all_clock_gates_pass": all(row["clock_gate_pass"] for row in all_rows),
        "mean_feature_ms": statistics.mean(feature_time_by_position.values()),
        "mean_inference_ms": statistics.mean(inference_ms),
        "mean_decision_compute_ms": statistics.mean(row["model_decision_compute_ms"] for row in all_rows),
        "max_decision_compute_ms": max(row["model_decision_compute_ms"] for row in all_rows),
        "total_elapsed_seconds": time.perf_counter() - start_all,
        "primary_gate_pass": statistics.mean(position_deltas) > 0.0 and ci[0] > 0.0 and all(row["clock_gate_pass"] for row in all_rows),
        "rows": all_rows,
        "limitations": [
            "Development reference only: depth-two legacy values are not competitive match outcomes.",
            "The model is a GPL-3.0 external artifact and is not integrated or redistributed by Mitsake.",
            "No full-game clocks or external opponent results were measured.",
        ],
    }
    OUTPUT.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: output[key] for key in (
        "status", "n_positions", "mean_model_minus_equity_reference_value",
        "cluster_bootstrap_ci95", "model_choice_change_rate", "mean_decision_compute_ms",
        "max_decision_compute_ms", "primary_gate_pass",
    )}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
