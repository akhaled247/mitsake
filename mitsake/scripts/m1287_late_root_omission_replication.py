from __future__ import annotations

import hashlib
import json
import os
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"))

import m1286_audited_game_loss_decision_diagnostic as prior

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCE = EXP / "M1284_panel_control_turns.jsonl"
M1286 = EXP / "M1286_audited_game_loss_decision_diagnostic.json"
OUTPUT = EXP / "M1287_late_root_omission_replication.json"
SEED = 128709041
BOOTSTRAPS = 20_000


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def selected_rows() -> tuple[list[dict], dict[str, list[dict]]]:
    records, outcomes = prior.load_games()
    by_game: dict[int, list[dict]] = {}
    by_seed: dict[int, set[int]] = {}
    for row in records:
        game, seed = int(row["game_index"]), int(row["seed"])
        by_game.setdefault(game, []).append(row)
        by_seed.setdefault(seed, set()).add(game)
    excluded = set(map(int, json.loads(M1286.read_text(encoding="utf-8-sig"))["selected_clusters"]))
    cells: dict[str, list[dict]] = {"win": [], "loss": []}
    for seed, game_ids in by_seed.items():
        if seed in excluded:
            continue
        game = min(game_ids)
        label = outcomes[game]
        if label not in cells:
            continue
        plays = [row for row in by_game[game] if row.get("agent_id") == "search"
                 and row.get("move_kind") == "play" and 7 <= int(row["bag_count_before"]) <= 19]
        if not plays:
            continue
        row = min(plays, key=lambda r: (abs(int(r["bag_count_before"]) - 13), int(r["turn_index"])))
        cells[label].append({"phase": "late", "outcome": label, "cluster": seed, "row": row})
    selected: list[dict] = []
    smoke: dict[str, list[dict]] = {"win": [], "loss": []}
    for label in ("win", "loss"):
        ordered = sorted(cells[label], key=lambda item: hashlib.sha256(
            f"M1287:{label}:{item['cluster']}".encode()
        ).digest())
        if len(ordered) < 9:
            raise RuntimeError(f"M1287 requires 9 available {label} clusters, found {len(ordered)}")
        selected.extend(ordered[:8])
        smoke[label].extend(ordered[8:])
    ids = [int(item["cluster"]) for item in selected]
    smoke_rows = [item["row"] for group in smoke.values() for item in group]
    if len(ids) != 16 or len(set(ids)) != 16:
        raise RuntimeError("M1287 cohort must contain 16 distinct clusters")
    if set(ids) & excluded:
        raise RuntimeError("M1287 overlaps M1286")
    return selected, {"rows": smoke_rows}


def bootstrap_loss_minus_win(rows: list[dict]) -> tuple[float, list[float]]:
    losses = [float(r["depth2_omission_delta"]) for r in rows if r["outcome"] == "loss"]
    wins = [float(r["depth2_omission_delta"]) for r in rows if r["outcome"] == "win"]
    if len(losses) != 8 or len(wins) != 8:
        raise RuntimeError("M1287 W/L cohort balance mismatch")
    point = statistics.fmean(losses) - statistics.fmean(wins)
    rng = random.Random(128709042)
    draws = sorted(
        statistics.fmean(losses[rng.randrange(8)] for _ in range(8))
        - statistics.fmean(wins[rng.randrange(8)] for _ in range(8))
        for _ in range(BOOTSTRAPS)
    )
    return point, [draws[499], draws[19_499]]


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    if not SOURCE.is_file() or not M1286.is_file():
        raise SystemExit("missing audited M1284/M1286 source")
    if OUTPUT.exists() and not (args.preflight or args.smoke):
        raise SystemExit(f"refusing to overwrite {OUTPUT}")
    selected, smoke = selected_rows()
    if args.preflight:
        print(json.dumps({"selected": [{k: v for k, v in item.items() if k != "row"} for item in selected],
                          "smoke_clusters": sorted({int(r["seed"]) for r in smoke["rows"]})}, indent=2))
        return 0
    os.environ["MITSAKE_SEARCH_PARALLEL_WORKERS"] = "4"
    lexicon = prior.get_cached_lexicon(str(prior.default_lexicon_path()))
    prior._ensure_trie(lexicon)
    if args.smoke:
        if not smoke["rows"]:
            raise RuntimeError("M1287 has no unselected late-game smoke view")
        row = smoke["rows"][0]
        item = {"phase": "smoke", "outcome": "excluded", "cluster": int(row["seed"]), "row": row}
        value = prior.values_for_position(item, lexicon, SEED ^ 0x7F000000, reps=1)
        print(json.dumps({"status": "EXCLUDED_SMOKE", "cluster": value["cluster"],
                          "roots": len(value["root_ids"]), "worlds": 32}))
        return 0
    rows = []
    for i, item in enumerate(selected):
        value = prior.values_for_position(item, lexicon, SEED, reps=1)
        rows.append(value)
        outside = value["d2_best_union_index"] not in [
            value["root_ids"].index(root) for root in value["equity_root_ids"]
        ]
        print(f"view={i+1}/16 {item['outcome']} cluster={item['cluster']} "
              f"outside={outside} omission={value['depth2_omission_delta']:.3f} "
              f"actual-regret={value['actual_d2_reference_regret']:.3f}", flush=True)
    diff, ci = bootstrap_loss_minus_win(rows)
    binary = Path(__import__("scrabble_native").__file__).resolve()
    output = {
        "experiment": "M1287", "status": "COMPLETE_LATE_GAME_PROXY_REPLICATION",
        "source_sha256": sha(SOURCE), "prior_result_sha256": sha(M1286),
        "runner_sha256": sha(Path(__file__)), "native_binary_path": str(binary),
        "native_binary_sha256": sha(binary), "selected_clusters": [int(r["cluster"]) for r in selected],
        "seed_namespace": SEED, "workers": 4, "worlds_per_root": 32,
        "selected_views": len(rows),
        "outside_equity6_count": sum(
            r["d2_best_union_index"] not in [r["root_ids"].index(root) for root in r["equity_root_ids"]]
            for r in rows
        ),
        "outside_equity6_count_by_outcome": {
            label: sum(r["outcome"] == label and r["d2_best_union_index"] not in [
                r["root_ids"].index(root) for root in r["equity_root_ids"]
            ] for r in rows) for label in ("win", "loss")
        },
        "mean_omission_delta": statistics.fmean(float(r["depth2_omission_delta"]) for r in rows),
        "loss_minus_win_omission_delta": diff,
        "loss_minus_win_omission_delta_ci95": ci,
        "mean_actual_root_regret": statistics.fmean(float(r["actual_d2_reference_regret"]) for r in rows),
        "rows": rows,
        "limitations": [
            "D2 legacy is a policy-dependent diagnostic reference, not terminal truth.",
            "M1284 outcomes are exposed development labels and cannot confirm strength.",
            "This cohort tests late-game recurrence only; it does not estimate a production candidate-pool effect.",
        ],
    }
    with OUTPUT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(output, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({k: output[k] for k in (
        "outside_equity6_count", "outside_equity6_count_by_outcome", "mean_omission_delta",
        "loss_minus_win_omission_delta", "loss_minus_win_omission_delta_ci95", "mean_actual_root_regret",
    )}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
