"""Score M641's fixed-gamma independent replication block once."""
from __future__ import annotations

import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
sys.path.insert(0, str(ENGINE))
sys.path.insert(0, str(ENGINE / "scripts"))
import m640_score_v2 as base
from scrabble_engine.evaluate import equity, leave_value, remaining_letters
from scrabble_engine.klv2_reader import lexicon_uses_klv2
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays

EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
FREEZE = EXP / "M-641_replication_freeze.json"
MANIFEST = EXP / "M-641_replication_collection_manifest.json"
PANEL = EXP / "bench-external/M-641_replication_20271063_80games.json"
TURNS = EXP / "bench-external/M-641_replication_20271063_80games_turns.jsonl"
OUTPUT = EXP / "M-641_replication_analysis.json"


def extract_rows(seeds: list[int]) -> tuple[list[dict], dict]:
    raw = [json.loads(line) for line in TURNS.read_text(encoding="utf-8").splitlines() if line.strip()]
    by_game: dict[int, list[dict]] = defaultdict(list)
    for row in raw:
        by_game[int(row["game_index"])].append(row)
    n = len(seeds)
    if sorted(by_game) != list(range(n)):
        raise AssertionError(("game ids", sorted(by_game)))
    lex = get_cached_lexicon(str(default_lexicon_path()))
    if lex.name.lower() != "nwl23" or not lexicon_uses_klv2(lex.name):
        raise AssertionError(("NWL23 KLv2 not active", lex.name))
    scored: list[dict] = []
    groups: Counter[int] = Counter()
    replayed = exchanges = passes = settlements = rack_leaks = 0
    for game_id, game_rows in by_game.items():
        game_rows.sort(key=lambda r: int(r["turn_index"]))
        if [int(r["turn_index"]) for r in game_rows] != list(range(len(game_rows))):
            raise AssertionError(("turn gap", game_id))
        if len(game_rows) > 16 or (not game_rows[-1].get("game_over") and len(game_rows) != 16):
            raise AssertionError(("invalid cap/terminal boundary", game_id, len(game_rows)))
        game_seeds = {int(r["seed"]) for r in game_rows}
        if game_seeds != {seeds[game_id]}:
            raise AssertionError(("seed mismatch", game_id, game_seeds))
        for row in game_rows:
            if row.get("agent_id") != "macondo-simming":
                rack_leaks += int("acting_rack_before" in row)
                continue
            if "acting_rack_before" not in row:
                raise AssertionError(("missing Macondo rack", row["seed"], row["turn_index"]))
            player = int(row["player"])
            board = base.replay.board_from_rows(row["board_before"])
            after = base.replay.board_from_rows(row["board_after"])
            rack = base.replay.rack_from_tokens(row["acting_rack_before"])
            sizes0, sizes1 = row["rack_sizes_before"], row["rack_sizes_after"]
            bag0, bag1 = int(row["bag_count_before"]), int(row["bag_count_after"])
            if (len(rack) != int(sizes0[player]) or board.tile_count() + sum(sizes0) + bag0 != 100
                    or after.tile_count() + sum(sizes1) + bag1 != 100):
                raise AssertionError(("tile/rack conservation", row["seed"], row["turn_index"]))
            kind = row.get("move_kind")
            if kind == "exchange":
                notation = row.get("move_notation", "")
                exchanged = notation.split(" ", 1)[1] if " " in notation else ""
                if (not exchanged or Counter(c.upper() for c in exchanged) - Counter(t.token().upper() for t in rack)
                        or bag0 < 7 or bag0 != bag1 or board.tile_count() != after.tile_count()
                        or int(row["move_score"]) != 0):
                    raise AssertionError(("invalid exchange", row["seed"], row["turn_index"]))
                exchanges += 1
                continue
            if kind == "pass":
                if (int(row["move_score"]) != 0 or board.tile_count() != after.tile_count()
                        or bag0 != bag1 or sizes0 != sizes1):
                    raise AssertionError(("invalid pass", row["seed"], row["turn_index"]))
                passes += 1
                continue
            if kind != "play":
                raise AssertionError(("unknown action", kind, row["seed"], row["turn_index"]))
            delta = frozenset((r, c, after.grid[r][c].letter, after.grid[r][c].is_blank)
                              for r in range(15) for c in range(15)
                              if board.grid[r][c] is None and after.grid[r][c] is not None)
            legal = generate_plays(board, rack, lex)
            matches = [m for m in legal if base.replay.placement_id(m) == delta]
            if len(matches) != 1:
                raise AssertionError(("action not uniquely legal", row["seed"], row["turn_index"], len(matches)))
            actual = matches[0]
            if int(row["move_score"]) != actual.score:
                if not (row.get("game_over") and row.get("end_reason") == "playout"
                        and int(row["move_score"]) >= actual.score):
                    raise AssertionError(("score mismatch", row["seed"], row["turn_index"]))
                settlements += 1
            placed = len(actual.placements)
            draw = int(sizes1[player]) - (int(sizes0[player]) - placed)
            if draw < 0 or bag0 - bag1 != draw:
                raise AssertionError(("draw transition", row["seed"], row["turn_index"]))
            scores = np.asarray([m.score for m in legal], dtype=float)
            equities = np.asarray([equity(board, rack, m, lexicon_name=lex.name) for m in legal], dtype=float)
            leaves = np.asarray([leave_value(remaining_letters(rack, m.placements), lexicon_name=lex.name)
                                 for m in legal], dtype=float)
            if not np.allclose(equities, scores + leaves, rtol=0, atol=1e-9):
                raise AssertionError(("KLv2 leave identity", row["seed"], row["turn_index"]))
            replayed += 1
            if bag0 >= 10:
                chosen_key = base.replay.placement_id(actual)
                chosen = next(i for i, m in enumerate(legal) if base.replay.placement_id(m) == chosen_key)
                scored.append({"game_index": game_id, "scores": scores, "leaves": leaves,
                               "equities": equities, "chosen": chosen})
                groups[game_id] += 1
    if rack_leaks:
        raise AssertionError(("search-rack leak", rack_leaks))
    return scored, {"games": n, "turn_rows": len(raw), "replayed_legal_plays": replayed,
                    "eligible_high_bag_plays": len(scored), "eligible_games": len(groups),
                    "exchanges": exchanges, "passes": passes, "playout_settlements": settlements,
                    "search_rack_leaks": rack_leaks, "klv2_active": True}


def main() -> None:
    started = time.perf_counter()
    if OUTPUT.exists():
        raise SystemExit("refusing to overwrite M641 replication analysis")
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    if freeze.get("status") != "FROZEN_PRE_COLLECTION":
        raise SystemExit("replication freeze missing/invalid")
    for item in freeze["frozen_files"]:
        p = Path(item["path"])
        if not p.is_absolute():
            p = ROOT / p
        if base.sha(p) != item["sha256"] or p.stat().st_size != item["bytes"]:
            raise SystemExit(("frozen input mismatch", item["path"]))
    gamma = float(freeze["selected_gamma"])
    if gamma != 1.25:
        raise AssertionError("replication coefficient differs from preregistration")
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if manifest.get("status") != "COMPLETE" or manifest.get("freeze_sha256") != base.sha(FREEZE):
        raise SystemExit("replication manifest/freeze gate failed")
    for label, path in (("panel", PANEL), ("turns", TURNS)):
        rec = manifest.get(label, {})
        if rec.get("sha256") != base.sha(path) or rec.get("bytes") != path.stat().st_size:
            raise AssertionError(("artifact hash mismatch", label))
    seeds = list(range(20271063, 20271143))
    panel = json.loads(PANEL.read_text(encoding="utf-8"))
    games = panel.get("games", [])
    if (len(games) != 80 or [int(g["seed"]) for g in games] != seeds
            or [int(g["game_index"]) for g in games] != list(range(80))
            or any(g.get("truncated") and int(g.get("turns_observed") or 0) != 16 for g in games)):
        raise AssertionError("replication panel coverage mismatch")
    rows, integrity = extract_rows(seeds)
    candidate: dict[int, list[float]] = defaultdict(list)
    baseline: dict[int, list[float]] = defaultdict(list)
    for row in rows:
        candidate[row["game_index"]].append(base.logp(row["scores"] + gamma * row["leaves"], row["chosen"]))
        baseline[row["game_index"]].append(base.logp(row["equities"], row["chosen"]))
    candidate_game = {g: float(np.mean(v)) for g, v in candidate.items()}
    baseline_game = {g: float(np.mean(v)) for g, v in baseline.items()}
    delta = {g: candidate_game[g] - baseline_game[g] for g in candidate_game.keys() & baseline_game.keys()}
    mean = float(np.mean(list(delta.values()))) if delta else None
    vals = np.asarray(list(delta.values()), dtype=float)
    rng = np.random.default_rng(64150001)
    draws = rng.integers(0, len(vals), size=(20_000, len(vals))) if len(vals) else None
    ci = ([float(np.quantile(vals[draws].mean(axis=1), 0.025)),
           float(np.quantile(vals[draws].mean(axis=1), 0.975))] if draws is not None else None)
    support = len(delta) >= 15 and len(rows) >= 100
    passed = support and mean is not None and ci is not None and mean >= 0.02 and ci[0] > 0
    status = "CONFIRMED_PREDICTIVE_GAIN" if passed else (
        "EVIDENCE_AGAINST_LEAVE_MODEL" if support and ci is not None and ci[1] <= 0
        else "INCONCLUSIVE_OR_INFEASIBLE")
    result = {"experiment_id": "M-641", "stage": "replication", "status": status,
              "interpretation": "independent action-prediction replication only; no strategy or strength inference",
              "seed_range": seeds, "frozen_gamma": gamma,
              "M640_reference_analysis_sha256": base.sha(EXP / "M-640_confirmation_analysis.json"),
              "replication": {"eligible_plays": len(rows), "game_groups": len(delta),
                               "mean_nats_per_play_equal_game": mean, "bootstrap_95_ci": ci,
                               "support_gate_pass": support, "mean_gate_pass": bool(support and mean is not None and mean >= 0.02),
                               "lower_bound_gate_pass": bool(support and ci is not None and ci[0] > 0)},
              "integrity": integrity, "freeze_sha256": base.sha(FREEZE),
              "panel_sha256": base.sha(PANEL), "turns_sha256": base.sha(TURNS),
              "manifest_sha256": base.sha(MANIFEST), "elapsed_seconds": time.perf_counter() - started}
    OUTPUT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({"status": status, "frozen_gamma": gamma, "replication": result["replication"]}, indent=2))


if __name__ == "__main__":
    main()
