"""Paired real-position value diagnostic for the M936 bagless terminal fix."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "mitsake"
sys.path.insert(0, str(PACKAGE))

from scrabble_engine.agents import GreedyAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_values

SEEDS = tuple(range(9421001, 9421101))
MAX_PLIES = 160
CAP_SECONDS = 1800.0


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_extension_identity(extension_path: Path, expected_sha256: str) -> str:
    actual = sha256(extension_path.resolve())
    if actual != expected_sha256:
        raise RuntimeError(f"loaded native extension mismatch: {actual} != {expected_sha256}")
    return actual


def move_id(move) -> str:
    payload = [move.direction, sorted(
        (p.row, p.col, p.letter, bool(p.is_blank)) for p in move.placements
    )]
    return hashlib.sha256(json.dumps(payload, separators=(",", ":")).encode()).hexdigest()[:20]


def state_id(seed: int, game: Game, view) -> str:
    board = [[cell.token() if cell else None for cell in row] for row in view.board.grid]
    rack = sorted(tile.token() for tile in view.rack)
    payload = [seed, game.turn, game.scores, board, rack, game.consecutive_zeros]
    return hashlib.sha256(json.dumps(payload, separators=(",", ":")).encode()).hexdigest()


def run_arm(output: Path, arm: str) -> dict:
    import scrabble_native

    extension_module = getattr(scrabble_native, "scrabble_native", scrabble_native)
    extension_path = Path(extension_module.__file__).resolve()
    expected_extension_sha256 = os.environ.get("M942_EXPECTED_NATIVE_SHA256")
    if not expected_extension_sha256:
        raise RuntimeError("M942_EXPECTED_NATIVE_SHA256 must be set")
    loaded_extension_sha256 = verify_extension_identity(extension_path, expected_extension_sha256)
    lexicon_path = default_lexicon_path()
    lexicon = get_cached_lexicon(str(lexicon_path))
    greedy = GreedyAgent()
    started = time.perf_counter()
    deadline = started + CAP_SECONDS
    state_rows: list[dict] = []
    eligible = 0
    states_with_outplay = 0
    turns = 0
    games_complete = 0
    incomplete: list[int] = []
    capped = False
    for seed in SEEDS:
        if time.perf_counter() >= deadline:
            incomplete.extend(SEEDS[games_complete:])
            capped = True
            break
        game = Game.new(lexicon, seed=seed)
        plies = 0
        while not game.over and plies < MAX_PLIES:
            if time.perf_counter() >= deadline:
                incomplete.append(seed)
                capped = True
                break
            view = game.public_view()
            turns += 1
            if view.bag_count == 0 and len(view.rack) + view.opponent_rack_size > 6:
                eligible += 1
                plays = generate_plays(view.board, view.rack, lexicon)
                outplay_indexes = [i for i, play in enumerate(plays)
                                   if len(play.placements) == len(view.rack)]
                if outplay_indexes:
                    states_with_outplay += 1
                    rack = [token for token, count in sorted(view.unseen.items())
                            for _ in range(count)]
                    matrix = native_diagnostic_depth2_trial_values(
                        view, plays, [{"rack": rack, "evaluator_seed": seed * 1000 + plies}],
                        transition="legal_state", endgame_mode=view.endgame_mode,
                    )
                    values = [row[0] for row in matrix]
                    best_index = max(range(len(plays)), key=lambda i: values[i])
                    # Keep only hashes and action values; no board, rack, or move text is retained.
                    state_rows.append({
                        "seed": seed,
                        "state_id": state_id(seed, game, view),
                        "action_ids": [move_id(play) for play in plays],
                        "values": values,
                        "scores": [play.score for play in plays],
                        "outplay": [i in outplay_indexes for i in range(len(plays))],
                        "best_action_id": move_id(plays[best_index]),
                        "best_is_outplay": best_index in outplay_indexes,
                        "opponent_rack_face_value": sum(tile.value for tile in game.racks[1 - game.turn]),
                        "legal_move_count": len(plays),
                        "outplay_count": len(outplay_indexes),
                    })
            game.apply(greedy.choose(view))
            plies += 1
        if capped:
            break
        if game.over:
            games_complete += 1
        else:
            incomplete.append(seed)
    result = {
        "experiment_id": "M-942", "arm": arm,
        "status": "complete" if not incomplete else "incomplete",
        "seeds": list(SEEDS), "games_complete": games_complete,
        "incomplete_seeds": incomplete, "max_plies_per_game": MAX_PLIES,
        "cap_seconds": CAP_SECONDS, "stopped_for_cap": capped,
        "turns": turns, "eligible_states": eligible,
        "states_with_legal_outplay": states_with_outplay,
        "analyzed_outplay_states": len(state_rows), "states": state_rows,
        "elapsed_seconds": time.perf_counter() - started,
        "python": sys.version, "platform": platform.platform(),
        "lexicon_sha256": sha256(lexicon_path),
        "native_extension_path": str(extension_path),
        "native_extension_sha256": loaded_extension_sha256,
        "script_sha256": sha256(Path(__file__).resolve()),
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        raise FileExistsError(output)
    output.write_text(json.dumps(result, sort_keys=True) + "\n", encoding="utf-8")
    return {k: result[k] for k in ("arm", "status", "games_complete", "eligible_states",
                                    "states_with_legal_outplay", "elapsed_seconds")}


def analyze(control_path: Path, treatment_path: Path, output: Path) -> dict:
    control = json.loads(control_path.read_text())
    treatment = json.loads(treatment_path.read_text())
    if control["status"] != "complete" or treatment["status"] != "complete":
        raise RuntimeError("analysis requires complete arms")
    c = {x["state_id"]: x for x in control["states"]}
    t = {x["state_id"]: x for x in treatment["states"]}
    if c.keys() != t.keys() or len(c) < 20:
        raise RuntimeError(f"paired state mismatch or insufficient cohort: {len(c)} vs {len(t)}")
    value_deltas = []
    candidate_rows = 0
    outplay_rows = 0
    exact_delta_rows = 0
    unchanged_rows = 0
    state_rows = []
    for key in sorted(c):
        a, b = c[key], t[key]
        ca = dict(zip(a["action_ids"], zip(a["values"], a["outplay"])))
        tb = dict(zip(b["action_ids"], zip(b["values"], b["outplay"])))
        if ca.keys() != tb.keys() or a["best_action_id"] not in ca or b["best_action_id"] not in tb:
            raise RuntimeError(f"legal action mismatch at state {key}")
        by_action = []
        for action in ca:
            old, out = ca[action]
            new, new_out = tb[action]
            if out != new_out:
                raise RuntimeError("outplay classification mismatch")
            delta = new - old
            candidate_rows += 1
            if out:
                outplay_rows += 1
                value_deltas.append(delta)
                if abs(delta - 2 * a["opponent_rack_face_value"]) <= 1e-6:
                    exact_delta_rows += 1
            elif abs(delta) <= 1e-6:
                unchanged_rows += 1
            by_action.append((action, out, old, new))
        state_rows.append({
            "seed": a["seed"], "state_id": key,
            "control_best_is_outplay": ca[a["best_action_id"]][1],
            "treatment_best_is_outplay": tb[b["best_action_id"]][1],
            "same_best_action": a["best_action_id"] == b["best_action_id"],
            "candidate_count": len(ca), "outplay_count": sum(x[1] for x in ca.values()),
            "outplay_mean_delta": sum(x[3] - x[2] for x in by_action if x[1]) /
                max(1, sum(x[1] for x in by_action)),
            "outplay_advantage_over_best_nonoutplay_delta": None,
        })
        old_best_non = max((v for _, (v, o) in ca.items() if not o), default=None)
        new_best_non = max((v for _, (v, o) in tb.items() if not o), default=None)
        old_best_out = max((v for _, (v, o) in ca.items() if o), default=None)
        new_best_out = max((v for _, (v, o) in tb.items() if o), default=None)
        state_rows[-1]["outplay_advantage_over_best_nonoutplay_delta"] = (
            (new_best_out - new_best_non) - (old_best_out - old_best_non)
            if old_best_non is not None and new_best_non is not None else None
        )
    # Cluster uncertainty by self-play game seed, with a paired state-level outplay-selection rate.
    by_seed: dict[int, list[dict]] = {}
    for row in state_rows:
        by_seed.setdefault(row["seed"], []).append(row)
    seed_deltas = []
    for seed, rows in by_seed.items():
        control_rate = sum(x["control_best_is_outplay"] for x in rows) / len(rows)
        treatment_rate = sum(x["treatment_best_is_outplay"] for x in rows) / len(rows)
        seed_deltas.append({"seed": seed, "delta": treatment_rate - control_rate,
                            "control_rate": control_rate, "treatment_rate": treatment_rate})
    try:
        import scipy.stats as stats
        vals = [x["delta"] for x in seed_deltas]
        mean = sum(vals) / len(vals)
        sem = float(stats.sem(vals))
        q = float(stats.t.ppf(.975, len(vals) - 1))
        selection_ci = {"n_seed_clusters": len(vals), "mean": mean,
                        "lower": mean - q * sem, "upper": mean + q * sem,
                        "confidence": .95}
    except Exception:
        selection_ci = None
    result = {
        "experiment_id": "M-942", "status": "complete_diagnostic",
        "matched_outplay_states": len(c), "candidate_rows": candidate_rows,
        "outplay_candidate_rows": outplay_rows,
        "treatment_minus_control_outplay_delta_exact_rate": exact_delta_rows / max(1, outplay_rows),
        "nonoutplay_unchanged_rate": unchanged_rows / max(1, candidate_rows - outplay_rows),
        "best_action_disagreement_rate": sum(not x["same_best_action"] for x in state_rows) / len(state_rows),
        "control_outplay_choice_rate": sum(x["control_best_is_outplay"] for x in state_rows) / len(state_rows),
        "treatment_outplay_choice_rate": sum(x["treatment_best_is_outplay"] for x in state_rows) / len(state_rows),
        "outplay_choice_rate_paired_seed_ci": selection_ci,
        "per_state": state_rows, "per_seed": seed_deltas,
        "control_runtime_seconds": control["elapsed_seconds"],
        "treatment_runtime_seconds": treatment["elapsed_seconds"],
        "runtime_ratio_treatment_over_control": treatment["elapsed_seconds"] / control["elapsed_seconds"],
        "interpretation_limit": "Greedy self-play counterfactual value diagnostic only; no match-strength, generalization, or promotion claim.",
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        raise FileExistsError(output)
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return {k: result[k] for k in ("status", "matched_outplay_states", "candidate_rows",
                                   "best_action_disagreement_rate", "control_outplay_choice_rate",
                                   "treatment_outplay_choice_rate", "outplay_choice_rate_paired_seed_ci",
                                   "runtime_ratio_treatment_over_control")}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    run = sub.add_parser("run")
    run.add_argument("--arm", choices=("pre_m936", "bagless_terminal_corrected"), required=True)
    run.add_argument("--output", type=Path, required=True)
    ana = sub.add_parser("analyze")
    ana.add_argument("--control", type=Path, required=True)
    ana.add_argument("--treatment", type=Path, required=True)
    ana.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.cmd == "run":
        print(json.dumps(run_arm(args.output, args.arm)))
    else:
        print(json.dumps(analyze(args.control, args.treatment, args.output)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
