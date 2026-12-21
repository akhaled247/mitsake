"""Analyze M1253 only after its outcome-excluding audit has passed."""
from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
BOOTSTRAP_SEED = 125303021
RESAMPLES = 20_000


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def interval(values: list[float], rng: random.Random) -> list[float]:
    n = len(values)
    samples = sorted(sum(values[rng.randrange(n)] for _ in range(n)) / n
                     for _ in range(RESAMPLES))
    def percentile(q: float) -> float:
        pos = (RESAMPLES - 1) * q
        lower = int(pos)
        upper = min(lower + 1, RESAMPLES - 1)
        weight = pos - lower
        return samples[lower] * (1 - weight) + samples[upper] * weight
    return [percentile(0.025), percentile(0.975)]


def main() -> int:
    audit_path = EXP / "M1253_view_generation_audit.json"
    panel_path = EXP / "M1253_panel.json"
    progress_path = EXP / "M1253_progress.jsonl"
    turns_path = EXP / "M1253_turns.jsonl"
    audit = json.loads(audit_path.read_text(encoding="utf-8-sig"))
    if audit.get("stage") != "integrity_pass" or audit.get("outcome_fields_excluded") is not True:
        raise SystemExit("M1253 integrity audit did not pass; refusing outcome analysis")
    expected = audit.get("input_sha256", {})
    paths = (panel_path, progress_path, turns_path)
    if any(expected.get(p.name) != sha(p) for p in paths):
        raise SystemExit("M1253 audit input hashes do not match; refusing analysis")
    panel = json.loads(panel_path.read_text(encoding="utf-8-sig"))
    detail = sorted(panel["games_detail"], key=lambda row: row["index"])
    if len(detail) != 80:
        raise SystemExit("M1253 panel must contain exactly 80 games")
    timing: dict[int, dict[str, float]] = {}
    decision_counts: dict[int, dict[str, int]] = {}
    with turns_path.open(encoding="utf-8-sig") as stream:
        for line in stream:
            event = json.loads(line)
            if event.get("event_type") != "completed_decision":
                continue
            game_index = int(event["game_index"])
            actor = str(event["agent_id"])
            if actor not in ("search", "macondo-zig-auto"):
                raise SystemExit(f"unexpected M1253 timed actor: {actor}")
            timing.setdefault(game_index, {"search": 0.0, "macondo-zig-auto": 0.0})
            decision_counts.setdefault(game_index, {"search": 0, "macondo-zig-auto": 0})
            timing[game_index][actor] += float(event["decision_elapsed_ms"])
            decision_counts[game_index][actor] += 1
    if set(timing) != set(range(80)):
        raise SystemExit("M1253 turn telemetry does not cover all 80 games")
    per_game = []
    for row in detail:
        index = int(row["index"])
        if decision_counts[index]["search"] != int(row["search_decisions"]):
            raise SystemExit(f"M1253 SearchAgent decision count mismatch in game {index}")
        if decision_counts[index]["macondo-zig-auto"] <= 0:
            raise SystemExit(f"M1253 Macondo decision telemetry missing in game {index}")
        spread = float(row["spread_search"])
        per_game.append({
            "index": index, "seed": int(row["seed"]),
            "spread": spread,
            "outcome": 1.0 if spread > 0 else 0.5 if spread == 0 else 0.0,
            "search_ms": timing[index]["search"],
            "macondo_ms": timing[index]["macondo-zig-auto"],
        })
    clusters = []
    for i in range(0, 80, 2):
        a, b = per_game[i:i + 2]
        if a["seed"] != b["seed"] or a["index"] % 2 or b["index"] != a["index"] + 1:
            raise SystemExit("invalid adjacent seat-swapped cluster after audit")
        clusters.append({
            "seed": a["seed"], "match_points": (a["outcome"] + b["outcome"]) / 2,
            "spread": (a["spread"] + b["spread"]) / 2,
            "search_ms": a["search_ms"] + b["search_ms"],
            "macondo_ms": a["macondo_ms"] + b["macondo_ms"],
        })
    mp = [x["match_points"] for x in clusters]
    spreads = [x["spread"] for x in clusters]
    n_search_wins = sum(x["outcome"] == 1 for x in per_game)
    n_draws = sum(x["outcome"] == 0.5 for x in per_game)
    n_losses = sum(x["outcome"] == 0 for x in per_game)
    mean_mp = sum(mp) / len(mp)
    mean_spread = sum(spreads) / len(spreads)
    search_time = sum(x["search_ms"] for x in per_game) / len(per_game)
    macondo_time = sum(x["macondo_ms"] for x in per_game) / len(per_game)
    mp_ci = interval(mp, random.Random(BOOTSTRAP_SEED))
    spread_ci = interval(spreads, random.Random(BOOTSTRAP_SEED + 1))
    result = {
        "experiment": "M1253", "stage": "analyzed_after_integrity_pass",
        "audit_sha256": sha(audit_path), "panel_sha256": sha(panel_path),
        "progress_sha256": sha(progress_path), "turns_sha256": sha(turns_path),
        "clusters": len(clusters), "games": len(per_game),
        "search_wdl": {"wins": n_search_wins, "draws": n_draws, "losses": n_losses},
        "match_point_rate": mean_mp, "match_point_rate_ci95": mp_ci,
        "mean_spread": mean_spread, "mean_spread_ci95": spread_ci,
        "mean_game_total_search_thinking_ms": search_time,
        "mean_game_total_macondo_thinking_ms": macondo_time,
        "search_to_macondo_thinking_time_ratio": search_time / macondo_time,
        "primary_gate_lower_ci_gt_0_5": mp_ci[0] > 0.5,
        "bootstrap_seed": BOOTSTRAP_SEED, "bootstrap_resamples": RESAMPLES,
    }
    out = EXP / "M1253_summary.json"
    with out.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write("\n")
    print(json.dumps({k: v for k, v in result.items() if k not in
                      ("search_wdl", "match_point_rate", "mean_spread")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
