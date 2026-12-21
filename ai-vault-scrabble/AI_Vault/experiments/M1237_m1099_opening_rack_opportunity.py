"""M1237: exact first-rack scoring opportunity audit on the M1099 panel."""
from __future__ import annotations

import hashlib
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EXP = Path(__file__).resolve().parent
TRACE = EXP / "M1099_turn_progress.jsonl"
SUMMARY = EXP / "M1099_panel_summary.json"
PREREG = EXP / "M1237_m1099_opening_rack_opportunity_preregistration.md"
OUTPUT = EXP / "M1237_m1099_opening_rack_opportunity_results.json"
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import native_list_plays

BOOTSTRAP_REPLICATES = 20_000
BOOTSTRAP_SEED = 12_370_001


def extract_games(events, summary, lexicon):
    records = summary["game_records"]
    games = {(int(row["seed"]), int(row["game_index"])): row
             for row in records if row.get("arm") == "champion"}
    first = {}
    for event in events:
        if event.get("agent_id") != "search":
            continue
        key = (int(event["seed"]), int(event["game_index"]))
        if key not in first or int(event["turn_index"]) < int(first[key]["turn_index"]):
            first[key] = event
    if len(games) != 40 or len(first) != 40:
        raise ValueError(f"M1237 expected 40 complete champion games/first views, got {len(games)}/{len(first)}")
    output = []
    parity_checks = 0
    for key in sorted(games):
        event = first[key]
        game = games[key]
        if key != (int(event["seed"]), int(event["game_index"])):
            raise ValueError("M1237 game/trace mapping mismatch")
        raw = event.get("public_view_before")
        if not isinstance(raw, dict) or not raw.get("rack"):
            raise ValueError("M1237 first actor view lacks its own rack")
        if event.get("move_kind") != "play":
            raise ValueError("M1237 first Mitsake decision is not a play")
        view = deserialize_view(raw, lexicon)
        native = native_list_plays(view.board, view.rack, lexicon)
        python = generate_plays(view.board, view.rack, lexicon)
        native_by_key = {move.placement_key(): move for move in native}
        python_by_key = {move.placement_key(): move for move in python}
        if set(native_by_key) != set(python_by_key) or len(native) != len(native_by_key):
            raise ValueError("M1237 native/Python legal set mismatch on first rack")
        parsed = parse_macondo_play_line(view.board, event["move_notation"], lexicon)
        chosen = native_by_key.get(parsed.placement_key())
        py_chosen = python_by_key.get(parsed.placement_key())
        if chosen is None or py_chosen is None or chosen.score != int(event["move_score"]):
            raise ValueError("M1237 logged first play not present with its exact score")
        if chosen.score != py_chosen.score:
            raise ValueError("M1237 native/Python logged play score mismatch")
        max_score = max(move.score for move in native)
        output.append({
            "game_hash": hashlib.sha256(f"M1237-game|{game['seed']}|{game['game_index']}".encode()).hexdigest(),
            "cluster_hash": hashlib.sha256(f"M1237-cluster|{game['seed']}".encode()).hexdigest(),
            "result": game["result"],
            "bingo_available": int(any(len(move.placements) == 7 for move in native)),
            "max_legal_score": max_score,
            "chosen_score": int(event["move_score"]),
            "chosen_score_regret": max_score - int(event["move_score"]),
            "max_score_tie_count": sum(move.score == max_score for move in native),
        })
        parity_checks += 1
    return output, parity_checks


def difference(rows, metric):
    wins = [row[metric] for row in rows if row["result"] == "W"]
    losses = [row[metric] for row in rows if row["result"] == "L"]
    if not wins or not losses:
        raise ValueError("M1237 descriptive contrast lacks W or L games")
    return sum(wins) / len(wins) - sum(losses) / len(losses)


def bootstrap(rows, metric):
    by = {}
    for row in rows:
        by.setdefault(row["cluster_hash"], []).append(row)
    clusters = sorted(by)
    if len(clusters) != 20 or any(len(by[cluster]) != 2 for cluster in clusters):
        raise ValueError("M1237 bootstrap requires 20 complete paired seed clusters")
    rng = random.Random(BOOTSTRAP_SEED)
    samples = []
    for _ in range(BOOTSTRAP_REPLICATES):
        selected = [rng.choice(clusters) for _ in clusters]
        sample = [row for cluster in selected for row in by[cluster]]
        samples.append(difference(sample, metric))
    samples.sort()
    n = len(samples)
    return [samples[int(0.025 * (n - 1))], samples[int(0.975 * (n - 1))]]


def main():
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUTPUT}")
    started = time.perf_counter()
    trace_hash = hashlib.sha256(TRACE.read_bytes()).hexdigest()
    summary_hash = hashlib.sha256(SUMMARY.read_bytes()).hexdigest()
    prereg_hash = hashlib.sha256(PREREG.read_bytes()).hexdigest()
    lexpath = Path(default_lexicon_path())
    lex_hash = hashlib.sha256(lexpath.read_bytes()).hexdigest()
    lexicon = get_cached_lexicon(str(lexpath))
    events = [json.loads(line) for line in TRACE.read_text(encoding="utf-8").splitlines()]
    summary = json.loads(SUMMARY.read_text(encoding="utf-8"))
    if summary["experiment_id"] != "M1099" or summary["checks"]["all_game_integrity_audits_pass"] is not True:
        raise ValueError("M1237 M1099 summary integrity gate failed")
    rows, parity = extract_games(events, summary, lexicon)
    if sorted(row["result"] for row in rows).count("W") != 19 or sorted(row["result"] for row in rows).count("L") != 21:
        raise ValueError("M1237 M1099 outcome counts disagree with frozen panel summary")
    metrics = ("bingo_available", "max_legal_score", "chosen_score_regret")
    contrasts = {}
    for metric in metrics:
        wins = [row[metric] for row in rows if row["result"] == "W"]
        losses = [row[metric] for row in rows if row["result"] == "L"]
        contrasts[metric] = {"win_mean": sum(wins) / len(wins),
                             "loss_mean": sum(losses) / len(losses),
                             "win_minus_loss": difference(rows, metric),
                             "cluster_bootstrap_95": bootstrap(rows, metric)}
    result = {"experiment": "M1237", "status": "DESCRIPTIVE_M1099_FIRST_RACK_OPPORTUNITY_AUDIT",
              "trace_sha256": trace_hash, "summary_sha256": summary_hash,
              "preregistration_sha256": prereg_hash,
              "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "lexicon": {"filename": lexpath.name, "sha256": lex_hash},
              "games": len(rows), "clusters": 20, "wins": 19, "losses": 21,
              "native_python_root_parity_checks": parity, "contrasts": contrasts,
              "per_game_numeric": rows, "bootstrap_replicates": BOOTSTRAP_REPLICATES,
              "bootstrap_seed": BOOTSTRAP_SEED,
              "elapsed_seconds": round(time.perf_counter() - started, 3),
              "interpretation_limit": "retrospective outcome association; not causal or strength evidence"}
    OUTPUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"games": len(rows), "contrasts": contrasts,
                      "parity": parity, "elapsed_seconds": result["elapsed_seconds"]}, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
