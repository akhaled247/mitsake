"""Audit both M1271 arms, then analyze paired W/D/L, spread, and game clocks."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
sys.path.insert(0, str(ROOT / "scripts"))
import m1271_audit_arm as arm_audit
import m1271_freeze

BASE_SEED = 20302787
CLUSTERS = 40
GAMES = CLUSTERS * 2
BOOTSTRAP_SEED = 127103021
RESAMPLES = 20_000


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def interval(values: list[float], seed: int) -> list[float]:
    rng = random.Random(seed)
    n = len(values)
    draws = sorted(statistics.mean(values[rng.randrange(n)] for _ in range(n))
                   for _ in range(RESAMPLES))
    return [draws[499], draws[19_499]]


def read_audited_arm(arm: str) -> tuple[dict, list[dict], list[dict]]:
    arm_audit.run("panel", arm, BASE_SEED, CLUSTERS)
    name = f"M1271_panel_{arm}"
    audit_path = EXP / f"{name}_audit.json"
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    if audit.get("stage") != "integrity_pass" or audit.get("outcome_fields_excluded") is not True:
        raise SystemExit(f"{arm} arm integrity failure; outcome analysis forbidden")
    panel_path = EXP / f"{name}_panel.json"
    progress_path = EXP / f"{name}_progress.jsonl"
    turns_path = EXP / f"{name}_turns.jsonl"
    expected = {panel_path.name, progress_path.name, turns_path.name}
    if set(audit.get("input_sha256", {})) != expected:
        raise SystemExit(f"{arm} audit input list mismatch")
    for path in (panel_path, progress_path, turns_path):
        if audit["input_sha256"].get(path.name) != sha(path):
            raise SystemExit(f"{arm} audited input changed: {path.name}")
    panel = json.loads(panel_path.read_text(encoding="utf-8-sig"))
    turns = [json.loads(line) for line in turns_path.read_text(encoding="utf-8-sig").splitlines() if line]
    detail = sorted(panel["games_detail"], key=lambda row: row["index"])
    elapsed: dict[int, dict[str, float]] = {}
    for event in turns:
        if event.get("event_type") != "completed_decision":
            raise SystemExit(f"unexpected turn row in {arm}")
        i, actor = int(event["game_index"]), str(event["agent_id"])
        key = "search" if actor == "search" else "macondo" if actor == "macondo-zig-auto" else None
        if key is None:
            raise SystemExit(f"unknown actor in {arm}: {actor}")
        elapsed.setdefault(i, {"search": 0.0, "macondo": 0.0})
        elapsed[i][key] += float(event["decision_elapsed_ms"])
    games = []
    for row in detail:
        i = int(row["index"])
        if i not in elapsed or min(elapsed[i].values()) <= 0:
            raise SystemExit(f"missing game-total timing in {arm} game {i}")
        spread = float(row["spread_search"])
        games.append({"index": i, "seed": int(row["seed"]), "spread": spread,
                      "mp": 1.0 if spread > 0 else 0.5 if spread == 0 else 0.0,
                      **elapsed[i]})
    return panel, games, turns


def cluster(games: list[dict]) -> list[dict]:
    result = []
    for i in range(0, GAMES, 2):
        first, second = games[i:i + 2]
        if (first["index"] != i or second["index"] != i + 1
                or first["seed"] != second["seed"] or first["seed"] != BASE_SEED + i // 2):
            raise SystemExit("invalid M1271 seat-swap pair")
        result.append({"seed": first["seed"],
                       "mp": (first["mp"] + second["mp"]) / 2,
                       "spread": (first["spread"] + second["spread"]) / 2,
                       "search_ms": first["search"] + second["search"],
                       "macondo_ms": first["macondo"] + second["macondo"]})
    return result


def consume_seed_row() -> None:
    path = REPO / "docs" / "plan" / "benchmark-seeds.md"
    text = path.read_text(encoding="utf-8-sig")
    old = "| 20302787 | 40 | 20302826 | INVOKED_RETIRED |"
    if text.count(old) != 1:
        raise SystemExit("M1271 invoked seed row not uniquely found; results preserved, row not consumed")
    path.write_text(text.replace(old, "| 20302787 | 40 | 20302826 | CONSUMED |", 1), encoding="utf-8")


def main() -> int:
    for name in ("M1271_summary.json", "M1271_results.md"):
        if (EXP / name).exists():
            raise SystemExit(f"refusing to overwrite {EXP / name}")
    m1271_freeze.verify()
    # Both independent audits must pass before any score or outcome is loaded.
    control_panel, control_games, control_turns = read_audited_arm("raw")
    guarded_panel, guarded_games, guarded_turns = read_audited_arm("guarded")
    for index in range(GAMES):
        left = [event for event in control_turns if event["game_index"] == index]
        right = [event for event in guarded_turns if event["game_index"] == index]
        if not left or not right:
            raise SystemExit(f"cross-arm turn telemetry missing at game {index}")
        keys = ("initial_search_rack_fingerprint", "initial_opponent_rack_fingerprint",
                "initial_remaining_bag_fingerprint")
        if tuple(left[0].get(k) for k in keys) != tuple(right[0].get(k) for k in keys):
            raise SystemExit(f"cross-arm initial deal mismatch at game {index}")
    raw, guarded = cluster(control_games), cluster(guarded_games)
    if [r["seed"] for r in raw] != [r["seed"] for r in guarded]:
        raise SystemExit("M1271 arms do not share paired seeds")
    delta_mp = [b["mp"] - a["mp"] for a, b in zip(raw, guarded, strict=True)]
    delta_spread = [b["spread"] - a["spread"] for a, b in zip(raw, guarded, strict=True)]
    def wdl(games: list[dict]) -> dict:
        return {"wins": sum(g["mp"] == 1 for g in games),
                "draws": sum(g["mp"] == 0.5 for g in games),
                "losses": sum(g["mp"] == 0 for g in games)}
    raw_search_ms = sum(g["search_ms"] for g in raw) / GAMES
    guarded_search_ms = sum(g["search_ms"] for g in guarded) / GAMES
    macondo_ms = (sum(g["macondo_ms"] for g in raw) + sum(g["macondo_ms"] for g in guarded)) / (2 * GAMES)
    mp_ci = interval(delta_mp, BOOTSTRAP_SEED)
    spread_ci = interval(delta_spread, BOOTSTRAP_SEED + 1)
    result = {
        "experiment": "M1271", "stage": "analyzed_after_both_integrity_passes",
        "seed_base": BASE_SEED, "seed_clusters": CLUSTERS, "games_per_arm": GAMES,
        "control_guard_enabled": False, "guarded_guard_enabled": True,
        "control_audit_sha256": sha(EXP / "M1271_panel_raw_audit.json"),
        "guarded_audit_sha256": sha(EXP / "M1271_panel_guarded_audit.json"),
        "control_wdl": wdl(control_games), "guarded_wdl": wdl(guarded_games),
        "control_match_points": statistics.mean(g["mp"] for g in raw),
        "guarded_match_points": statistics.mean(g["mp"] for g in guarded),
        "paired_match_point_delta_guarded_minus_raw": statistics.mean(delta_mp),
        "paired_match_point_delta_ci95": mp_ci,
        "control_mean_spread": statistics.mean(g["spread"] for g in raw),
        "guarded_mean_spread": statistics.mean(g["spread"] for g in guarded),
        "paired_spread_delta_guarded_minus_raw": statistics.mean(delta_spread),
        "paired_spread_delta_ci95": spread_ci,
        "mean_game_total_search_ms_raw": raw_search_ms,
        "mean_game_total_search_ms_guarded": guarded_search_ms,
        "mean_game_total_macondo_ms": macondo_ms,
        "guarded_over_raw_search_time_ratio": guarded_search_ms / raw_search_ms,
        "gate_match_point_ci_lower_gt_zero": mp_ci[0] > 0,
        "gate_spread_mean_ge_8_and_ci_lower_gt_zero": statistics.mean(delta_spread) >= 8 and spread_ci[0] > 0,
        "bootstrap_seed": BOOTSTRAP_SEED, "bootstrap_resamples": RESAMPLES,
        "source_freeze_sha256": sha(EXP / "M1271_source_freeze.json"),
        "dependency_freeze_sha256": sha(EXP / "M1271_dependency_freeze.json"),
    }
    (EXP / "M1271_summary.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    md = f"""# M1271 score-guard comparison against Macondo

- Integrity: both 80-game / 40-cluster arms passed independent legal replay and clock audits.
- Pinned setup: Macondo Zig v1.0.8 `go auto` / `macondo-tf`; NWL23/WESPA; four workers/threads; 2,000 ms per decision; shared seeds {BASE_SEED}-{BASE_SEED + CLUSTERS - 1}.
- Raw guard-off W-D-L: {result['control_wdl']['wins']}-{result['control_wdl']['draws']}-{result['control_wdl']['losses']}; match points {result['control_match_points']:.4f}.
- Guarded W-D-L: {result['guarded_wdl']['wins']}-{result['guarded_wdl']['draws']}-{result['guarded_wdl']['losses']}; match points {result['guarded_match_points']:.4f}.
- Primary paired MP delta (guarded minus raw): {result['paired_match_point_delta_guarded_minus_raw']:.4f}, 95% cluster CI [{mp_ci[0]:.4f},{mp_ci[1]:.4f}]. Gate passed: {result['gate_match_point_ci_lower_gt_zero']}.
- Supporting mean spread delta: {result['paired_spread_delta_guarded_minus_raw']:.2f}, 95% cluster CI [{spread_ci[0]:.2f},{spread_ci[1]:.2f}].
- Mean game-total SearchAgent thinking: raw {raw_search_ms:.1f} ms; guarded {guarded_search_ms:.1f} ms. Mean Macondo: {macondo_ms:.1f} ms.

This panel alone does not change champion defaults. Full arm data, audits, freeze, and seed disposition are recorded alongside `M1271_summary.json`.
"""
    (EXP / "M1271_results.md").write_text(md, encoding="utf-8")
    consume_seed_row()
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
