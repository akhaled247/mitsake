"""Outcome-blind calibration screen of public opponent max-reply threat."""
from __future__ import annotations

import collections
import hashlib
import json
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.board import Board  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.moves import notation  # noqa: E402
from scrabble_engine.native_bridge import native_list_plays, native_max_play_score  # noqa: E402
from scrabble_engine.tiles import Tile  # noqa: E402

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PANEL_PATH = EXP / "M1372_main.panel.json"
TURNS_PATH = EXP / "M1372_main.turns.jsonl"
PREREG = EXP / "M1433_public_reply_threat_calibration_preregistration.md"
WORLDS, BOOT_SEED = 64, 14330001


def auc(labels: list[int], probs: list[float]) -> float:
    pos = [p for y, p in zip(labels, probs) if y]
    neg = [p for y, p in zip(labels, probs) if not y]
    if not pos or not neg:
        return float("nan")
    wins = sum(1.0 if a > b else 0.5 if a == b else 0.0 for a in pos for b in neg)
    return wins / (len(pos) * len(neg))


def brier(labels: list[int], probs: list[float]) -> float:
    return statistics.mean((y - p) ** 2 for y, p in zip(labels, probs))


def percentile(sorted_values: list[float], q: float) -> float:
    if not sorted_values:
        return float("nan")
    return sorted_values[min(len(sorted_values) - 1, int(q * (len(sorted_values) - 1)))]


def main() -> None:
    if not PREREG.is_file():
        raise FileNotFoundError(PREREG)
    panel = json.loads(PANEL_PATH.read_text(encoding="utf-8"))
    details = {int(g["index"]): g for g in panel["games_detail"]}
    lex_path = default_lexicon_path()
    lex = Lexicon(lex_path.read_text(encoding="utf-8").splitlines(), name="NWL23", path=str(lex_path))

    turns: dict[int, list[dict]] = collections.defaultdict(list)
    with TURNS_PATH.open(encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            turns[int(r["game_index"])].append(r)
    selected = []
    eligible_i = 0
    for game_idx, rows in turns.items():
        rows.sort(key=lambda r: int(r["turn_index"]))
        for a, b in zip(rows, rows[1:]):
            if (a.get("agent_id") == "search" and b.get("agent_id") == "macondo-zig-auto"
                    and 1 <= int(a.get("bag_count_before", -1)) <= 14):
                if eligible_i % 4 == 0:
                    selected.append((a, b, details[game_idx]))
                eligible_i += 1

    records = []
    for a, reply, game in selected:
        view = a["public_view_before"]
        board = Board()
        for rr, row in enumerate(view["board"]):
            for cc, token in enumerate(row):
                if token is not None:
                    text = str(token)
                    board.place(rr, cc, Tile(text.upper(), text.islower()))
        rack = [Tile(x.upper(), x == "?") for x in view["rack"]]
        plays = native_list_plays(board, rack, lex)
        chosen = next((m for m in plays if notation(board, m) == a.get("move_notation")), None)
        if chosen is None:
            raise RuntimeError(f"M1372 Search play replay mismatch at game {a['game_index']} turn {a['turn_index']}")
        after = board.copy()
        for p in chosen.placements:
            after.place(p.row, p.col, Tile(p.letter, p.is_blank))
        unknown = [tile for tile, count in sorted(view["unseen"].items()) for _ in range(int(count))]
        opponent_size = int(view["opponent_rack_size"])
        if len(unknown) != opponent_size + int(view["bag_count"]):
            raise RuntimeError("M1433 public unseen inventory mismatch")
        rng = random.Random((int(a["seed"]) << 20) ^ int(a["turn_index"]) ^ BOOT_SEED)
        max_scores = []
        for _ in range(WORLDS):
            rack_tokens = rng.sample(unknown, opponent_size)
            opponent_rack = [Tile(t, t == "?") for t in rack_tokens]
            max_scores.append(float(native_max_play_score(after, opponent_rack, lex).max_score))
        spread = int(game["spread_a"])
        records.append({
            "pairing_key": int(game["pairing_key"]),
            "game_index": int(a["game_index"]),
            "bag": int(a["bag_count_before"]),
            "pred_p50": sum(x >= 50 for x in max_scores) / WORLDS,
            "pred_mean_max": statistics.mean(max_scores),
            "actual_reply_score": float(reply.get("move_score") or 0),
            "actual_reply_ge50": int((reply.get("move_score") or 0) >= 50),
            "outcome_group": "close_loss" if -20 <= spread < 0 else "other_loss" if spread < 0 else "win" if spread > 0 else "draw",
        })

    labels = [int(r["actual_reply_ge50"]) for r in records]
    probs = [float(r["pred_p50"]) for r in records]
    all_clusters = sorted({r["pairing_key"] for r in records})
    loo_baseline = []
    for row in records:
        other = [r["actual_reply_ge50"] for r in records if r["pairing_key"] != row["pairing_key"]]
        loo_baseline.append(sum(other) / len(other) if other else 0.0)
    brier_gain = [
        (y - baseline) ** 2 - (y - pred) ** 2
        for y, baseline, pred in zip(labels, loo_baseline, probs)
    ]
    clustered: dict[int, list[int]] = collections.defaultdict(list)
    for i, row in enumerate(records):
        clustered[row["pairing_key"]].append(i)
    rng = random.Random(BOOT_SEED)
    auc_boot, brier_boot = [], []
    for _ in range(20_000):
        picked = [rng.choice(all_clusters) for _ in all_clusters]
        indices = [i for cluster in picked for i in clustered[cluster]]
        yy, pp = [labels[i] for i in indices], [probs[i] for i in indices]
        auc_boot.append(auc(yy, pp))
        brier_boot.append(statistics.mean(brier_gain[i] for i in indices))
    auc_boot = sorted(x for x in auc_boot if x == x)
    brier_boot.sort()
    bins = []
    for lo, hi in ((0.0, .25), (.25, .5), (.5, .75), (.75, 1.000001)):
        items = [r for r in records if lo <= r["pred_p50"] < hi]
        if items:
            bins.append({"pred_range": [lo, min(1.0, hi)], "n": len(items),
                         "mean_pred": statistics.mean(r["pred_p50"] for r in items),
                         "observed_rate": statistics.mean(r["actual_reply_ge50"] for r in items)})
    by_outcome = {}
    for name in ("close_loss", "other_loss", "win", "draw"):
        items = [r for r in records if r["outcome_group"] == name]
        if items:
            by_outcome[name] = {"n": len(items), "observed_reply_ge50_rate": statistics.mean(r["actual_reply_ge50"] for r in items),
                                "mean_predicted_p50": statistics.mean(r["pred_p50"] for r in items)}
    result = {
        "experiment": "M1433", "stage": "public_reply_threat_calibration_complete",
        "preregistration": PREREG.name,
        "input_sha256": {"panel": hashlib.sha256(PANEL_PATH.read_bytes()).hexdigest(),
                         "turns": hashlib.sha256(TURNS_PATH.read_bytes()).hexdigest(),
                         "lexicon": hashlib.sha256(lex_path.read_bytes()).hexdigest()},
        "eligible_pairs": eligible_i, "sampled_roots": len(records), "worlds_per_root": WORLDS,
        "actual_reply_ge50": sum(labels), "actual_reply_ge50_rate": statistics.mean(labels),
        "auc": auc(labels, probs),
        "auc_cluster_bootstrap_ci95": [percentile(auc_boot, .025), percentile(auc_boot, .975)],
        "brier_improvement_vs_loo_cluster_prevalence": statistics.mean(brier_gain),
        "brier_improvement_cluster_bootstrap_ci95": [percentile(brier_boot, .025), percentile(brier_boot, .975)],
        "max_score_mae": statistics.mean(abs(r["pred_mean_max"] - r["actual_reply_score"]) for r in records),
        "calibration_bins": bins, "outcome_groups_descriptive_only": by_outcome,
        "registered_gate": {
            "auc_ge_0_60": auc(labels, probs) >= .60,
            "auc_ci_lower_gt_0_50": percentile(auc_boot, .025) > .50,
            "brier_gain_ge_0_01": statistics.mean(brier_gain) >= .01,
        },
        "records": records,
        "strength_inference_permitted": False,
    }
    out = EXP / "M1433_results.json"
    out.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "records"}, indent=2, allow_nan=False))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
