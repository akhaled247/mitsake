"""M1339: fixed CVaR10 reply-tail selector on leading public roots."""
from __future__ import annotations

import hashlib
import json
import os
import random
import statistics
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M1339_lead_defense_reply_tail.json"
PREREG = EXP / "M1339_lead_defense_reply_tail_preregistration.md"
TURNS = EXP / "M1315_panel_rollout_turns.jsonl"
AUDIT = EXP / "M1315_panel_rollout_audit.json"
SEEDS = tuple(range(20302957, 20302989))
DISCOVERY_N = 64
HOLDOUT_N = 128
BOOTSTRAP_N = 20_000
BOOTSTRAP_SEED = 13390101
RISK_MIX = 0.25
TAIL_ALPHA = 0.10

sys.path.insert(0, str(ROOT))
from scrabble_engine.agents import _rank_search_candidates  # noqa: E402
from scrabble_engine.evaluate import equity  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.m692_public_data import deserialize_view  # noqa: E402
from scrabble_engine.macondo_move import parse_macondo_play_line  # noqa: E402
from scrabble_engine.m683_rollout import physical_assignment  # noqa: E402
from scrabble_engine.moves import generate_plays  # noqa: E402
from scrabble_engine.native_bridge import native_max_play_score_batch  # noqa: E402
from scrabble_engine.tiles import Tile  # noqa: E402


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def move_key(move):
    return (move.kind, tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements)))


def select_roots(lexicon):
    audit = json.loads(AUDIT.read_text(encoding="utf-8-sig"))
    if (audit.get("stage") != "integrity_pass" or audit.get("outcome_fields_excluded") is not True
            or audit.get("integrity_errors")):
        raise RuntimeError("M1315 rollout source did not pass its outcome-blind audit")
    if audit.get("input_sha256", {}).get(TURNS.name) != digest(TURNS):
        raise RuntimeError("M1315 source hash mismatch")
    eligible = defaultdict(list)
    for line in TURNS.open("r", encoding="utf-8-sig"):
        if not line.strip():
            continue
        row = json.loads(line)
        seed = int(row.get("seed", -1))
        if seed not in SEEDS or row.get("event_type") != "completed_decision" or row.get("agent_id") != "search":
            continue
        raw = row.get("public_view_before")
        if not isinstance(raw, dict):
            raise RuntimeError("completed search row lacks a public view")
        rack = raw.get("rack") or []
        scores = raw.get("scores") or []
        player = int(raw.get("player", 0))
        if (len(rack) != 7 or int(raw.get("bag_count", 0)) < 21 or len(scores) != 2
                or int(scores[player]) - int(scores[1 - player]) < 20):
            continue
        view_data = {
            "board": raw["board"], "rack": rack, "unseen": raw["unseen"],
            "opponent_rack_size": raw["opponent_rack_size"], "bag_count": raw["bag_count"],
            "scores": scores, "player": player, "endgame_mode": raw["endgame_mode"],
            "consecutive_zeros": raw["consecutive_zeros"],
        }
        rank = hashlib.sha256(
            f"M1339:{seed}:{row['game_index']}:{row['turn_index']}".encode()
        ).hexdigest()
        eligible[seed].append((rank, row, view_data))
    one_per_seed = [min(items, key=lambda x: x[0]) for seed, items in sorted(eligible.items())]
    one_per_seed.sort(key=lambda x: hashlib.sha256(f"M1339-cluster:{x[1]['seed']}".encode()).hexdigest())
    chosen = one_per_seed[:20]
    if len(chosen) != 20:
        raise RuntimeError(f"M1339 requires 20 eligible seed clusters, found {len(chosen)}")
    return chosen, sum(len(items) for items in eligible.values()), len(eligible)


def rack_samples(view, namespace: str, count: int):
    racks = []
    for i in range(count):
        seed = int.from_bytes(hashlib.sha256(f"{namespace}:{i}".encode()).digest()[:8], "big")
        tokens, _ = physical_assignment(view.unseen, view.opponent_rack_size, seed)
        racks.append(tuple(Tile("?", True) if t == "?" else Tile(t.upper(), t.islower()) for t in tokens))
    return racks


def lower_cvar(values: list[float], alpha: float = TAIL_ALPHA) -> float:
    ordered = sorted(float(v) for v in values)
    n = max(1, int(len(ordered) * alpha))
    return statistics.fmean(ordered[:n])


def reply_utilities(view, move, racks):
    board_after = view.board.copy()
    for placement in move.placements:
        board_after.place(
            placement.row, placement.col,
            Tile(placement.letter, placement.is_blank),
        )
    summaries = native_max_play_score_batch(board_after, racks, view.lexicon)
    base = equity(view.board, view.rack, move, lexicon_name=view.lexicon.name)
    return [base - float(summary.max_score) for summary in summaries]


def bootstrap_ci(values: list[float]) -> list[float]:
    rng = random.Random(BOOTSTRAP_SEED)
    n = len(values)
    draws = sorted(statistics.fmean(values[rng.randrange(n)] for _ in range(n)) for _ in range(BOOTSTRAP_N))
    return [draws[int(0.025 * BOOTSTRAP_N)], draws[int(0.975 * BOOTSTRAP_N) - 1]]


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"refusing output overwrite: {OUT}")
    if not PREREG.is_file():
        raise RuntimeError("M1339 preregistration missing")
    os.environ["SCRABBLE_ENGINE"] = "rust"
    lexicon_path = default_lexicon_path()
    lexicon = get_cached_lexicon(lexicon_path)
    chosen, eligible_rows, eligible_clusters = select_roots(lexicon)
    records = []
    for selection_rank, source, view_data in chosen:
        view = deserialize_view(view_data, lexicon)
        current = parse_macondo_play_line(view.board, source["move_notation"], lexicon)
        ranked = _rank_search_candidates(
            generate_plays(view.board, view.rack, lexicon),
            view, candidates=6, candidate_pool="equity",
        )
        if not ranked:
            raise RuntimeError("eligible lead root has no static legal play")
        score_floor = ranked[0].score
        support = [m for m in ranked if m.score >= score_floor]
        if all(move_key(m) != move_key(current) for m in support):
            if current.score < score_floor:
                raise RuntimeError("recorded current action violates frozen score guard")
            support.append(current)
        unique = {move_key(m): m for m in support}
        support = list(unique.values())
        discovery = rack_samples(view, f"M1339-discovery:{source['seed']}:{source['game_index']}:{source['turn_index']}", DISCOVERY_N)
        discovery_values = {move_key(m): reply_utilities(view, m, discovery) for m in support}
        control_key = move_key(current)
        if control_key not in discovery_values:
            raise RuntimeError("recorded action missing from candidate support")
        risks = {
            key: (1.0 - RISK_MIX) * statistics.fmean(vals) + RISK_MIX * lower_cvar(vals)
            for key, vals in discovery_values.items()
        }
        candidate_key = max(risks, key=risks.get)
        candidate = unique[candidate_key]
        holdout = rack_samples(view, f"M1339-holdout:{source['seed']}:{source['game_index']}:{source['turn_index']}", HOLDOUT_N)
        control_values = reply_utilities(view, current, holdout)
        candidate_values = reply_utilities(view, candidate, holdout)
        control_base = equity(view.board, view.rack, current, lexicon_name=view.lexicon.name)
        candidate_base = equity(view.board, view.rack, candidate, lexicon_name=view.lexicon.name)
        records.append({
            "seed_cluster": int(source["seed"]),
            "bag_count": int(view.bag_count),
            "lead": int(view.scores[view.player] - view.scores[1 - view.player]),
            "support_size": len(support),
            "changed": candidate_key != control_key,
            "control_mean": statistics.fmean(control_values),
            "candidate_mean": statistics.fmean(candidate_values),
            "mean_delta": statistics.fmean(c - b for c, b in zip(candidate_values, control_values, strict=True)),
            "control_cvar10": lower_cvar(control_values),
            "candidate_cvar10": lower_cvar(candidate_values),
            "cvar10_delta": lower_cvar([c - b for c, b in zip(candidate_values, control_values, strict=True)]),
            "control_reply50_rate": sum(v <= control_base - 50.0 for v in control_values) / HOLDOUT_N,
            "candidate_reply50_rate": sum(v <= candidate_base - 50.0 for v in candidate_values) / HOLDOUT_N,
        })
    mean_deltas = [r["mean_delta"] for r in records]
    tail_deltas = [r["candidate_cvar10"] - r["control_cvar10"] for r in records]
    changed = sum(bool(r["changed"]) for r in records)
    mean_ci, tail_ci = bootstrap_ci(mean_deltas), bootstrap_ci(tail_deltas)
    tail_mean = statistics.fmean(tail_deltas)
    mean_mean = statistics.fmean(mean_deltas)
    passed = changed >= 4 and tail_mean > 0 and tail_ci[0] > 0 and mean_ci[0] > -1.0
    import scrabble_native

    result = {
        "experiment": "M1339",
        "source_freeze": {
            "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                check=True, capture_output=True, text=True).stdout.strip(),
            "files_sha256": {p.relative_to(REPO).as_posix(): digest(p) for p in (
                Path(__file__).resolve(), PREREG, TURNS, AUDIT,
                ROOT / "scrabble_engine/agents.py", ROOT / "scrabble_engine/evaluate.py",
                ROOT / "scrabble_engine/native_bridge.py", ROOT / "scrabble_engine/m683_rollout.py",
                ROOT / "scrabble_native/src/search.rs", ROOT / "scrabble_native/src/movegen.rs",
                ROOT / "scrabble_native/src/lib.rs", lexicon_path,
                Path(scrabble_native.__file__).resolve(),
            )},
            "klv2_loaded": __import__("scrabble_engine.klv2_reader", fromlist=["lexicon_uses_klv2"]).lexicon_uses_klv2(lexicon.name),
        },
        "roots": len(records), "eligible_source_rows": eligible_rows,
        "eligible_seed_clusters": eligible_clusters,
        "discovery_racks_per_root": DISCOVERY_N, "holdout_racks_per_root": HOLDOUT_N,
        "changed_actions": changed,
        "mean_utility_delta": mean_mean, "mean_utility_delta_cluster_bootstrap_95": mean_ci,
        "cvar10_delta": tail_mean, "cvar10_delta_cluster_bootstrap_95": tail_ci,
        "control_reply50_rate": statistics.fmean(r["control_reply50_rate"] for r in records),
        "candidate_reply50_rate": statistics.fmean(r["candidate_reply50_rate"] for r in records),
        "gate_passed": passed, "strength_inference": False,
        "records": records,
    }
    OUT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "records"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
