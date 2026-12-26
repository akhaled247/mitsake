"""Outcome-blind integrity audit and paired analysis for M1315."""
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
N_BOOT = 20_000


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def smoke_summary(control_stem: str, static_stem: str, base: int) -> dict:
    reports = []
    for stem in (control_stem, static_stem):
        report = json.loads(files(stem)["audit"].read_text(encoding="utf-8-sig"))
        if report.get("stage") != "integrity_pass" or report.get("outcome_fields_excluded") is not True:
            raise SystemExit(f"smoke arm lacks a blind integrity pass: {stem}")
        reports.append(report)
    _, rollout_turns = audited_inputs(control_stem)
    _, static_turns = audited_inputs(static_stem)
    def choices(turns: list[dict]) -> dict[str, str]:
        result = {}
        for event in turns:
            if event.get("agent_id") == "search":
                key, move = state_key(event), event.get("move_before")
                if key is not None and isinstance(move, dict):
                    result[key] = action_key(move)
        return result
    rc, sc = choices(rollout_turns), choices(static_turns)
    common = sorted(set(rc) & set(sc))
    changed = sum(rc[key] != sc[key] for key in common)
    if len(common) < 4:
        raise SystemExit(f"smoke has only {len(common)} shared public states; need four")
    payload = {"experiment": "M1315", "stage": "SMOKE_INTEGRITY_PASS",
               "base_seed": base, "clusters": 1, "games_per_arm": 2,
               "arms": {control_stem: {"stage": reports[0]["stage"], "audit_sha256": sha(files(control_stem)["audit"])},
                        static_stem: {"stage": reports[1]["stage"], "audit_sha256": sha(files(static_stem)["audit"])}},
               "shared_public_states": len(common), "changed_actions": changed,
               "action_change_fraction": changed / len(common), "outcomes_read": False}
    path = EXP / "M1315_smoke5_summary.json"
    if path.exists():
        raise SystemExit(f"refusing smoke summary overwrite: {path}")
    with path.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(payload, f, indent=2)
        f.write("\n")
    print(json.dumps(payload, indent=2))
    return payload


def freeze() -> dict:
    import platform
    import subprocess
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from scrabble_engine.klv2_reader import configured_klv2_path
    import scrabble_native

    macondo = REPO / ".tools" / "macondo-v1.0.8" / "unpacked"
    files_to_hash = {
        REPO / "ai-vault-scrabble/AI_Vault/experiments/M1315_rollout_marginal_value_replication_preregistration.md",
        REPO / "ai-vault-scrabble/AI_Vault/experiments/M1315_smoke.ps1",
        REPO / "ai-vault-scrabble/AI_Vault/experiments/M1315_protocol_amendment_01.md",
        REPO / "ai-vault-scrabble/AI_Vault/experiments/M1315_protocol_amendment_02.md",
        REPO / "ai-vault-scrabble/AI_Vault/experiments/M1315_protocol_amendment_03.md",
        REPO / "ai-vault-scrabble/AI_Vault/experiments/M1315_controller.ps1",
        ROOT / "scripts/ex043_macondo_panel.py", ROOT / "scripts/m1247_view_generation_audit.py",
        ROOT / "scripts/m1315_panel_tools.py", ROOT / "scrabble_engine/agents.py",
        ROOT / "scrabble_engine/macondo_match.py", ROOT / "scrabble_engine/native_bridge.py",
        ROOT / "scrabble_native/src/search.rs", ROOT / "scrabble_native/src/lib.rs",
        ROOT / "tests/test_equity_lead_floor.py",
        ROOT / "lexicons/nwl23.txt", next(Path(scrabble_native.__file__).resolve().parent.glob("*.pyd")),
        macondo / "macondo-zig.exe", configured_klv2_path(),
    }
    files_to_hash.update(p for p in (macondo / "data").rglob("*") if p.is_file())
    missing = [str(p) for p in files_to_hash if not p.is_file()]
    if missing:
        raise SystemExit(f"freeze files missing: {missing[:8]}")
    outputs = [files(stem)[key] for stem in ("M1315_panel_rollout", "M1315_panel_static")
               for key in ("panel", "progress", "turns", "audit")]
    outputs += [EXP / "M1315_summary.json", EXP / "M1315_results.md"]
    if any(p.exists() for p in outputs):
        raise SystemExit("official M1315 output collision")
    pip = subprocess.run([sys.executable, "-m", "pip", "freeze"], cwd=ROOT,
                         check=True, capture_output=True, text=True).stdout
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, check=True,
                          capture_output=True, text=True).stdout.strip()
    payload = {"experiment": "M1315", "stage": "FROZEN_BEFORE_OFFICIAL_INVOCATION",
               "git_head": head, "seed_block": "20302957-20302988 RESERVED_NOT_INVOKED",
               "outputs_absent": True, "source_sha256": {(str(p.relative_to(REPO)).replace("\\", "/") if p.is_relative_to(REPO) else str(p)): sha(p) for p in sorted(files_to_hash)},
               "pip_freeze_sha256": hashlib.sha256(pip.encode()).hexdigest(),
               "python": sys.version, "platform": platform.platform()}
    path = EXP / "M1315_source_freeze.json"
    if path.exists():
        raise SystemExit("refusing source freeze overwrite")
    with path.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(payload, f, indent=2)
        f.write("\n")
    print(json.dumps({"stage": payload["stage"], "files": len(files_to_hash),
                      "freeze_sha256": sha(path), "outputs_absent": True}, indent=2))
    return payload


def jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line]


def files(stem: str) -> dict[str, Path]:
    return {k: EXP / f"{stem}_{suffix}" for k, suffix in (
        ("panel", "panel.json"), ("progress", "progress.jsonl"),
        ("turns", "turns.jsonl"), ("audit", "audit.json"),
    )}


def audit(stem: str, base: int, clusters: int, floor: float | None) -> dict:
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from scripts import m1247_view_generation_audit as replay

    ps = files(stem)
    if ps["audit"].exists():
        raise SystemExit(f"refusing audit overwrite: {ps['audit']}")
    replay.EXPERIMENT_ID, replay.BASE_SEED = stem, base
    replay.CLUSTERS, replay.GAMES = clusters, clusters * 2
    replay.DECISION_LIMIT_MS = 2050.0
    replay.EXPECTED_WORKERS, replay.EXPECTED_SIU_MODEL = 4, "macondo-tf"
    panel = json.loads(ps["panel"].read_text(encoding="utf-8-sig"))
    result = replay.audit_records(panel, replay._read_jsonl(ps["progress"]), replay._read_jsonl(ps["turns"]))
    expected = {
        "candidates": 6, "trials": 4, "search_rollout_depth": 1,
        "search_candidate_pool": "equity", "search_total_decision_deadline_ms": 2000.0,
        "search_decision_deadline_reserve_ms": 20.0, "search_workers": 4,
        "siu_threads": 4, "siu_movetime_ms": 2000,
        "opponent_version": "macondo-zig-v1.0.8+NWL23",
        "search_equity_lead_floor": floor,
        "search_reject_score_sacrifice_override": True,
    }
    for key, want in expected.items():
        got = panel.get(key)
        if got != want:
            result["integrity_errors"].append(f"panel {key}: expected {want!r}, got {got!r}")
    result["stage"] = "integrity_pass" if not result["integrity_errors"] else "integrity_failed"
    result["input_sha256"] = {p.name: sha(p) for k, p in ps.items() if k != "audit"}
    with ps["audit"].open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write("\n")
    print(json.dumps({"stem": stem, "stage": result["stage"],
                      "games": result.get("games_completed"),
                      "errors": result["integrity_errors"],
                      "outcome_fields_excluded": result.get("outcome_fields_excluded")}, indent=2))
    return result


def audited_inputs(stem: str) -> tuple[dict, list[dict]]:
    ps = files(stem)
    report = json.loads(ps["audit"].read_text(encoding="utf-8-sig"))
    if report.get("stage") != "integrity_pass" or report.get("outcome_fields_excluded") is not True:
        raise SystemExit(f"{stem} lacks a blind integrity pass")
    for p in (ps["panel"], ps["progress"], ps["turns"]):
        if report["input_sha256"].get(p.name) != sha(p):
            raise SystemExit(f"audited input changed: {p.name}")
    panel = json.loads(ps["panel"].read_text(encoding="utf-8-sig"))
    return panel, jsonl(ps["turns"])


def action_key(move: dict) -> str:
    placements = sorted((int(p["row"]), int(p["col"]), str(p["letter"]), bool(p["is_blank"]))
                        for p in move.get("placements", []))
    return json.dumps([move.get("kind"), placements, sorted(move.get("exchange", []))], separators=(",", ":"))


def state_key(event: dict) -> str | None:
    view = event.get("public_view_before")
    if not isinstance(view, dict):
        return None
    fields = ("board", "rack", "unseen", "opponent_rack_size", "bag_count", "scores", "player", "endgame_mode", "consecutive_zeros")
    if any(k not in view for k in fields):
        return None
    return json.dumps([view[k] for k in fields], sort_keys=True, separators=(",", ":"))


def analyze(roll_stem: str, static_stem: str, out_stem: str, base: int, clusters: int) -> dict:
    roll_panel, roll_turns = audited_inputs(roll_stem)
    static_panel, static_turns = audited_inputs(static_stem)
    def by_seed(panel: dict) -> dict[int, list[dict]]:
        result: dict[int, list[dict]] = {}
        for row in panel["games_detail"]:
            result.setdefault(int(row["seed"]), []).append(row)
        return result
    roll_rows, static_rows = by_seed(roll_panel), by_seed(static_panel)
    seeds = [base + i for i in range(clusters)]
    if set(roll_rows) != set(seeds) or set(static_rows) != set(seeds) or any(
        len(rows) != 2 for rows in (*roll_rows.values(), *static_rows.values())
    ):
        raise SystemExit("arm seed sets/order differ")
    def mp(spread: float) -> float:
        return 1.0 if spread > 0 else 0.5 if spread == 0 else 0.0
    d_mp, d_spread = [], []
    totals = {"rollout": {"search_ms": 0.0, "macondo_ms": 0.0, "wins": 0, "draws": 0, "losses": 0},
              "static": {"search_ms": 0.0, "macondo_ms": 0.0, "wins": 0, "draws": 0, "losses": 0}}
    for seed in seeds:
        rr, sr = roll_rows[seed], static_rows[seed]
        d_mp.append(statistics.mean(mp(float(r["spread_search"])) for r in sr)
                    - statistics.mean(mp(float(r["spread_search"])) for r in rr))
        d_spread.append(statistics.mean(float(r["spread_search"]) for r in sr)
                        - statistics.mean(float(r["spread_search"]) for r in rr))
    # Panel summaries are seed-level (paired two-game records); recompute all game outcomes.
    for arm, panel in (("rollout", roll_panel), ("static", static_panel)):
        for row in panel["games_detail"]:
            spread = float(row["spread_search"])
            totals[arm]["wins" if spread > 0 else "draws" if spread == 0 else "losses"] += 1
    def totals_from_turns(turns: list[dict], arm: str) -> None:
        for event in turns:
            target = "search_ms" if event.get("agent_id") == "search" else "macondo_ms" if event.get("agent_id") == "macondo-zig-auto" else None
            if target:
                totals[arm][target] += float(event["decision_elapsed_ms"])
    totals_from_turns(roll_turns, "rollout")
    totals_from_turns(static_turns, "static")
    rng = random.Random(13151001)
    boots_mp, boots_spread = [], []
    for _ in range(N_BOOT):
        ix = [rng.randrange(clusters) for _ in range(clusters)]
        boots_mp.append(statistics.mean(d_mp[i] for i in ix))
        boots_spread.append(statistics.mean(d_spread[i] for i in ix))
    def ci(values: list[float]) -> list[float]:
        values.sort()
        return [values[int(0.025 * (len(values) - 1))], values[int(0.975 * (len(values) - 1))]]
    def choices(turns: list[dict]) -> dict[str, str]:
        result = {}
        for e in turns:
            if e.get("agent_id") != "search":
                continue
            k = state_key(e)
            m = e.get("move_before")
            if k is not None and isinstance(m, dict):
                sig = action_key(m)
                if k in result and result[k] != sig:
                    raise SystemExit("same public state produced multiple moves within an arm")
                result[k] = sig
        return result
    rc, sc = choices(roll_turns), choices(static_turns)
    common = sorted(set(rc) & set(sc))
    changed = sum(rc[k] != sc[k] for k in common)
    payload = {
        "experiment": "M1315", "status": "SCREEN_ANALYZED_AFTER_BLIND_AUDIT",
        "clusters": clusters, "games_per_arm": clusters * 2,
        "rollout_minus_static_mean_match_points": -statistics.mean(d_mp),
        "rollout_minus_static_match_points_ci95": [-ci(boots_mp)[1], -ci(boots_mp)[0]],
        "static_minus_rollout_cluster_deltas_match_points": [-x for x in d_mp],
        "static_minus_rollout_mean_spread": statistics.mean(d_spread),
        "static_minus_rollout_spread_ci95": ci(boots_spread),
        "paired_action_states": len(common), "changed_actions": changed,
        "action_change_fraction_on_exact_shared_public_states": changed / len(common) if common else None,
        "arm_totals": totals,
        "bootstrap_resamples": N_BOOT, "bootstrap_seed": 13151001,
        "audit_sha256": {s: sha(files(s)["audit"]) for s in (roll_stem, static_stem)},
    }
    path = EXP / f"{out_stem}_summary.json"
    if path.exists():
        raise SystemExit(f"refusing summary overwrite: {path}")
    with path.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(payload, f, indent=2, allow_nan=False)
        f.write("\n")
    print(json.dumps(payload, indent=2))
    return payload


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "freeze":
        freeze()
    elif len(sys.argv) == 5 and sys.argv[1] == "smoke-summary":
        smoke_summary(sys.argv[2], sys.argv[3], int(sys.argv[4]))
    elif len(sys.argv) == 6 and sys.argv[1] == "audit":
        floor = None if sys.argv[5] == "none" else float(sys.argv[5])
        audit(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), floor)
    elif len(sys.argv) == 7 and sys.argv[1] == "analyze":
        analyze(sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), int(sys.argv[6]))
    else:
        raise SystemExit("usage: m1315_panel_tools.py freeze | smoke-summary ROLLOUT STATIC BASE | audit STEM BASE CLUSTERS FLOOR | analyze ROLLOUT STATIC OUT BASE CLUSTERS")





