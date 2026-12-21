"""Audit both M1258 arms, then analyze their paired seed clusters."""
from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path

import m1258_view_generation_audit as view_audit
from m1258_freeze import verify as verify_freeze

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
BASE_SEED = 20302747
CLUSTERS = 40
GAMES = 80
BOOTSTRAP_SEED = 125803021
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
    samples = sorted(sum(values[rng.randrange(n)] for _ in range(n)) / n
                     for _ in range(RESAMPLES))
    return [samples[499], samples[19_499]]


def audit_arm(arm: str) -> dict:
    experiment = f"M1258_{arm}"
    paths = [EXP / f"{experiment}_panel.json", EXP / f"{experiment}_progress.jsonl",
             EXP / f"{experiment}_turns.jsonl", EXP / f"{experiment}_audit.json"]
    audit_path = paths[-1]
    if audit_path.exists():
        raise SystemExit(f"refusing to overwrite {audit_path}")
    exit_code = view_audit.run(arm)
    audit = json.loads(audit_path.read_text(encoding="utf-8-sig"))
    if exit_code != 0 or audit.get("stage") != "integrity_pass" or audit.get("outcome_fields_excluded") is not True:
        raise SystemExit(f"{experiment} integrity audit failed; outcome analysis forbidden")
    expected_hashes = audit.get("input_sha256", {})
    if any(expected_hashes.get(path.name) != sha(path) for path in paths[:3]):
        raise SystemExit(f"{experiment} audit input hashes changed")
    return audit


def read_arm(arm: str) -> tuple[dict, list[dict], list[dict], list[dict]]:
    experiment = f"M1258_{arm}"
    paths = [EXP / f"{experiment}_panel.json", EXP / f"{experiment}_progress.jsonl",
             EXP / f"{experiment}_turns.jsonl"]
    panel = json.loads(paths[0].read_text(encoding="utf-8-sig"))
    wanted_trials = 4 if arm == "control" else 64
    if (panel.get("candidates") != 6 or panel.get("trials") != wanted_trials
            or panel.get("search_rollout_depth") != 1
            or panel.get("search_candidate_pool") != "equity"
            or panel.get("search_reply_eval") != "max_score"
            or panel.get("search_rollout_utility") != "legacy"
            or panel.get("search_reject_score_sacrifice_override") is not True
            or panel.get("search_workers") != 4
            or panel.get("search_total_decision_deadline_ms") != 2000.0
            or panel.get("search_decision_deadline_reserve_ms") != 20.0
            or panel.get("search_cooperative_movegen_deadline") is not True
            or panel.get("siu_model") != "macondo-tf"
            or panel.get("siu_threads") != 4
            or panel.get("siu_onnx_threads") != 1
            or panel.get("siu_movetime_ms") != 2000):
        raise SystemExit(f"{experiment} panel settings differ from preregistration")
    progress = [json.loads(line) for line in paths[1].read_text(encoding="utf-8-sig").splitlines() if line]
    turns = [json.loads(line) for line in paths[2].read_text(encoding="utf-8-sig").splitlines() if line]
    detail = sorted(panel["games_detail"], key=lambda row: row["index"])
    timing: dict[int, dict[str, float]] = {}
    counts: dict[int, dict[str, int]] = {}
    for event in turns:
        if event.get("event_type") != "completed_decision":
            continue
        i, actor = int(event["game_index"]), str(event["agent_id"])
        if actor not in ("search", "macondo-zig-auto"):
            raise SystemExit(f"unexpected actor in {experiment}: {actor}")
        timing.setdefault(i, {"search": 0.0, "macondo": 0.0})
        counts.setdefault(i, {"search": 0, "macondo": 0})
        key = "search" if actor == "search" else "macondo"
        timing[i][key] += float(event["decision_elapsed_ms"])
        counts[i][key] += 1
    rows = []
    for row in detail:
        i = int(row["index"])
        if counts.get(i, {}).get("search") != int(row["search_decisions"]):
            raise SystemExit(f"{experiment} SearchAgent timing count mismatch at game {i}")
        if counts.get(i, {}).get("macondo", 0) <= 0:
            raise SystemExit(f"{experiment} Macondo timing missing at game {i}")
        spread = float(row["spread_search"])
        rows.append({
            "index": i, "seed": int(row["seed"]), "spread": spread,
            "outcome": 1.0 if spread > 0 else 0.5 if spread == 0 else 0.0,
            "search_ms": timing[i]["search"], "macondo_ms": timing[i]["macondo"],
        })
    return panel, rows, progress, turns


def arm_clusters(rows: list[dict]) -> list[dict]:
    clusters = []
    for i in range(0, GAMES, 2):
        a, b = rows[i:i + 2]
        if (a["index"] % 2 or b["index"] != a["index"] + 1
                or a["seed"] != b["seed"] or a["seed"] != BASE_SEED + i // 2):
            raise SystemExit("invalid seat-swapped cluster")
        clusters.append({
            "seed": a["seed"], "mp": (a["outcome"] + b["outcome"]) / 2,
            "spread": (a["spread"] + b["spread"]) / 2,
            "search_ms": a["search_ms"] + b["search_ms"],
            "macondo_ms": a["macondo_ms"] + b["macondo_ms"],
        })
    return clusters


def main() -> int:
    for name in ("M1258_summary.json", "M1258_results.md"):
        if (EXP / name).exists():
            raise SystemExit(f"refusing to overwrite {EXP / name}")
    # Do not load or aggregate outcome fields until both independent audits pass.
    verify_freeze()
    audits = {arm: audit_arm(arm) for arm in ("control", "candidate")}
    control_panel, control_games, control_progress, control_turns = read_arm("control")
    candidate_panel, candidate_games, candidate_progress, candidate_turns = read_arm("candidate")
    def first_fingerprint(turns: list[dict], game_index: int) -> tuple[str, str, str]:
        event = next((x for x in turns if x.get("game_index") == game_index), None)
        if event is None:
            raise SystemExit(f"missing initial turn fingerprint for game {game_index}")
        keys = ("initial_search_rack_fingerprint", "initial_opponent_rack_fingerprint",
                "initial_remaining_bag_fingerprint")
        result = tuple(str(event.get(k, "")) for k in keys)
        if any(not value for value in result):
            raise SystemExit(f"missing initial deal fingerprint for game {game_index}")
        return result
    for index in range(GAMES):
        if first_fingerprint(control_turns, index) != first_fingerprint(candidate_turns, index):
            raise SystemExit(f"cross-arm initial deal differs at game {index}")
    control = arm_clusters(control_games)
    candidate = arm_clusters(candidate_games)
    if (len(control) != CLUSTERS or len(candidate) != CLUSTERS
            or [r["seed"] for r in control] != [r["seed"] for r in candidate]):
        raise SystemExit("M1258 arms do not share the expected 40 clusters")
    differences = [c["mp"] - b["mp"] for b, c in zip(control, candidate)]
    spread_differences = [c["spread"] - b["spread"] for b, c in zip(control, candidate)]
    control_mp = [r["mp"] for r in control]
    candidate_mp = [r["mp"] for r in candidate]
    control_spread = [r["spread"] for r in control]
    candidate_spread = [r["spread"] for r in candidate]
    control_search_time = sum(r["search_ms"] for r in control) / GAMES
    candidate_search_time = sum(r["search_ms"] for r in candidate) / GAMES
    macondo_time = (sum(r["macondo_ms"] for r in control) + sum(r["macondo_ms"] for r in candidate)) / (2 * GAMES)
    wdl = lambda games: {
        "wins": sum(r["outcome"] == 1 for r in games),
        "draws": sum(r["outcome"] == 0.5 for r in games),
        "losses": sum(r["outcome"] == 0 for r in games),
    }
    result = {
        "experiment": "M1258", "stage": "analyzed_after_both_integrity_passes",
        "seed_base": BASE_SEED, "seed_clusters": CLUSTERS, "games_per_arm": GAMES,
        "control_audit_sha256": sha(EXP / "M1258_control_audit.json"),
        "candidate_audit_sha256": sha(EXP / "M1258_candidate_audit.json"),
        "control_panel_sha256": sha(EXP / "M1258_control_panel.json"),
        "candidate_panel_sha256": sha(EXP / "M1258_candidate_panel.json"),
        "control_wdl": wdl(control_games), "candidate_wdl": wdl(candidate_games),
        "control_mp": sum(control_mp) / CLUSTERS,
        "control_mp_ci95": interval(control_mp, BOOTSTRAP_SEED + 2),
        "candidate_mp": sum(candidate_mp) / CLUSTERS,
        "candidate_mp_ci95": interval(candidate_mp, BOOTSTRAP_SEED + 3),
        "paired_mp_delta_candidate_minus_control": sum(differences) / CLUSTERS,
        "paired_mp_delta_ci95": interval(differences, BOOTSTRAP_SEED),
        "control_mean_spread": sum(control_spread) / CLUSTERS,
        "candidate_mean_spread": sum(candidate_spread) / CLUSTERS,
        "paired_spread_delta": sum(spread_differences) / CLUSTERS,
        "paired_spread_delta_ci95": interval(spread_differences, BOOTSTRAP_SEED + 1),
        "mean_game_total_search_ms_control": control_search_time,
        "mean_game_total_search_ms_candidate": candidate_search_time,
        "mean_game_total_macondo_ms": macondo_time,
        "search_to_macondo_time_ratio_control": control_search_time / macondo_time,
        "search_to_macondo_time_ratio_candidate": candidate_search_time / macondo_time,
        "primary_gate_lower_ci_gt_zero": interval(differences, BOOTSTRAP_SEED)[0] > 0,
        "bootstrap_seed": BOOTSTRAP_SEED, "bootstrap_resamples": RESAMPLES,
    }
    summary_path = EXP / "M1258_summary.json"
    summary_path.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    md = f"""# M1258 native 6x64 vs 6x4 under matched Macondo clock

- Integrity: both arms passed 80-game / 40-cluster legal replay and clock audits.
- Setup: fresh shared seeds {BASE_SEED}–{BASE_SEED + CLUSTERS - 1}; each arm 80 seat-swapped games; Macondo Zig v1.0.8 `go auto` / `macondo-tf`; NWL23; four workers each; 2,000 ms per decision.
- Control 6x4 W-D-L: {result['control_wdl']['wins']}-{result['control_wdl']['draws']}-{result['control_wdl']['losses']}; MP {result['control_mp']:.4f}, 95% CI [{result['control_mp_ci95'][0]:.4f},{result['control_mp_ci95'][1]:.4f}].
- Candidate 6x64 W-D-L: {result['candidate_wdl']['wins']}-{result['candidate_wdl']['draws']}-{result['candidate_wdl']['losses']}; MP {result['candidate_mp']:.4f}, 95% CI [{result['candidate_mp_ci95'][0]:.4f},{result['candidate_mp_ci95'][1]:.4f}].
- Primary paired candidate-minus-control MP delta: {result['paired_mp_delta_candidate_minus_control']:.4f}, 95% CI [{result['paired_mp_delta_ci95'][0]:.4f},{result['paired_mp_delta_ci95'][1]:.4f}]. Registered gate: lower bound > 0 = {result['primary_gate_lower_ci_gt_zero']}.
- Mean spread control/candidate: {result['control_mean_spread']:.2f}/{result['candidate_mean_spread']:.2f}; paired delta {result['paired_spread_delta']:.2f}, 95% CI [{result['paired_spread_delta_ci95'][0]:.2f},{result['paired_spread_delta_ci95'][1]:.2f}].
- Mean game-total thinking time: control {control_search_time:.1f} ms; candidate {candidate_search_time:.1f} ms; Macondo {macondo_time:.1f} ms.

No champion default is changed by this experiment. Full inputs and seed disposition are recorded in `M1258_summary.json` and the arm audit artifacts.
"""
    (EXP / "M1258_results.md").write_text(md, encoding="utf-8")
    ledger = REPO / "docs" / "plan" / "benchmark-seeds.md"
    ledger_text = ledger.read_text(encoding="utf-8-sig")
    import re
    pattern = r"(?m)^(\| 20302747 \| 40 \| 20302786 \| )INVOKED_RETIRED(\s*\| M1258 )"
    if len(re.findall(pattern, ledger_text)) != 1:
        raise SystemExit("M1258 seed lifecycle row missing or not invoked-retired")
    ledger.write_text(re.sub(pattern, r"\1CONSUMED\2", ledger_text, count=1), encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
