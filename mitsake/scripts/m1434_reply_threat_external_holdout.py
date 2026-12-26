"""M1434: independent M1350 validation of M1433's public reply-threat predictor."""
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
PANEL_PATH = EXP / "M1350_main_control_panel.json"
AUDIT_PATH = EXP / "M1350_main_control_audit.json"
TURNS_PATH = EXP / "M1350_main_control_turns.jsonl"
PREREG = EXP / "M1434_reply_threat_external_holdout_preregistration.md"
WORLDS, BOOT_SEED = 64, 14340001


def auc(labels: list[int], probs: list[float]) -> float:
    pos = [p for y, p in zip(labels, probs) if y]
    neg = [p for y, p in zip(labels, probs) if not y]
    if not pos or not neg:
        return float("nan")
    return sum(1.0 if a > b else .5 if a == b else 0.0 for a in pos for b in neg) / (len(pos) * len(neg))


def percentile(xs: list[float], q: float) -> float:
    return xs[min(len(xs) - 1, int(q * (len(xs) - 1)))]


def main() -> None:
    if not PREREG.is_file():
        raise FileNotFoundError(PREREG)
    audit = json.loads(AUDIT_PATH.read_text(encoding="utf-8"))
    if audit.get("stage") != "integrity_pass" or audit.get("games_completed") != 64 or audit.get("integrity_errors"):
        raise RuntimeError("M1350 source cohort failed its named audit gate")
    panel = json.loads(PANEL_PATH.read_text(encoding="utf-8"))
    details = {int(g["index"]): g for g in panel["games_detail"]}
    lex_path = default_lexicon_path()
    lex = Lexicon(lex_path.read_text(encoding="utf-8").splitlines(), name="NWL23", path=str(lex_path))
    turns: dict[int, list[dict]] = collections.defaultdict(list)
    with TURNS_PATH.open(encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            turns[int(row["game_index"])].append(row)
    eligible = []
    for game_idx, rows in turns.items():
        rows.sort(key=lambda row: int(row["turn_index"]))
        for a, b in zip(rows, rows[1:]):
            if (a.get("agent_id") == "search" and str(b.get("agent_id", "")).startswith("macondo")
                    and 1 <= int(a.get("bag_count_before", -1)) <= 14):
                eligible.append((a, b, details[game_idx]))
    records = []
    for a, reply, game in eligible:
        view = a["public_view_before"]
        board = Board()
        for rr, row in enumerate(view["board"]):
            for cc, token in enumerate(row):
                if token is not None:
                    text = str(token)
                    board.place(rr, cc, Tile(text.upper(), text.islower()))
        rack = [Tile(x.upper(), x == "?") for x in view["rack"]]
        legal = native_list_plays(board, rack, lex)
        move = next((m for m in legal if notation(board, m) == a.get("move_notation")), None)
        if move is None:
            raise RuntimeError(f"M1350 Search move mismatch at game={a['game_index']} turn={a['turn_index']}")
        after = board.copy()
        for p in move.placements:
            after.place(p.row, p.col, Tile(p.letter, p.is_blank))
        unknown = [tile for tile, count in sorted(view["unseen"].items()) for _ in range(int(count))]
        opp_size = int(view["opponent_rack_size"])
        if len(unknown) != opp_size + int(view["bag_count"]):
            raise RuntimeError("M1350 public unseen inventory mismatch")
        rng = random.Random((int(a["seed"]) << 20) ^ int(a["turn_index"]) ^ BOOT_SEED)
        maximum = []
        for _ in range(WORLDS):
            rack_tokens = rng.sample(unknown, opp_size)
            opponent_rack = [Tile(t, t == "?") for t in rack_tokens]
            maximum.append(float(native_max_play_score(after, opponent_rack, lex).max_score))
        actual = float(reply.get("move_score") or 0)
        records.append({
            "pairing_key": int(game["pairing_key"]), "game_index": int(a["game_index"]),
            "bag": int(a["bag_count_before"]), "pred_p50": sum(x >= 50 for x in maximum) / WORLDS,
            "pred_mean_max": statistics.mean(maximum), "actual_reply_score": actual,
            "actual_reply_ge50": int(actual >= 50),
        })
    labels = [r["actual_reply_ge50"] for r in records]
    probs = [r["pred_p50"] for r in records]
    loo = []
    for row in records:
        other = [r["actual_reply_ge50"] for r in records if r["pairing_key"] != row["pairing_key"]]
        loo.append(sum(other) / len(other) if other else 0.0)
    gain = [(y-b) ** 2 - (y-p) ** 2 for y,b,p in zip(labels, loo, probs)]
    grouped = collections.defaultdict(list)
    for i, row in enumerate(records):
        grouped[row["pairing_key"]].append(i)
    clusters = sorted(grouped)
    rng = random.Random(BOOT_SEED)
    auc_boot, brier_boot = [], []
    for _ in range(20_000):
        sample = [rng.choice(clusters) for _ in clusters]
        idx = [i for c in sample for i in grouped[c]]
        auc_boot.append(auc([labels[i] for i in idx], [probs[i] for i in idx]))
        brier_boot.append(statistics.mean(gain[i] for i in idx))
    auc_boot = sorted(x for x in auc_boot if x == x)
    brier_boot.sort()
    observed_auc = auc(labels, probs)
    mean_gain = statistics.mean(gain)
    result = {
        "experiment": "M1434", "stage": "independent_reply_threat_validation_complete",
        "preregistration": PREREG.name,
        "input_sha256": {"panel": hashlib.sha256(PANEL_PATH.read_bytes()).hexdigest(),
                         "audit": hashlib.sha256(AUDIT_PATH.read_bytes()).hexdigest(),
                         "turns": hashlib.sha256(TURNS_PATH.read_bytes()).hexdigest(),
                         "lexicon": hashlib.sha256(lex_path.read_bytes()).hexdigest()},
        "source_audit": audit["stage"], "source_games": audit["games_completed"],
        "eligible_pairs": len(eligible), "sampled_roots": len(records),
        "pairing_clusters": len(clusters), "worlds_per_root": WORLDS,
        "actual_reply_ge50": sum(labels), "actual_reply_ge50_rate": statistics.mean(labels),
        "auc": observed_auc,
        "auc_cluster_bootstrap_ci95": [percentile(auc_boot, .025), percentile(auc_boot, .975)],
        "brier_improvement_vs_loo_cluster_prevalence": mean_gain,
        "brier_improvement_cluster_bootstrap_ci95": [percentile(brier_boot, .025), percentile(brier_boot, .975)],
        "max_score_mae": statistics.mean(abs(r["pred_mean_max"]-r["actual_reply_score"]) for r in records),
        "registered_gate": {"auc_ge_0_60": observed_auc >= .60,
                            "auc_ci_lower_gt_0_50": percentile(auc_boot, .025) > .50,
                            "brier_gain_ge_0_01": mean_gain >= .01},
        "records": records,
        "strength_inference_permitted": False,
    }
    out = EXP / "M1434_results.json"
    out.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k != "records"}, indent=2, allow_nan=False))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
