"""Score the preregistered M640 leave-value likelihood on disjoint game groups."""
from __future__ import annotations

import hashlib
import json
import math
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
sys.path.insert(0, str(ENGINE))
sys.path.insert(0, str(ENGINE / "scripts"))
import m632_score_phase_policy as replay
from scrabble_engine.evaluate import equity, leave_value, remaining_letters
from scrabble_engine.klv2_reader import lexicon_uses_klv2
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays

FREEZE = EXP / "M-640_development_freeze_v2.json"
MANIFEST = EXP / "M-640_development_collection_manifest.json"
PANEL = EXP / "bench-external/M-640_development_20270983_60games.json"
TURNS = EXP / "bench-external/M-640_development_20270983_60games_turns.jsonl"
OUTPUT = EXP / "M-640_development_analysis.json"
ANALYSIS_FREEZE = EXP / "M-640_analysis_freeze.json"
GAMMAS = (0, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 2)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def logp(values: np.ndarray, chosen: int) -> float:
    scaled = values / 6.0
    maximum = float(np.max(scaled))
    return float(scaled[chosen] - maximum - math.log(float(np.exp(scaled - maximum).sum())))


def extract_rows(expected_seeds: list[int]) -> tuple[list[dict], dict]:
    raw = [json.loads(line) for line in TURNS.read_text(encoding="utf-8").splitlines() if line.strip()]
    by_game: dict[int, list[dict]] = defaultdict(list)
    for row in raw:
        by_game[int(row["game_index"])].append(row)
    if sorted(by_game) != list(range(60)):
        raise AssertionError(("game ids", sorted(by_game)))
    lex = get_cached_lexicon(str(default_lexicon_path()))
    if lex.name.lower() != "nwl23" or not lexicon_uses_klv2(lex.name):
        raise AssertionError(("NWL23 KLv2 not active", lex.name))
    scored: list[dict] = []
    eligible_by_game: Counter[int] = Counter()
    replayed = exchanges = passes = settlement_rows = rack_leaks = 0
    for game_id, game_rows in by_game.items():
        game_rows.sort(key=lambda r: int(r["turn_index"]))
        if [int(r["turn_index"]) for r in game_rows] != list(range(len(game_rows))):
            raise AssertionError(("turn gap", game_id))
        if len(game_rows) > 16 or (not game_rows[-1].get("game_over") and len(game_rows) != 16):
            raise AssertionError(("invalid cap/terminal boundary", game_id, len(game_rows)))
        seeds = {int(r["seed"]) for r in game_rows}
        if seeds != {expected_seeds[game_id]}:
            raise AssertionError(("seed mismatch", game_id, seeds))
        for row in game_rows:
            is_macondo = row.get("agent_id") == "macondo-simming"
            if not is_macondo:
                rack_leaks += int("acting_rack_before" in row)
                continue
            if "acting_rack_before" not in row:
                raise AssertionError(("missing Macondo rack", row["seed"], row["turn_index"]))
            player = int(row["player"])
            board = replay.board_from_rows(row["board_before"])
            after = replay.board_from_rows(row["board_after"])
            rack = replay.rack_from_tokens(row["acting_rack_before"])
            before_sizes, after_sizes = row["rack_sizes_before"], row["rack_sizes_after"]
            bag_before, bag_after = int(row["bag_count_before"]), int(row["bag_count_after"])
            if (len(rack) != int(before_sizes[player])
                    or board.tile_count() + sum(before_sizes) + bag_before != 100
                    or after.tile_count() + sum(after_sizes) + bag_after != 100):
                raise AssertionError(("tile/rack conservation", row["seed"], row["turn_index"]))
            kind = row.get("move_kind")
            if kind == "exchange":
                notation = row.get("move_notation", "")
                exchanged = notation.split(" ", 1)[1] if " " in notation else ""
                if (not exchanged or Counter(c.upper() for c in exchanged) - Counter(t.token().upper() for t in rack)
                        or bag_before < 7 or bag_before != bag_after
                        or board.tile_count() != after.tile_count() or int(row["move_score"]) != 0):
                    raise AssertionError(("invalid exchange", row["seed"], row["turn_index"]))
                exchanges += 1
                continue
            if kind == "pass":
                if (int(row["move_score"]) != 0 or board.tile_count() != after.tile_count()
                        or bag_before != bag_after or before_sizes != after_sizes):
                    raise AssertionError(("invalid pass", row["seed"], row["turn_index"]))
                passes += 1
                continue
            if kind != "play":
                raise AssertionError(("unknown action", kind, row["seed"], row["turn_index"]))
            delta = frozenset((r, c, after.grid[r][c].letter, after.grid[r][c].is_blank)
                              for r in range(15) for c in range(15)
                              if board.grid[r][c] is None and after.grid[r][c] is not None)
            legal = generate_plays(board, rack, lex)
            matches = [m for m in legal if replay.placement_id(m) == delta]
            if len(matches) != 1:
                raise AssertionError(("played action not uniquely legal", row["seed"], row["turn_index"], len(matches)))
            actual = matches[0]
            if int(row["move_score"]) != actual.score:
                if not (row.get("game_over") and row.get("end_reason") == "playout"
                        and int(row["move_score"]) >= actual.score):
                    raise AssertionError(("score mismatch", row["seed"], row["turn_index"]))
                settlement_rows += 1
            placed = len(actual.placements)
            expected_draw = int(after_sizes[player]) - (int(before_sizes[player]) - placed)
            if expected_draw < 0 or bag_before - bag_after != expected_draw:
                raise AssertionError(("draw transition", row["seed"], row["turn_index"]))
            chosen_key = replay.placement_id(actual)
            chosen = next(i for i, m in enumerate(legal) if replay.placement_id(m) == chosen_key)
            scores = np.asarray([m.score for m in legal], dtype=float)
            equities = np.asarray([equity(board, rack, m, lexicon_name=lex.name) for m in legal], dtype=float)
            leaves = np.asarray([leave_value(remaining_letters(rack, m.placements), lexicon_name=lex.name)
                                 for m in legal], dtype=float)
            if not np.allclose(equities, scores + leaves, rtol=0, atol=1e-9):
                raise AssertionError(("KLv2 leave identity", row["seed"], row["turn_index"]))
            replayed += 1
            if bag_before >= 10:
                scored.append({"game_index": game_id, "seed": expected_seeds[game_id],
                               "turn_index": int(row["turn_index"]), "scores": scores,
                               "leaves": leaves, "equities": equities, "chosen": chosen,
                               "legal_count": len(legal)})
                eligible_by_game[game_id] += 1
    if rack_leaks:
        raise AssertionError(("search rack leak", rack_leaks))
    return scored, {"games": len(by_game), "turn_rows": len(raw), "replayed_legal_plays": replayed,
                    "eligible_high_bag_plays": len(scored), "eligible_games": len(eligible_by_game),
                    "exchanges": exchanges, "passes": passes, "playout_settlement_rows": settlement_rows,
                    "search_rack_leaks": rack_leaks, "active_lexicon": lex.name,
                    "klv2_active": True, "seed_by_game": [expected_seeds[i] for i in range(60)]}


def per_game_loglik(rows: list[dict], gamma: float | None) -> dict[int, float]:
    by: dict[int, list[float]] = defaultdict(list)
    for row in rows:
        utilities = row["equities"] if gamma is None else row["scores"] + gamma * row["leaves"]
        by[row["game_index"]].append(logp(utilities, row["chosen"]))
    return {game: float(np.mean(values)) for game, values in by.items()}


def equal_game_mean(values: dict[int, float]) -> float:
    return float(np.mean(list(values.values()))) if values else float("nan")


def bootstrap(values: dict[int, float]) -> list[float]:
    x = np.asarray(list(values.values()), dtype=float)
    rng = np.random.default_rng(64050001)
    draws = rng.integers(0, len(x), size=(20_000, len(x)))
    samples = x[draws].mean(axis=1)
    return [float(np.quantile(samples, 0.025)), float(np.quantile(samples, 0.975))]


def main() -> None:
    started = time.perf_counter()
    if OUTPUT.exists():
        raise SystemExit("refusing to overwrite M640 development analysis")
    analysis_freeze = json.loads(ANALYSIS_FREEZE.read_text(encoding="utf-8"))
    if analysis_freeze.get("status") != "FROZEN_PRE_SCORE":
        raise SystemExit("M640 analysis freeze is missing or invalid")
    for item in analysis_freeze["frozen_files"]:
        path = Path(item["path"])
        if not path.is_absolute():
            path = ROOT / path
        if sha(path) != item["sha256"] or path.stat().st_size != item["bytes"]:
            raise SystemExit(f"M640 analysis input hash mismatch: {item['path']}")
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if manifest.get("status") != "COMPLETE" or manifest.get("freeze_sha256") != sha(FREEZE):
        raise SystemExit("M640 collection/freeze manifest gate failed")
    for name, path in (("panel", PANEL), ("turns", TURNS)):
        record = manifest.get(name, {})
        if record.get("sha256") != sha(path) or record.get("bytes") != path.stat().st_size:
            raise SystemExit(("manifest artifact mismatch", name))
    panel = json.loads(PANEL.read_text(encoding="utf-8"))
    games = panel.get("games", [])
    seeds = list(range(20270983, 20271043))
    if (len(games) != 60 or [int(g["seed"]) for g in games] != seeds
            or [int(g["game_index"]) for g in games] != list(range(60))
            or any(g.get("truncated") and int(g.get("turns_observed") or 0) != 16 for g in games)):
        raise AssertionError("panel seed/game/truncation coverage mismatch")
    rows, integrity = extract_rows(seeds)
    train = [r for r in rows if r["game_index"] < 30]
    valid = [r for r in rows if r["game_index"] >= 30]
    train_groups = len({r["game_index"] for r in train})
    if train_groups < 20 or len(train) < 150:
        out = {"experiment_id": "M-640", "stage": "development", "status": "INFEASIBLE_TRAINING_SUPPORT",
               "training_game_groups": train_groups, "training_eligible_plays": len(train),
               "integrity": integrity, "freeze_sha256": sha(FREEZE), "panel_sha256": sha(PANEL),
               "turns_sha256": sha(TURNS), "manifest_sha256": sha(MANIFEST),
               "elapsed_seconds": time.perf_counter() - started}
        OUTPUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"status": out["status"], "training_game_groups": train_groups,
                          "training_eligible_plays": len(train)}, indent=2))
        return
    training_scores = {gamma: equal_game_mean(per_game_loglik(train, gamma)) for gamma in GAMMAS}
    fit = []
    for gamma in GAMMAS:
        per = per_game_loglik(train, gamma)
        fit.append({"gamma": gamma, "equal_game_mean_loglik": equal_game_mean(per),
                    "training_games": len(per), "training_plays": sum(len([r for r in train if r["game_index"] == g]) for g in per)})
    selected = max(GAMMAS, key=lambda gamma: (training_scores[gamma], -abs(gamma - 1), -gamma))
    valid_candidate = per_game_loglik(valid, selected)
    valid_base = per_game_loglik(valid, 1.0)
    game_deltas = {g: valid_candidate[g] - valid_base[g] for g in valid_candidate.keys() & valid_base.keys()}
    mean = equal_game_mean(game_deltas) if game_deltas else None
    ci = bootstrap(game_deltas) if game_deltas else None
    support = len(game_deltas) >= 20 and len(valid) >= 150
    advances = support and selected != 1.0 and mean is not None and ci is not None and mean >= 0.02 and ci[0] > 0
    status = "PASS_VALIDATION_ADVANCE" if advances else (
        "EVIDENCE_AGAINST_LEAVE_MODEL" if support and ci is not None and ci[1] <= 0 else "INCONCLUSIVE_OR_INFEASIBLE")
    out = {"experiment_id": "M-640", "stage": "development", "status": status,
           "interpretation": "held-out action prediction only; no rack-inference or strength claim",
           "seed_range": seeds, "training_seeds": seeds[:30], "validation_seeds": seeds[30:],
           "selected_gamma": selected, "fitting_grid": fit,
           "validation": {"eligible_plays": len(valid), "game_groups": len(game_deltas),
                          "mean_nats_per_play_equal_game": mean, "bootstrap_95_ci": ci,
                          "support_gate_pass": support,
                          "mean_gate_pass": bool(support and mean is not None and mean >= 0.02),
                          "lower_bound_gate_pass": bool(support and ci is not None and ci[0] > 0),
                          "gamma_changed": selected != 1.0},
           "integrity": integrity, "freeze_sha256": sha(FREEZE),
           "panel_sha256": sha(PANEL), "turns_sha256": sha(TURNS),
           "manifest_sha256": sha(MANIFEST), "elapsed_seconds": time.perf_counter() - started}
    OUTPUT.write_text(json.dumps(out, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({"status": status, "selected_gamma": selected, "validation": out["validation"]}, indent=2))


if __name__ == "__main__":
    main()
