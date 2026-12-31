"""Frozen M1373 immediately after Search draws and at its pre-move decisions.

Exploratory retrospective scoring only. No plays are generated, no lexicon
is loaded and no labels enter model input. The M1486 inclusion rule requires
another Search turn. It therefore selects positions by availability.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations
import hashlib
import json
from math import erfc, sqrt
from pathlib import Path
import sys

import numpy as np
import torch

from paired_prefix import VAULT, arm, phase, read, require

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "training"))
import m1243_spatial_value as spatial
import m1373_spatial_outcome as outcome

MODEL_SHA = "5b6e44851f1f50d03424999c85c7f9a26e39b9ca556edbf78d47998951143f31"


def normal(margin, bag, offset):
    scale = 25 * sqrt(2 * (1 + bag / 8))
    mean = margin + offset
    loss = 0.5 * erfc((mean + .5) / scale)
    win = 0.5 * erfc((.5 - mean) / scale)
    return [loss, max(0, 1 - loss - win), win]


def features(board, owners, rack, me, other, bag, actor, j, kind):
    rel = np.where(owners == 0, 0, np.where(owners == actor + 1, 1, 2))
    tiles = spatial._board_ids(board)
    require(np.array_equal(tiles == 0, rel == 0), "owner/board mismatch")
    rack_unseen = spatial._rack_and_unseen(board, rack)
    global_values = [
        (me - other) / 500, me / 500, other / 500, bag / 100, board.count(".") / 225,
        j / 180, len(rack) / 7, sum(t in "AEIOU" for t in rack) / 7,
        rack.count("S") / 2, rack.count("?") / 2, kind == "play", kind == "exchange", kind == "pass"
    ]
    return dict(tile=tiles, owner=rel, premium=spatial.PREMIUMS_FLAT,
                tile_counts=np.stack(rack_unseen, axis=1),
                globals=np.asarray(global_values, dtype=np.float32))


def public_rows(games, prefix):
    batch, meta = [], []
    for index, turns in games.items():
        owners = np.zeros(225, dtype=np.int64)
        for j, turn in enumerate(turns):
            before, after = ("".join(turn["board_" + t]) for t in ("before", "after"))
            require(len(before) == len(after) == 225, "board dimensions")
            actor = turn["player"]
            if prefix and turn["agent_id"] == "search":
                # Snapshot before the current action. The constant play flag
                # matches the published correction, including on pass turns.
                pre = turn["public_view_before"]
                me, other = pre["scores"][actor], pre["scores"][1 - actor]
                bag = pre["bag_count"]
                batch.append(features(before, owners, pre["rack"], me, other, bag, actor, j, "play"))
                meta.append((index, me - other, bag, j))
            added = Counter()
            for p, (old, new) in enumerate(zip(before, after)):
                if new == old:
                    continue
                require(old == "." and not owners[p], "occupied square changed")
                added["?" if new.islower() else new] += 1
                owners[p] = 1 + actor
            if prefix or turn["agent_id"] != "search" or j + 2 >= len(turns):
                continue

            # The next actor sees the after-board and new scores. A subsequent
            # Search record supplies only Search's own post-refill rack.
            following = turns[j + 1]
            rack = turns[j + 2]["public_view_before"]["rack"]
            kind = turn["move_kind"]
            require(kind in ("play", "pass", "exchange") and bool(added) == (kind == "play"),
                    "unexpected move")
            pre = turn["public_view_before"]
            exchange = turn.get("own_exchange", [])
            require(bool(exchange) == (kind == "exchange"), "missing exchange")
            if exchange:
                require(pre["bag_count"] >= 7, "invalid exchange")
            kept = Counter(pre["rack"])
            spent = added + Counter(exchange)
            require(spent <= kept, "invalid expenditure")
            kept.subtract(spent)
            require(+kept <= Counter(rack), "post-draw tiles")
            drawn = Counter(rack) - kept
            bag = following["bag_count_before"]
            require(sum(drawn.values()) == pre["bag_count"] - bag + len(exchange) and
                    drawn <= Counter(pre["unseen"]), "refill mismatch")
            require(len(rack) == following["rack_sizes_before"][actor], "post-draw size")
            me, other = following["scores_before"][actor], following["scores_before"][1 - actor]
            batch.append(features(after, owners, rack, me, other, bag, actor, j, kind))
            meta.append((index, me - other, bag, j))
    return batch, np.array(meta)


@torch.inference_mode()
def predict(model, rows):
    predictions = []
    for start in range(0, len(rows), 64):
        part = rows[start:start + 64]
        batch = {k: torch.from_numpy(np.stack([row[k] for row in part])) for k in part[0]}
        predictions.append(torch.softmax(model(batch)[0], dim=-1).numpy())
    return np.concatenate(predictions).astype(np.float64)


def paired_se(delta, cluster, n):
    # Ratio of total row loss difference to total rows. Retain empty deals.
    sums = np.bincount(cluster, weights=delta - delta.mean(), minlength=n)
    return np.linalg.norm(sums) * sqrt(n / (n - 1)) / len(delta)


def metrics(predictions, y, game, deals):
    brier = {k: np.square(probs - np.eye(3)[y]).sum(1) for k, probs in predictions.items()}
    ll = {k: -np.log(np.clip(probs[np.arange(len(y)), y], 1e-8, 1)).mean()
          for k, probs in predictions.items()}
    delta = brier["model"] - brier["tempo"]
    size = np.bincount(game, minlength=2 * deals)
    by_game = np.bincount(game, weights=delta, minlength=2 * deals)
    ok = size > 0
    sensitivity = {}
    if "shifted" in brier:
        diff = brier["shifted"] - brier["tempo"]
        sensitivity = dict(shifted_minus_tempo=round(float(diff.mean()), 6),
                           shifted_se=round(float(paired_se(diff, game // 2, deals)), 6))
    return dict(rows=len(y), deals=len(set(game // 2)), **sensitivity,
                brier={k: round(float(x.mean()), 6) for k, x in brier.items()},
                logloss={k: round(float(x), 6) for k, x in ll.items()},
                model_minus_tempo=round(float(delta.mean()), 6),
                paired_se=round(float(paired_se(delta, game // 2, deals)), 6),
                half_minus_tempo_se=round(float(paired_se(brier["half"] - brier["tempo"], game // 2, deals)), 6),
                half_minus_model_se=round(float(paired_se(brier["half"] - brier["model"], game // 2, deals)), 6),
                game_weighted_delta=round(float(np.mean(by_game[ok] / size[ok])), 6))


def swap_test(records, deal_count, within):
    """Mean per-row Brier cost of swapping predictions at exactly tied margin and bag.

    Each pair gets one vote. Both seats for the same deal are excluded from
    matching each other. Deleting a deal removes every pair that touches it.
    """
    pairs = defaultdict(list)
    for eid, d, margin, bag, p, y, _ in records:
        pairs[(eid if within else None, margin, bag)].append((d, p, y))
    impact = np.zeros(deal_count)
    touches = np.zeros(deal_count, dtype=np.int64)
    n = discordant = 0
    cost = 0.0
    for group in pairs.values():
        for (a, p, i), (b, q, j) in combinations(group, 2):
            if a == b:
                continue
            # Half the difference between summed Briers after/before swapping.
            change = (p[i] - q[i]) - (p[j] - q[j])
            n += 1
            discordant += int(i != j)
            cost += change
            for d in (a, b):
                impact[d] += change
                touches[d] += 1
    require(touches.sum() == 2 * n and np.isclose(impact.sum(), 2 * cost), "pair accounting")
    result = dict(pairs=n, distinct_labels=discordant, deals=int(np.count_nonzero(touches)))
    if n and np.all(touches < n):
        loo = (cost - impact) / (n - touches)
        se = np.linalg.norm(loo - loo.mean()) * sqrt((deal_count - 1) / deal_count)
        result.update(swap_penalty=round(float(cost / n), 6), jackknife_se=round(float(se), 6))
    return result


def score(model, eid, games, hashes, deals, prefix):
    rows, meta = public_rows(games, prefix)
    game, margin, bag, turn = meta.T
    probs = predict(model, rows)
    score_only = np.array([normal(d, b, 0) for d, b in zip(margin, bag)])
    tempo = np.array([normal(d, b, 15 if prefix else -15) for d, b in zip(margin, bag)])
    estimators = {"score": score_only, "tempo": tempo, "model": probs, "half": .5 * (probs + tempo)}
    if prefix:
        # Sensitivity only. Change both actor score and lead consistently to
        # compensate for the turn difference between training and inference.
        for row in rows:
            row["globals"][:2] += 30 / 500
        estimators["shifted"] = predict(model, rows)
    # Evaluation only. Join terminal labels after all predictions.
    details = read(VAULT / f"{eid}_main_control_panel.json")["games_detail"]
    for i, g in games.items():
        require(i == details[i]["index"] and g[0]["seed"] == details[i]["seed"], "game mismatch")
    labels = np.array([int(details[i]["outcome_a"] * 2) for i in game])
    out = {"hashes": hashes, "games": len(games)}
    groups = np.array([phase(b) for b in bag])
    for key in ("all", "31+", "15-30", "7-14", "1-6", "0"):
        idx = np.ones(len(game), dtype=bool) if key == "all" else groups == key
        out[key] = metrics({k: v[idx] for k, v in estimators.items()}, labels[idx], game[idx], len(deals))
    if prefix:
        correction = read(VAULT / "PREFIX_ONLY_VALUE_CORRECTION_2026-12-27.json")
        require(correction["model_sha256"] == MODEL_SHA, "different correction model")
        ref = correction["cohorts"][eid]["prefix_only_evaluation"]
        require(out["all"]["rows"] == ref["rows"], "prefix row mismatch")
        for k in ("brier", "logloss"):
            for pred, name in (("model", "model"), ("score", "baseline_score_bag_normal")):
                require(abs(out["all"][k][pred] - ref[name][k]) < 1e-5, "prefix drift")
    elif eid == "M1476":
        ref = read(VAULT / "M1486_zero_shot_validation.json")
        require(out["all"]["rows"] == ref["eligible_rows"], "M1486 row mismatch")
        for k in ("brier", "logloss"):
            ref_key = "mean_brier" if k == "brier" else "mean_wdl_logloss"
            require(abs(out["all"][k]["model"] - ref["metrics"][ref_key]) < 1e-5, "M1486 drift")
    return out, list(zip(game // 2, margin, bag, probs, labels, turn))


def main():
    torch.set_num_threads(1)
    path = VAULT / "M1373_models/candidate.pt"
    require(hashlib.sha256(path.read_bytes()).hexdigest() == MODEL_SHA, "unexpected weights")
    model = outcome.OutcomeSpatialValueNet().cpu()
    model.load_state_dict(torch.load(path, map_location="cpu", weights_only=True)["state_dict"])
    model.eval()
    results = {"research_stage": "exploration", "model_sha256": MODEL_SHA, "torch": str(torch.__version__)}
    records, seeds = {"post": [], "prefix": []}, set()
    results.update(post={}, prefix={})
    for eid in ("M1476", "M1474", "M1475"):
        games, hashes, deals = arm(eid, "control", include_own_exchange=True)
        require(deals.isdisjoint(seeds), "overlapping control deals")
        for timing in records:
            out, rows = score(model, eid, games, hashes, deals, timing == "prefix")
            results[timing][eid] = out
            records[timing].extend((eid, int(d) + len(seeds), *rest) for d, *rest in rows)
        seeds.update(deals)
    for timing, rows in records.items():
        results[timing]["exact_matches"] = {
            key: swap_test([r for r in rows if r[-1] >= start], len(seeds), within)
            for key, within, start in (("pooled", False, 0), ("within_cohort", True, 0),
                                       ("from_third_ply", False, 2), ("within_from_third_ply", True, 2))
        }
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
