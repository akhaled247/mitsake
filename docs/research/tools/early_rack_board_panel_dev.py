"""Fresh local development panel: champion vs early rack-board trajectory residual."""
from __future__ import annotations

import argparse, json, os, random, statistics, subprocess, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
MITS = REPO / "mitsake"
PY = MITS / ".venv" / "Scripts" / "python.exe"
SCRIPT = MITS / "scripts" / "ex043_macondo_panel.py"


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--base-seed", type=int, default=993000001)
    p.add_argument("--clusters", type=int, default=5)
    p.add_argument("--chunk-clusters", type=int, default=5)
    p.add_argument("--workers", type=int, default=2)
    p.add_argument("--deadline-ms", type=int, default=5000)
    p.add_argument("--reserve-ms", type=float, default=20.0)
    p.add_argument("--worlds", type=int, default=4)
    p.add_argument("--min-bag", type=int, default=20)
    p.add_argument("--same-rack-correction", action="store_true")
    p.add_argument("--shrink", type=float, default=0.25)
    p.add_argument("--learned-guard", action="store_true")
    p.add_argument("--counter-exposure", action="store_true")
    p.add_argument("--bingo-access", action="store_true")
    p.add_argument("--mlmc-turn-pair", action="store_true")
    p.add_argument("--g01-geometry", action="store_true")
    p.add_argument("--a101-paired-advantage", action="store_true")
    p.add_argument("--a102-direct-match-equity", action="store_true")
    p.add_argument("--a104-td-afterstate", action="store_true")
    p.add_argument("--a105-sparse-pairs", action="store_true")
    p.add_argument("--a106-future-points", action="store_true")
    p.add_argument("--a107-policy-distill", action="store_true")
    p.add_argument("--a133-edge-migration", action="store_true")
    p.add_argument("--a141-bingo-cost", action="store_true")
    p.add_argument("--value104-option-value", action="store_true")
    p.add_argument("--recovery111-price", action="store_true")
    p.add_argument("--value109-event-hazards", action="store_true")
    p.add_argument("--recovery112-dupclear", action="store_true")
    p.add_argument("--out", type=Path, default=Path(r"C:\Users\abdul\AppData\Local\Temp\opencode\early_rack_board_panel"))
    return p.parse_args()


def run_task(args, arm, start, count):
    stem = f"{arm}_{start}_{count}"
    panel = args.out / f"{stem}_panel.json"
    progress = args.out / f"{stem}_progress.jsonl"
    turns = args.out / f"{stem}_turns.jsonl"
    stdout = args.out / f"{stem}_stdout.log"
    stderr = args.out / f"{stem}_stderr.log"
    if panel.exists():
        return {"arm": arm, "start": start, "count": count, "status": "exists"}
    common = [
        "--seat-swap-pairs", "--preserve-agent-racks",
        "--macondo-dir", str(REPO / ".tools" / "macondo-v1.0.8" / "unpacked"),
        "--macondo-exe", str(REPO / ".tools" / "macondo-v1.0.8" / "unpacked" / "macondo-zig.exe"),
        "--macondo-opponent", "macondo-zig-auto",
        "--opponent-version", "macondo-zig-v1.0.8+NWL23",
        "--siu-data-path", str(REPO / ".tools" / "macondo-v1.0.8" / "unpacked" / "data"),
        "--siu-model", "macondo-tf",
        "--siu-threads", "4", "--siu-onnx-threads", "1",
        "--siu-movetime-ms", str(args.deadline_ms),
        "--search-workers", "4",
        "--search-total-decision-deadline-ms", str(args.deadline_ms),
        "--search-cooperative-movegen-deadline",
        "--search-decision-deadline-reserve-ms", str(args.reserve_ms),
        "--search-warmup-native",
        "--turn-jsonl-out", str(turns),
        "--include-search-public-views-in-turns",
    ]
    if args.counter_exposure:
        candidate = ["--search-reply-counter-exposure"]
    elif args.bingo_access:
        candidate = ["--search-bingo-access-residual"]
    elif args.mlmc_turn_pair:
        candidate = ["--search-mlmc-turn-pair"]
    elif args.g01_geometry:
        candidate = ["--search-g01-same-score-geometry"]
    elif args.a101_paired_advantage:
        candidate = ["--search-a101-paired-advantage"]
    elif args.a102_direct_match_equity:
        candidate = ["--search-a102-direct-match-equity"]
    elif args.a104_td_afterstate:
        candidate = ["--search-a104-td-afterstate"]
    elif args.a105_sparse_pairs:
        candidate = ["--search-a105-sparse-pairs"]
    elif args.a106_future_points:
        candidate = ["--search-a106-future-points"]
    elif args.a107_policy_distill:
        candidate = ["--search-a107-policy-distill"]
    elif args.a133_edge_migration:
        candidate = ["--search-a133-edge-migration"]
    elif args.a141_bingo_cost:
        candidate = ["--search-a141-bingo-cost"]
    elif args.value104_option_value:
        candidate = ["--search-value104-option-value"]
    elif args.recovery111_price:
        candidate = ["--search-recovery111-price"]
    elif args.value109_event_hazards:
        candidate = ["--search-value109-event-hazards"]
    elif args.recovery112_dupclear:
        candidate = ["--search-recovery112-dupclear"]
    elif args.learned_guard:
        candidate = ["--search-learned-score-sacrifice-guard"]
    elif args.same_rack_correction:
        candidate = [
            "--search-early-rack-board-same-rack-correction",
            "--search-early-rack-board-correction-shrink", str(args.shrink),
            "--search-early-rack-board-min-bag", str(args.min_bag),
            "--search-early-rack-board-worlds", str(args.worlds),
        ]
    else:
        candidate = [
            "--search-early-rack-board-trajectory-residual",
            "--search-early-rack-board-min-bag", str(args.min_bag),
            "--search-early-rack-board-worlds", str(args.worlds),
        ]
    cmd = [str(PY), str(SCRIPT), "--base-seed", str(start), "--games", str(2 * count),
           "--experiment-id", f"EXPL_EARLY_RACK_BOARD_{arm}", "--json-out", str(panel),
           "--progress-jsonl-out", str(progress), "--overwrite", *common,
           *(candidate if arm == "candidate" else [])]
    env = os.environ.copy(); env["SCRABBLE_ENGINE"] = "rust"; env["MITSAKE_SEARCH_PARALLEL_WORKERS"] = "4"
    t0 = time.time()
    with stdout.open("w", encoding="utf-8") as out, stderr.open("w", encoding="utf-8") as err:
        proc = subprocess.run(cmd, cwd=MITS, env=env, stdout=out, stderr=err)
    return {"arm": arm, "start": start, "count": count, "status": proc.returncode, "elapsed": round(time.time() - t0, 1)}


def aggregate(args):
    panels = {"control": {}, "candidate": {}}
    for arm in ("control", "candidate"):
        for path in sorted(args.out.glob(f"{arm}_*_panel.json")):
            data = json.loads(path.read_text(encoding="utf-8-sig"))
            for game in data["games_detail"]:
                panels[arm].setdefault(int(game["seed"]), []).append(game)
    seeds = sorted(set(panels["control"]) & set(panels["candidate"]))
    rows = []
    for seed in seeds:
        ctrl, cand = panels["control"][seed], panels["candidate"][seed]
        if len(ctrl) != 2 or len(cand) != 2:
            print("incomplete", seed, len(ctrl), len(cand)); continue
        mp = lambda g: 1.0 if g["spread_search"] > 0 else 0.5 if g["spread_search"] == 0 else 0.0
        def add(games, key):
            return sum(float(g.get(key, 0.0) or 0.0) for g in games)
        rows.append({
            "seed": seed,
            "ctrl_mp": sum(mp(g) for g in ctrl) / 2,
            "cand_mp": sum(mp(g) for g in cand) / 2,
            "dmp": (sum(mp(g) for g in cand) - sum(mp(g) for g in ctrl)) / 2,
            "ctrl_sp": sum(g["spread_search"] for g in ctrl) / 2,
            "cand_sp": sum(g["spread_search"] for g in cand) / 2,
            "dsp": (sum(g["spread_search"] for g in cand) - sum(g["spread_search"] for g in ctrl)) / 2,
            "ctrl_time": sum(g["search_rollout_elapsed_ms"] for g in ctrl),
            "cand_time": sum(g["search_rollout_elapsed_ms"] for g in cand),
            "ctrl_decisions": int(add(ctrl, "search_decisions")),
            "cand_decisions": int(add(cand, "search_decisions")),
            "cand_traj_decisions": int(add(cand, "early_rack_board_trajectory_decisions")),
            "cand_traj_aborted": int(add(cand, "early_rack_board_trajectory_aborted")),
            "cand_traj_worlds": int(add(cand, "early_rack_board_trajectory_worlds")),
            "cand_traj_candidates": int(add(cand, "early_rack_board_trajectory_candidates")),
            "cand_traj_guard": int(add(cand, "early_rack_board_trajectory_score_guard_overrides")),
            "cand_traj_not_top": int(add(cand, "early_rack_board_trajectory_selected_not_equity_top")),
            "cand_traj_elapsed_ms": add(cand, "early_rack_board_trajectory_elapsed_ms"),
            "cand_corr_eligible": int(add(cand, "early_same_rack_correction_eligible")),
            "cand_corr_active": int(add(cand, "early_same_rack_correction_active")),
            "cand_corr_aborted": int(add(cand, "early_same_rack_correction_aborted")),
            "cand_corr_worlds": int(add(cand, "early_same_rack_correction_worlds")),
            "cand_corr_candidates": int(add(cand, "early_same_rack_correction_candidates")),
            "cand_corr_guard": int(add(cand, "early_same_rack_correction_score_guard_overrides")),
            "cand_corr_changed_vs_base": int(add(cand, "early_same_rack_correction_changed_vs_base")),
            "cand_corr_not_top": int(add(cand, "early_same_rack_correction_selected_not_equity_top")),
            "cand_corr_elapsed_ms": add(cand, "early_same_rack_correction_elapsed_ms"),
            "cand_guard_disagreements": int(add(cand, "learned_guard_disagreements")),
            "cand_guard_overrides": int(add(cand, "learned_guard_overrides")),
            "cand_guard_fallbacks": int(add(cand, "learned_guard_fallbacks")),
            "cand_guard_elapsed_ms": add(cand, "learned_guard_elapsed_ms"),
            "cand_ce_active": int(add(cand, "counter_exposure_active_decisions")),
            "cand_ce_reply_trials": int(add(cand, "counter_exposure_reply_trials")),
            "cand_ce_reply_switches": int(add(cand, "counter_exposure_reply_switches")),
            "cand_ce_root_comparisons": int(add(cand, "counter_exposure_root_comparisons")),
            "cand_ce_root_switches": int(add(cand, "counter_exposure_root_switches")),
            "cand_ce_counter_racks": int(add(cand, "counter_exposure_counter_racks")),
            "cand_ce_elapsed_ms": add(cand, "counter_exposure_elapsed_ms"),
            "cand_ce_fallbacks": int(add(cand, "counter_exposure_fallbacks")),
            "ctrl_ce_active": int(add(ctrl, "counter_exposure_active_decisions")),
            "ctrl_ce_root_switches": int(add(ctrl, "counter_exposure_root_switches")),
            "cand_ba_eligible": int(add(cand, "bingo_access_eligible")),
            "cand_ba_active": int(add(cand, "bingo_access_active")),
            "cand_ba_fallbacks": int(add(cand, "bingo_access_fallbacks")),
            "cand_ba_candidates": int(add(cand, "bingo_access_candidates")),
            "cand_ba_instances": int(add(cand, "bingo_access_instances")),
            "cand_ba_worlds": int(add(cand, "bingo_access_worlds")),
            "cand_ba_draws_per_world": int(add(cand, "bingo_access_draws_per_world")),
            "cand_ba_draw_samples": int(add(cand, "bingo_access_draw_samples")),
            "cand_ba_changed_vs_native": int(add(cand, "bingo_access_changed_vs_native")),
            "cand_ba_not_equity_top": int(add(cand, "bingo_access_selected_not_equity_top")),
            "cand_ba_guard_overrides": int(add(cand, "bingo_access_score_guard_overrides")),
            "cand_ba_selected_residual_sum": add(cand, "bingo_access_selected_residual_sum"),
            "cand_ba_elapsed_ms": add(cand, "bingo_access_elapsed_ms"),
            "cand_ba_realized_bingos": int(add(cand, "realized_bingos")),
            "ctrl_ba_realized_bingos": int(add(ctrl, "realized_bingos")),
            "ctrl_ba_active": int(add(ctrl, "bingo_access_active")),
            "cand_mlmc_eligible": int(add(cand, "mlmc_eligible")),
            "cand_mlmc_active": int(add(cand, "mlmc_active")),
            "cand_mlmc_fallbacks": int(add(cand, "mlmc_fallbacks")),
            "cand_mlmc_candidates": int(add(cand, "mlmc_candidates")),
            "cand_mlmc_instances": int(add(cand, "mlmc_instances")),
            "cand_mlmc_level1_worlds": int(add(cand, "mlmc_level1_worlds")),
            "cand_mlmc_level2_worlds": int(add(cand, "mlmc_level2_worlds")),
            "cand_mlmc_changed_vs_native": int(add(cand, "mlmc_changed_vs_native")),
            "cand_mlmc_not_equity_top": int(add(cand, "mlmc_selected_not_equity_top")),
            "cand_mlmc_guard_overrides": int(add(cand, "mlmc_score_guard_overrides")),
            "cand_mlmc_selected_value_sum": add(cand, "mlmc_selected_value_sum"),
            "cand_mlmc_level1_ms": add(cand, "mlmc_level1_ms"),
            "cand_mlmc_level2_ms": add(cand, "mlmc_level2_ms"),
            "cand_mlmc_elapsed_ms": add(cand, "mlmc_elapsed_ms"),
            "ctrl_mlmc_active": int(add(ctrl, "mlmc_active")),
            "ctrl_mlmc_changed_vs_native": int(add(ctrl, "mlmc_changed_vs_native")),
            "cand_g01_eligible": int(add(cand, "g01_eligible")),
            "cand_g01_active": int(add(cand, "g01_active")),
            "cand_g01_fallbacks": int(add(cand, "g01_fallbacks")),
            "cand_g01_other_available": int(add(cand, "g01_other_available")),
            "cand_g01_distinct_boards": int(add(cand, "g01_distinct_boards")),
            "cand_g01_switched": int(add(cand, "g01_switched")),
            "cand_g01_incumbent_reply_mean_sum": add(cand, "g01_incumbent_reply_mean_sum"),
            "cand_g01_selected_reply_mean_sum": add(cand, "g01_selected_reply_mean_sum"),
            "cand_g01_improvement_sum": add(cand, "g01_improvement_sum"),
            "cand_g01_shrunk_improvement_sum": add(cand, "g01_shrunk_improvement_sum"),
            "cand_g01_rack_draws": int(add(cand, "g01_rack_draws")),
            "cand_g01_elapsed_ms": add(cand, "g01_elapsed_ms"),
            "cand_g01_opening_eligible": int(add(cand, "g01_opening_eligible")),
            "cand_g01_opening_switched": int(add(cand, "g01_opening_switched")),
            "cand_g01_subsequent_eligible": int(add(cand, "g01_subsequent_eligible")),
            "cand_g01_subsequent_switched": int(add(cand, "g01_subsequent_switched")),
            "ctrl_g01_active": int(add(ctrl, "g01_active")),
            "ctrl_g01_switched": int(add(ctrl, "g01_switched")),
            "cand_a101_eligible": int(add(cand, "a101_eligible")),
            "cand_a101_active": int(add(cand, "a101_active")),
            "cand_a101_fallbacks": int(add(cand, "a101_fallbacks")),
            "cand_a101_candidates": int(add(cand, "a101_candidates")),
            "cand_a101_changed_vs_native": int(add(cand, "a101_changed_vs_native")),
            "cand_a101_selected_not_equity_top": int(add(cand, "a101_selected_not_equity_top")),
            "cand_a101_score_guard_overrides": int(add(cand, "a101_score_guard_overrides")),
            "cand_a101_selected_model_score_sum": add(cand, "a101_selected_model_score_sum"),
            "cand_a101_elapsed_ms": add(cand, "a101_elapsed_ms"),
            "ctrl_a101_active": int(add(ctrl, "a101_active")),
            "ctrl_a101_changed_vs_native": int(add(ctrl, "a101_changed_vs_native")),
            "cand_a102_eligible": int(add(cand, "a102_eligible")),
            "cand_a102_active": int(add(cand, "a102_active")),
            "cand_a102_fallbacks": int(add(cand, "a102_fallbacks")),
            "cand_a102_candidates": int(add(cand, "a102_candidates")),
            "cand_a102_changed_vs_native": int(add(cand, "a102_changed_vs_native")),
            "cand_a102_selected_not_equity_top": int(add(cand, "a102_selected_not_equity_top")),
            "cand_a102_score_guard_overrides": int(add(cand, "a102_score_guard_overrides")),
            "cand_a102_selected_model_score_sum": add(cand, "a102_selected_model_score_sum"),
            "cand_a102_elapsed_ms": add(cand, "a102_elapsed_ms"),
            "ctrl_a102_active": int(add(ctrl, "a102_active")),
            "ctrl_a102_changed_vs_native": int(add(ctrl, "a102_changed_vs_native")),
            "cand_a104_eligible": int(add(cand, "a104_eligible")),
            "cand_a104_active": int(add(cand, "a104_active")),
            "cand_a104_fallbacks": int(add(cand, "a104_fallbacks")),
            "cand_a104_candidates": int(add(cand, "a104_candidates")),
            "cand_a104_changed_vs_native": int(add(cand, "a104_changed_vs_native")),
            "cand_a104_selected_not_equity_top": int(add(cand, "a104_selected_not_equity_top")),
            "cand_a104_score_guard_overrides": int(add(cand, "a104_score_guard_overrides")),
            "cand_a104_selected_model_score_sum": add(cand, "a104_selected_model_score_sum"),
            "cand_a104_elapsed_ms": add(cand, "a104_elapsed_ms"),
            "ctrl_a104_active": int(add(ctrl, "a104_active")),
            "ctrl_a104_changed_vs_native": int(add(ctrl, "a104_changed_vs_native")),
            "cand_a105_eligible": int(add(cand, "a105_eligible")),
            "cand_a105_active": int(add(cand, "a105_active")),
            "cand_a105_fallbacks": int(add(cand, "a105_fallbacks")),
            "cand_a105_candidates": int(add(cand, "a105_candidates")),
            "cand_a105_changed_vs_native": int(add(cand, "a105_changed_vs_native")),
            "cand_a105_selected_not_equity_top": int(add(cand, "a105_selected_not_equity_top")),
            "cand_a105_score_guard_overrides": int(add(cand, "a105_score_guard_overrides")),
            "cand_a105_selected_model_score_sum": add(cand, "a105_selected_model_score_sum"),
            "cand_a105_elapsed_ms": add(cand, "a105_elapsed_ms"),
            "ctrl_a105_active": int(add(ctrl, "a105_active")),
            "ctrl_a105_changed_vs_native": int(add(ctrl, "a105_changed_vs_native")),
            "cand_a106_eligible": int(add(cand, "a106_eligible")),
            "cand_a106_active": int(add(cand, "a106_active")),
            "cand_a106_fallbacks": int(add(cand, "a106_fallbacks")),
            "cand_a106_candidates": int(add(cand, "a106_candidates")),
            "cand_a106_changed_vs_native": int(add(cand, "a106_changed_vs_native")),
            "cand_a106_selected_not_equity_top": int(add(cand, "a106_selected_not_equity_top")),
            "cand_a106_score_guard_overrides": int(add(cand, "a106_score_guard_overrides")),
            "cand_a106_selected_model_score_sum": add(cand, "a106_selected_model_score_sum"),
            "cand_a106_elapsed_ms": add(cand, "a106_elapsed_ms"),
            "ctrl_a106_active": int(add(ctrl, "a106_active")),
            "ctrl_a106_changed_vs_native": int(add(ctrl, "a106_changed_vs_native")),
            "cand_a107_eligible": int(add(cand, "a107_eligible")),
            "cand_a107_active": int(add(cand, "a107_active")),
            "cand_a107_fallbacks": int(add(cand, "a107_fallbacks")),
            "cand_a107_candidates": int(add(cand, "a107_candidates")),
            "cand_a107_changed_vs_native": int(add(cand, "a107_changed_vs_native")),
            "cand_a107_selected_not_equity_top": int(add(cand, "a107_selected_not_equity_top")),
            "cand_a107_score_guard_overrides": int(add(cand, "a107_score_guard_overrides")),
            "cand_a107_selected_model_score_sum": add(cand, "a107_selected_model_score_sum"),
            "cand_a107_elapsed_ms": add(cand, "a107_elapsed_ms"),
            "ctrl_a107_active": int(add(ctrl, "a107_active")),
            "ctrl_a107_changed_vs_native": int(add(ctrl, "a107_changed_vs_native")),
            "cand_a133_eligible": int(add(cand, "a133_eligible")),
            "cand_a133_active": int(add(cand, "a133_active")),
            "cand_a133_fallbacks": int(add(cand, "a133_fallbacks")),
            "cand_a133_candidates": int(add(cand, "a133_candidates")),
            "cand_a133_changed_vs_native": int(add(cand, "a133_changed_vs_native")),
            "cand_a133_selected_not_equity_top": int(add(cand, "a133_selected_not_equity_top")),
            "cand_a133_score_guard_overrides": int(add(cand, "a133_score_guard_overrides")),
            "cand_a133_selected_model_score_sum": add(cand, "a133_selected_model_score_sum"),
            "cand_a133_elapsed_ms": add(cand, "a133_elapsed_ms"),
            "ctrl_a133_active": int(add(ctrl, "a133_active")),
            "ctrl_a133_changed_vs_native": int(add(ctrl, "a133_changed_vs_native")),
            "cand_a141_eligible": int(add(cand, "a141_eligible")),
            "cand_a141_active": int(add(cand, "a141_active")),
            "cand_a141_fallbacks": int(add(cand, "a141_fallbacks")),
            "cand_a141_candidates": int(add(cand, "a141_candidates")),
            "cand_a141_changed_vs_native": int(add(cand, "a141_changed_vs_native")),
            "cand_a141_selected_not_equity_top": int(add(cand, "a141_selected_not_equity_top")),
            "cand_a141_score_guard_overrides": int(add(cand, "a141_score_guard_overrides")),
            "cand_a141_selected_model_score_sum": add(cand, "a141_selected_model_score_sum"),
            "cand_a141_elapsed_ms": add(cand, "a141_elapsed_ms"),
            "ctrl_a141_active": int(add(ctrl, "a141_active")),
            "ctrl_a141_changed_vs_native": int(add(ctrl, "a141_changed_vs_native")),
            "cand_value104_eligible": int(add(cand, "value104_eligible")),
            "cand_value104_active": int(add(cand, "value104_active")),
            "cand_value104_fallbacks": int(add(cand, "value104_fallbacks")),
            "cand_value104_candidates": int(add(cand, "value104_candidates")),
            "cand_value104_changed_vs_native": int(add(cand, "value104_changed_vs_native")),
            "cand_value104_selected_not_equity_top": int(add(cand, "value104_selected_not_equity_top")),
            "cand_value104_score_guard_overrides": int(add(cand, "value104_score_guard_overrides")),
            "cand_value104_selected_model_score_sum": add(cand, "value104_selected_model_score_sum"),
            "cand_value104_elapsed_ms": add(cand, "value104_elapsed_ms"),
            "ctrl_value104_active": int(add(ctrl, "value104_active")),
            "ctrl_value104_changed_vs_native": int(add(ctrl, "value104_changed_vs_native")),
            "cand_recovery111_eligible": int(add(cand, "recovery111_eligible")),
            "cand_recovery111_active": int(add(cand, "recovery111_active")),
            "cand_recovery111_fallbacks": int(add(cand, "recovery111_fallbacks")),
            "cand_recovery111_candidates": int(add(cand, "recovery111_candidates")),
            "cand_recovery111_changed_vs_native": int(add(cand, "recovery111_changed_vs_native")),
            "cand_recovery111_selected_not_equity_top": int(add(cand, "recovery111_selected_not_equity_top")),
            "cand_recovery111_score_guard_overrides": int(add(cand, "recovery111_score_guard_overrides")),
            "cand_recovery111_selected_model_score_sum": add(cand, "recovery111_selected_model_score_sum"),
            "cand_recovery111_elapsed_ms": add(cand, "recovery111_elapsed_ms"),
            "ctrl_recovery111_active": int(add(ctrl, "recovery111_active")),
            "ctrl_recovery111_changed_vs_native": int(add(ctrl, "recovery111_changed_vs_native")),
            "cand_value109_eligible": int(add(cand, "value109_eligible")),
            "cand_value109_active": int(add(cand, "value109_active")),
            "cand_value109_fallbacks": int(add(cand, "value109_fallbacks")),
            "cand_value109_candidates": int(add(cand, "value109_candidates")),
            "cand_value109_changed_vs_native": int(add(cand, "value109_changed_vs_native")),
            "cand_value109_selected_not_equity_top": int(add(cand, "value109_selected_not_equity_top")),
            "cand_value109_score_guard_overrides": int(add(cand, "value109_score_guard_overrides")),
            "cand_value109_selected_model_score_sum": add(cand, "value109_selected_model_score_sum"),
            "cand_value109_elapsed_ms": add(cand, "value109_elapsed_ms"),
            "ctrl_value109_active": int(add(ctrl, "value109_active")),
            "ctrl_value109_changed_vs_native": int(add(ctrl, "value109_changed_vs_native")),
            "cand_recovery112_eligible": int(add(cand, "recovery112_eligible")),
            "cand_recovery112_active": int(add(cand, "recovery112_active")),
            "cand_recovery112_fallbacks": int(add(cand, "recovery112_fallbacks")),
            "cand_recovery112_candidates": int(add(cand, "recovery112_candidates")),
            "cand_recovery112_changed_vs_native": int(add(cand, "recovery112_changed_vs_native")),
            "cand_recovery112_selected_not_equity_top": int(add(cand, "recovery112_selected_not_equity_top")),
            "cand_recovery112_score_guard_overrides": int(add(cand, "recovery112_score_guard_overrides")),
            "cand_recovery112_selected_model_score_sum": add(cand, "recovery112_selected_model_score_sum"),
            "cand_recovery112_elapsed_ms": add(cand, "recovery112_elapsed_ms"),
            "ctrl_recovery112_active": int(add(ctrl, "recovery112_active")),
            "ctrl_recovery112_changed_vs_native": int(add(ctrl, "recovery112_changed_vs_native")),
            "overrun_max": max(float(g.get("decision_deadline_overrun_ms_max", 0.0)) for g in ctrl + cand),
            "ctrl_wall": add(ctrl, "wall_seconds"),
            "cand_wall": add(cand, "wall_seconds"),
        })
    n = len(rows)
    dmp = [r["dmp"] for r in rows]; dsp = [r["dsp"] for r in rows]
    rng = random.Random(args.base_seed + 999999)
    bm = sorted(statistics.fmean(dmp[rng.randrange(n)] for _ in range(n)) for _ in range(20000))
    bs = sorted(statistics.fmean(dsp[rng.randrange(n)] for _ in range(n)) for _ in range(20000))
    sd = statistics.stdev(dmp) if n > 1 else 0.0
    se = sd / (n ** 0.5) if n else None
    summary = {
        "pairs": n,
        "ctrl_mp_mean": statistics.fmean(r["ctrl_mp"] for r in rows),
        "cand_mp_mean": statistics.fmean(r["cand_mp"] for r in rows),
        "delta_mp_mean": statistics.fmean(dmp),
        "delta_mp_ci95": [bm[500], bm[19499]],
        "delta_mp_cluster_sd": sd,
        "delta_mp_se": se,
        "ctrl_spread_mean": statistics.fmean(r["ctrl_sp"] for r in rows),
        "cand_spread_mean": statistics.fmean(r["cand_sp"] for r in rows),
        "delta_spread_mean": statistics.fmean(dsp),
        "delta_spread_ci95": [bs[500], bs[19499]],
        "ctrl_mean_search_ms_per_pair": statistics.fmean(r["ctrl_time"] for r in rows),
        "cand_mean_search_ms_per_pair": statistics.fmean(r["cand_time"] for r in rows),
        "ctrl_decisions_total": sum(r["ctrl_decisions"] for r in rows),
        "cand_decisions_total": sum(r["cand_decisions"] for r in rows),
        "cand_traj_decisions_total": sum(r["cand_traj_decisions"] for r in rows),
        "cand_traj_aborted_total": sum(r["cand_traj_aborted"] for r in rows),
        "cand_traj_worlds_total": sum(r["cand_traj_worlds"] for r in rows),
        "cand_traj_candidates_total": sum(r["cand_traj_candidates"] for r in rows),
        "cand_traj_guard_overrides_total": sum(r["cand_traj_guard"] for r in rows),
        "cand_traj_selected_not_equity_top_total": sum(r["cand_traj_not_top"] for r in rows),
        "cand_traj_elapsed_ms_total": round(sum(r["cand_traj_elapsed_ms"] for r in rows), 3),
        "cand_corr_eligible_total": sum(r["cand_corr_eligible"] for r in rows),
        "cand_corr_active_total": sum(r["cand_corr_active"] for r in rows),
        "cand_corr_aborted_total": sum(r["cand_corr_aborted"] for r in rows),
        "cand_corr_worlds_total": sum(r["cand_corr_worlds"] for r in rows),
        "cand_corr_candidates_total": sum(r["cand_corr_candidates"] for r in rows),
        "cand_corr_guard_overrides_total": sum(r["cand_corr_guard"] for r in rows),
        "cand_corr_changed_vs_base_total": sum(r["cand_corr_changed_vs_base"] for r in rows),
        "cand_corr_selected_not_equity_top_total": sum(r["cand_corr_not_top"] for r in rows),
        "cand_corr_elapsed_ms_total": round(sum(r["cand_corr_elapsed_ms"] for r in rows), 3),
        "cand_guard_disagreements_total": sum(r["cand_guard_disagreements"] for r in rows),
        "cand_guard_overrides_total": sum(r["cand_guard_overrides"] for r in rows),
        "cand_guard_fallbacks_total": sum(r["cand_guard_fallbacks"] for r in rows),
        "cand_guard_elapsed_ms_total": round(sum(r["cand_guard_elapsed_ms"] for r in rows), 3),
        "cand_ce_active_total": sum(r["cand_ce_active"] for r in rows),
        "cand_ce_reply_trials_total": sum(r["cand_ce_reply_trials"] for r in rows),
        "cand_ce_reply_switches_total": sum(r["cand_ce_reply_switches"] for r in rows),
        "cand_ce_root_comparisons_total": sum(r["cand_ce_root_comparisons"] for r in rows),
        "cand_ce_root_switches_total": sum(r["cand_ce_root_switches"] for r in rows),
        "cand_ce_counter_racks_total": sum(r["cand_ce_counter_racks"] for r in rows),
        "cand_ce_elapsed_ms_total": round(sum(r["cand_ce_elapsed_ms"] for r in rows), 3),
        "cand_ce_fallbacks_total": sum(r["cand_ce_fallbacks"] for r in rows),
        "ctrl_ce_active_total": sum(r["ctrl_ce_active"] for r in rows),
        "ctrl_ce_root_switches_total": sum(r["ctrl_ce_root_switches"] for r in rows),
        "cand_ba_eligible_total": sum(r["cand_ba_eligible"] for r in rows),
        "cand_ba_active_total": sum(r["cand_ba_active"] for r in rows),
        "cand_ba_fallbacks_total": sum(r["cand_ba_fallbacks"] for r in rows),
        "cand_ba_candidates_total": sum(r["cand_ba_candidates"] for r in rows),
        "cand_ba_instances_total": sum(r["cand_ba_instances"] for r in rows),
        "cand_ba_worlds_total": sum(r["cand_ba_worlds"] for r in rows),
        "cand_ba_draws_per_world_total": sum(r["cand_ba_draws_per_world"] for r in rows),
        "cand_ba_draw_samples_total": sum(r["cand_ba_draw_samples"] for r in rows),
        "cand_ba_changed_vs_native_total": sum(r["cand_ba_changed_vs_native"] for r in rows),
        "cand_ba_not_equity_top_total": sum(r["cand_ba_not_equity_top"] for r in rows),
        "cand_ba_guard_overrides_total": sum(r["cand_ba_guard_overrides"] for r in rows),
        "cand_ba_selected_residual_sum": round(sum(r["cand_ba_selected_residual_sum"] for r in rows), 6),
        "cand_ba_elapsed_ms_total": round(sum(r["cand_ba_elapsed_ms"] for r in rows), 3),
        "cand_ba_realized_bingos_total": sum(r["cand_ba_realized_bingos"] for r in rows),
        "ctrl_ba_realized_bingos_total": sum(r["ctrl_ba_realized_bingos"] for r in rows),
        "cand_mlmc_eligible_total": sum(r["cand_mlmc_eligible"] for r in rows),
        "cand_mlmc_active_total": sum(r["cand_mlmc_active"] for r in rows),
        "cand_mlmc_fallbacks_total": sum(r["cand_mlmc_fallbacks"] for r in rows),
        "cand_mlmc_candidates_total": sum(r["cand_mlmc_candidates"] for r in rows),
        "cand_mlmc_instances_total": sum(r["cand_mlmc_instances"] for r in rows),
        "cand_mlmc_level1_worlds_total": sum(r["cand_mlmc_level1_worlds"] for r in rows),
        "cand_mlmc_level2_worlds_total": sum(r["cand_mlmc_level2_worlds"] for r in rows),
        "cand_mlmc_changed_vs_native_total": sum(r["cand_mlmc_changed_vs_native"] for r in rows),
        "cand_mlmc_not_equity_top_total": sum(r["cand_mlmc_not_equity_top"] for r in rows),
        "cand_mlmc_guard_overrides_total": sum(r["cand_mlmc_guard_overrides"] for r in rows),
        "cand_mlmc_selected_value_sum": round(sum(r["cand_mlmc_selected_value_sum"] for r in rows), 6),
        "cand_mlmc_level1_ms_total": round(sum(r["cand_mlmc_level1_ms"] for r in rows), 3),
        "cand_mlmc_level2_ms_total": round(sum(r["cand_mlmc_level2_ms"] for r in rows), 3),
        "cand_mlmc_elapsed_ms_total": round(sum(r["cand_mlmc_elapsed_ms"] for r in rows), 3),
        "ctrl_mlmc_active_total": sum(r["ctrl_mlmc_active"] for r in rows),
        "ctrl_mlmc_changed_vs_native_total": sum(r["ctrl_mlmc_changed_vs_native"] for r in rows),
        "cand_g01_eligible_total": sum(r["cand_g01_eligible"] for r in rows),
        "cand_g01_active_total": sum(r["cand_g01_active"] for r in rows),
        "cand_g01_fallbacks_total": sum(r["cand_g01_fallbacks"] for r in rows),
        "cand_g01_other_available_total": sum(r["cand_g01_other_available"] for r in rows),
        "cand_g01_distinct_boards_total": sum(r["cand_g01_distinct_boards"] for r in rows),
        "cand_g01_switched_total": sum(r["cand_g01_switched"] for r in rows),
        "cand_g01_incumbent_reply_mean_sum": round(sum(r["cand_g01_incumbent_reply_mean_sum"] for r in rows), 6),
        "cand_g01_selected_reply_mean_sum": round(sum(r["cand_g01_selected_reply_mean_sum"] for r in rows), 6),
        "cand_g01_improvement_sum": round(sum(r["cand_g01_improvement_sum"] for r in rows), 6),
        "cand_g01_shrunk_improvement_sum": round(sum(r["cand_g01_shrunk_improvement_sum"] for r in rows), 6),
        "cand_g01_rack_draws_total": sum(r["cand_g01_rack_draws"] for r in rows),
        "cand_g01_elapsed_ms_total": round(sum(r["cand_g01_elapsed_ms"] for r in rows), 3),
        "cand_g01_opening_eligible_total": sum(r["cand_g01_opening_eligible"] for r in rows),
        "cand_g01_opening_switched_total": sum(r["cand_g01_opening_switched"] for r in rows),
        "cand_g01_subsequent_eligible_total": sum(r["cand_g01_subsequent_eligible"] for r in rows),
        "cand_g01_subsequent_switched_total": sum(r["cand_g01_subsequent_switched"] for r in rows),
        "cand_g01_switch_rate_eligible": (
            sum(r["cand_g01_switched"] for r in rows)
            / sum(r["cand_g01_eligible"] for r in rows)
            if sum(r["cand_g01_eligible"] for r in rows) else None
        ),
        "cand_g01_other_available_rate": (
            sum(r["cand_g01_other_available"] for r in rows)
            / sum(r["cand_g01_active"] for r in rows)
            if sum(r["cand_g01_active"] for r in rows) else None
        ),
        "ctrl_g01_active_total": sum(r["ctrl_g01_active"] for r in rows),
        "ctrl_g01_switched_total": sum(r["ctrl_g01_switched"] for r in rows),
        "g01_geometry": bool(args.g01_geometry),
        "cand_a101_eligible_total": sum(r["cand_a101_eligible"] for r in rows),
        "cand_a101_active_total": sum(r["cand_a101_active"] for r in rows),
        "cand_a101_fallbacks_total": sum(r["cand_a101_fallbacks"] for r in rows),
        "cand_a101_candidates_total": sum(r["cand_a101_candidates"] for r in rows),
        "cand_a101_changed_vs_native_total": sum(r["cand_a101_changed_vs_native"] for r in rows),
        "cand_a101_selected_not_equity_top_total": sum(r["cand_a101_selected_not_equity_top"] for r in rows),
        "cand_a101_score_guard_overrides_total": sum(r["cand_a101_score_guard_overrides"] for r in rows),
        "cand_a101_selected_model_score_sum": round(sum(r["cand_a101_selected_model_score_sum"] for r in rows), 6),
        "cand_a101_elapsed_ms_total": round(sum(r["cand_a101_elapsed_ms"] for r in rows), 3),
        "ctrl_a101_active_total": sum(r["ctrl_a101_active"] for r in rows),
        "ctrl_a101_changed_vs_native_total": sum(r["ctrl_a101_changed_vs_native"] for r in rows),
        "cand_a101_switch_rate_eligible": (
            sum(r["cand_a101_changed_vs_native"] for r in rows)
            / sum(r["cand_a101_active"] for r in rows)
            if sum(r["cand_a101_active"] for r in rows) else None
        ),
        "cand_a101_all_turn_coverage": (
            sum(r["cand_a101_changed_vs_native"] for r in rows)
            / sum(r["cand_decisions"] for r in rows)
            if sum(r["cand_decisions"] for r in rows) else None
        ),
        "a101_paired_advantage": bool(args.a101_paired_advantage),
        "cand_a102_eligible_total": sum(r["cand_a102_eligible"] for r in rows),
        "cand_a102_active_total": sum(r["cand_a102_active"] for r in rows),
        "cand_a102_fallbacks_total": sum(r["cand_a102_fallbacks"] for r in rows),
        "cand_a102_candidates_total": sum(r["cand_a102_candidates"] for r in rows),
        "cand_a102_changed_vs_native_total": sum(r["cand_a102_changed_vs_native"] for r in rows),
        "cand_a102_selected_not_equity_top_total": sum(r["cand_a102_selected_not_equity_top"] for r in rows),
        "cand_a102_score_guard_overrides_total": sum(r["cand_a102_score_guard_overrides"] for r in rows),
        "cand_a102_selected_model_score_sum": round(sum(r["cand_a102_selected_model_score_sum"] for r in rows), 6),
        "cand_a102_elapsed_ms_total": round(sum(r["cand_a102_elapsed_ms"] for r in rows), 3),
        "ctrl_a102_active_total": sum(r["ctrl_a102_active"] for r in rows),
        "ctrl_a102_changed_vs_native_total": sum(r["ctrl_a102_changed_vs_native"] for r in rows),
        "cand_a102_switch_rate_eligible": (
            sum(r["cand_a102_changed_vs_native"] for r in rows)
            / sum(r["cand_a102_active"] for r in rows)
            if sum(r["cand_a102_active"] for r in rows) else None
        ),
        "cand_a102_all_turn_coverage": (
            sum(r["cand_a102_changed_vs_native"] for r in rows)
            / sum(r["cand_decisions"] for r in rows)
            if sum(r["cand_decisions"] for r in rows) else None
        ),
        "a102_direct_match_equity": bool(args.a102_direct_match_equity),
        "cand_a104_eligible_total": sum(r["cand_a104_eligible"] for r in rows),
        "cand_a104_active_total": sum(r["cand_a104_active"] for r in rows),
        "cand_a104_fallbacks_total": sum(r["cand_a104_fallbacks"] for r in rows),
        "cand_a104_candidates_total": sum(r["cand_a104_candidates"] for r in rows),
        "cand_a104_changed_vs_native_total": sum(r["cand_a104_changed_vs_native"] for r in rows),
        "cand_a104_selected_not_equity_top_total": sum(r["cand_a104_selected_not_equity_top"] for r in rows),
        "cand_a104_score_guard_overrides_total": sum(r["cand_a104_score_guard_overrides"] for r in rows),
        "cand_a104_selected_model_score_sum": round(sum(r["cand_a104_selected_model_score_sum"] for r in rows), 6),
        "cand_a104_elapsed_ms_total": round(sum(r["cand_a104_elapsed_ms"] for r in rows), 3),
        "ctrl_a104_active_total": sum(r["ctrl_a104_active"] for r in rows),
        "ctrl_a104_changed_vs_native_total": sum(r["ctrl_a104_changed_vs_native"] for r in rows),
        "cand_a104_switch_rate_eligible": (
            sum(r["cand_a104_changed_vs_native"] for r in rows)
            / sum(r["cand_a104_active"] for r in rows)
            if sum(r["cand_a104_active"] for r in rows) else None
        ),
        "cand_a104_all_turn_coverage": (
            sum(r["cand_a104_changed_vs_native"] for r in rows)
            / sum(r["cand_decisions"] for r in rows)
            if sum(r["cand_decisions"] for r in rows) else None
        ),
        "a104_td_afterstate": bool(args.a104_td_afterstate),
        "cand_a105_eligible_total": sum(r["cand_a105_eligible"] for r in rows),
        "cand_a105_active_total": sum(r["cand_a105_active"] for r in rows),
        "cand_a105_fallbacks_total": sum(r["cand_a105_fallbacks"] for r in rows),
        "cand_a105_candidates_total": sum(r["cand_a105_candidates"] for r in rows),
        "cand_a105_changed_vs_native_total": sum(r["cand_a105_changed_vs_native"] for r in rows),
        "cand_a105_selected_not_equity_top_total": sum(r["cand_a105_selected_not_equity_top"] for r in rows),
        "cand_a105_score_guard_overrides_total": sum(r["cand_a105_score_guard_overrides"] for r in rows),
        "cand_a105_selected_model_score_sum": round(sum(r["cand_a105_selected_model_score_sum"] for r in rows), 6),
        "cand_a105_elapsed_ms_total": round(sum(r["cand_a105_elapsed_ms"] for r in rows), 3),
        "ctrl_a105_active_total": sum(r["ctrl_a105_active"] for r in rows),
        "ctrl_a105_changed_vs_native_total": sum(r["ctrl_a105_changed_vs_native"] for r in rows),
        "cand_a105_switch_rate_eligible": (
            sum(r["cand_a105_changed_vs_native"] for r in rows)
            / sum(r["cand_a105_active"] for r in rows)
            if sum(r["cand_a105_active"] for r in rows) else None
        ),
        "cand_a105_all_turn_coverage": (
            sum(r["cand_a105_changed_vs_native"] for r in rows)
            / sum(r["cand_decisions"] for r in rows)
            if sum(r["cand_decisions"] for r in rows) else None
        ),
        "a105_sparse_pairs": bool(args.a105_sparse_pairs),
        "cand_a106_eligible_total": sum(r["cand_a106_eligible"] for r in rows),
        "cand_a106_active_total": sum(r["cand_a106_active"] for r in rows),
        "cand_a106_fallbacks_total": sum(r["cand_a106_fallbacks"] for r in rows),
        "cand_a106_candidates_total": sum(r["cand_a106_candidates"] for r in rows),
        "cand_a106_changed_vs_native_total": sum(r["cand_a106_changed_vs_native"] for r in rows),
        "cand_a106_selected_not_equity_top_total": sum(r["cand_a106_selected_not_equity_top"] for r in rows),
        "cand_a106_score_guard_overrides_total": sum(r["cand_a106_score_guard_overrides"] for r in rows),
        "cand_a106_selected_model_score_sum": round(sum(r["cand_a106_selected_model_score_sum"] for r in rows), 6),
        "cand_a106_elapsed_ms_total": round(sum(r["cand_a106_elapsed_ms"] for r in rows), 3),
        "ctrl_a106_active_total": sum(r["ctrl_a106_active"] for r in rows),
        "ctrl_a106_changed_vs_native_total": sum(r["ctrl_a106_changed_vs_native"] for r in rows),
        "cand_a106_switch_rate_eligible": (
            sum(r["cand_a106_changed_vs_native"] for r in rows)
            / sum(r["cand_a106_active"] for r in rows)
            if sum(r["cand_a106_active"] for r in rows) else None
        ),
        "cand_a106_all_turn_coverage": (
            sum(r["cand_a106_changed_vs_native"] for r in rows)
            / sum(r["cand_decisions"] for r in rows)
            if sum(r["cand_decisions"] for r in rows) else None
        ),
        "a106_future_points": bool(args.a106_future_points),
        "cand_a107_eligible_total": sum(r["cand_a107_eligible"] for r in rows),
        "cand_a107_active_total": sum(r["cand_a107_active"] for r in rows),
        "cand_a107_fallbacks_total": sum(r["cand_a107_fallbacks"] for r in rows),
        "cand_a107_candidates_total": sum(r["cand_a107_candidates"] for r in rows),
        "cand_a107_changed_vs_native_total": sum(r["cand_a107_changed_vs_native"] for r in rows),
        "cand_a107_selected_not_equity_top_total": sum(r["cand_a107_selected_not_equity_top"] for r in rows),
        "cand_a107_score_guard_overrides_total": sum(r["cand_a107_score_guard_overrides"] for r in rows),
        "cand_a107_selected_model_score_sum": round(sum(r["cand_a107_selected_model_score_sum"] for r in rows), 6),
        "cand_a107_elapsed_ms_total": round(sum(r["cand_a107_elapsed_ms"] for r in rows), 3),
        "ctrl_a107_active_total": sum(r["ctrl_a107_active"] for r in rows),
        "ctrl_a107_changed_vs_native_total": sum(r["ctrl_a107_changed_vs_native"] for r in rows),
        "cand_a107_switch_rate_eligible": (
            sum(r["cand_a107_changed_vs_native"] for r in rows)
            / sum(r["cand_a107_active"] for r in rows)
            if sum(r["cand_a107_active"] for r in rows) else None
        ),
        "cand_a107_all_turn_coverage": (
            sum(r["cand_a107_changed_vs_native"] for r in rows)
            / sum(r["cand_decisions"] for r in rows)
            if sum(r["cand_decisions"] for r in rows) else None
        ),
        "a107_policy_distill": bool(args.a107_policy_distill),
        "cand_a133_eligible_total": sum(r["cand_a133_eligible"] for r in rows),
        "cand_a133_active_total": sum(r["cand_a133_active"] for r in rows),
        "cand_a133_fallbacks_total": sum(r["cand_a133_fallbacks"] for r in rows),
        "cand_a133_candidates_total": sum(r["cand_a133_candidates"] for r in rows),
        "cand_a133_changed_vs_native_total": sum(r["cand_a133_changed_vs_native"] for r in rows),
        "cand_a133_selected_not_equity_top_total": sum(r["cand_a133_selected_not_equity_top"] for r in rows),
        "cand_a133_score_guard_overrides_total": sum(r["cand_a133_score_guard_overrides"] for r in rows),
        "cand_a133_selected_model_score_sum": round(sum(r["cand_a133_selected_model_score_sum"] for r in rows), 6),
        "cand_a133_elapsed_ms_total": round(sum(r["cand_a133_elapsed_ms"] for r in rows), 3),
        "ctrl_a133_active_total": sum(r["ctrl_a133_active"] for r in rows),
        "ctrl_a133_changed_vs_native_total": sum(r["ctrl_a133_changed_vs_native"] for r in rows),
        "cand_a133_switch_rate_eligible": (
            sum(r["cand_a133_changed_vs_native"] for r in rows)
            / sum(r["cand_a133_active"] for r in rows)
            if sum(r["cand_a133_active"] for r in rows) else None
        ),
        "cand_a133_all_turn_coverage": (
            sum(r["cand_a133_changed_vs_native"] for r in rows)
            / sum(r["cand_decisions"] for r in rows)
            if sum(r["cand_decisions"] for r in rows) else None
        ),
        "a133_edge_migration": bool(args.a133_edge_migration),
        "cand_a141_eligible_total": sum(r["cand_a141_eligible"] for r in rows),
        "cand_a141_active_total": sum(r["cand_a141_active"] for r in rows),
        "cand_a141_fallbacks_total": sum(r["cand_a141_fallbacks"] for r in rows),
        "cand_a141_candidates_total": sum(r["cand_a141_candidates"] for r in rows),
        "cand_a141_changed_vs_native_total": sum(r["cand_a141_changed_vs_native"] for r in rows),
        "cand_a141_selected_not_equity_top_total": sum(r["cand_a141_selected_not_equity_top"] for r in rows),
        "cand_a141_score_guard_overrides_total": sum(r["cand_a141_score_guard_overrides"] for r in rows),
        "cand_a141_selected_model_score_sum": round(sum(r["cand_a141_selected_model_score_sum"] for r in rows), 6),
        "cand_a141_elapsed_ms_total": round(sum(r["cand_a141_elapsed_ms"] for r in rows), 3),
        "ctrl_a141_active_total": sum(r["ctrl_a141_active"] for r in rows),
        "ctrl_a141_changed_vs_native_total": sum(r["ctrl_a141_changed_vs_native"] for r in rows),
        "cand_a141_switch_rate_eligible": (
            sum(r["cand_a141_changed_vs_native"] for r in rows)
            / sum(r["cand_a141_active"] for r in rows)
            if sum(r["cand_a141_active"] for r in rows) else None
        ),
        "cand_a141_all_turn_coverage": (
            sum(r["cand_a141_changed_vs_native"] for r in rows)
            / sum(r["cand_decisions"] for r in rows)
            if sum(r["cand_decisions"] for r in rows) else None
        ),
        "a141_bingo_cost": bool(args.a141_bingo_cost),
        "cand_value104_eligible_total": sum(r["cand_value104_eligible"] for r in rows),
        "cand_value104_active_total": sum(r["cand_value104_active"] for r in rows),
        "cand_value104_fallbacks_total": sum(r["cand_value104_fallbacks"] for r in rows),
        "cand_value104_candidates_total": sum(r["cand_value104_candidates"] for r in rows),
        "cand_value104_changed_vs_native_total": sum(r["cand_value104_changed_vs_native"] for r in rows),
        "cand_value104_selected_not_equity_top_total": sum(r["cand_value104_selected_not_equity_top"] for r in rows),
        "cand_value104_score_guard_overrides_total": sum(r["cand_value104_score_guard_overrides"] for r in rows),
        "cand_value104_selected_model_score_sum": round(sum(r["cand_value104_selected_model_score_sum"] for r in rows), 6),
        "cand_value104_elapsed_ms_total": round(sum(r["cand_value104_elapsed_ms"] for r in rows), 3),
        "ctrl_value104_active_total": sum(r["ctrl_value104_active"] for r in rows),
        "ctrl_value104_changed_vs_native_total": sum(r["ctrl_value104_changed_vs_native"] for r in rows),
        "cand_value104_switch_rate_eligible": (
            sum(r["cand_value104_changed_vs_native"] for r in rows)
            / sum(r["cand_value104_active"] for r in rows)
            if sum(r["cand_value104_active"] for r in rows) else None
        ),
        "cand_value104_all_turn_coverage": (
            sum(r["cand_value104_changed_vs_native"] for r in rows)
            / sum(r["cand_decisions"] for r in rows)
            if sum(r["cand_decisions"] for r in rows) else None
        ),
        "value104_option_value": bool(args.value104_option_value),
        "cand_recovery111_eligible_total": sum(r["cand_recovery111_eligible"] for r in rows),
        "cand_recovery111_active_total": sum(r["cand_recovery111_active"] for r in rows),
        "cand_recovery111_fallbacks_total": sum(r["cand_recovery111_fallbacks"] for r in rows),
        "cand_recovery111_candidates_total": sum(r["cand_recovery111_candidates"] for r in rows),
        "cand_recovery111_changed_vs_native_total": sum(r["cand_recovery111_changed_vs_native"] for r in rows),
        "cand_recovery111_selected_not_equity_top_total": sum(r["cand_recovery111_selected_not_equity_top"] for r in rows),
        "cand_recovery111_score_guard_overrides_total": sum(r["cand_recovery111_score_guard_overrides"] for r in rows),
        "cand_recovery111_selected_model_score_sum": round(sum(r["cand_recovery111_selected_model_score_sum"] for r in rows), 6),
        "cand_recovery111_elapsed_ms_total": round(sum(r["cand_recovery111_elapsed_ms"] for r in rows), 3),
        "ctrl_recovery111_active_total": sum(r["ctrl_recovery111_active"] for r in rows),
        "ctrl_recovery111_changed_vs_native_total": sum(r["ctrl_recovery111_changed_vs_native"] for r in rows),
        "cand_recovery111_switch_rate_eligible": (
            sum(r["cand_recovery111_changed_vs_native"] for r in rows)
            / sum(r["cand_recovery111_active"] for r in rows)
            if sum(r["cand_recovery111_active"] for r in rows) else None
        ),
        "cand_recovery111_all_turn_coverage": (
            sum(r["cand_recovery111_changed_vs_native"] for r in rows)
            / sum(r["cand_decisions"] for r in rows)
            if sum(r["cand_decisions"] for r in rows) else None
        ),
        "recovery111_price": bool(args.recovery111_price),
        "cand_value109_eligible_total": sum(r["cand_value109_eligible"] for r in rows),
        "cand_value109_active_total": sum(r["cand_value109_active"] for r in rows),
        "cand_value109_fallbacks_total": sum(r["cand_value109_fallbacks"] for r in rows),
        "cand_value109_candidates_total": sum(r["cand_value109_candidates"] for r in rows),
        "cand_value109_changed_vs_native_total": sum(r["cand_value109_changed_vs_native"] for r in rows),
        "cand_value109_selected_not_equity_top_total": sum(r["cand_value109_selected_not_equity_top"] for r in rows),
        "cand_value109_score_guard_overrides_total": sum(r["cand_value109_score_guard_overrides"] for r in rows),
        "cand_value109_selected_model_score_sum": round(sum(r["cand_value109_selected_model_score_sum"] for r in rows), 6),
        "cand_value109_elapsed_ms_total": round(sum(r["cand_value109_elapsed_ms"] for r in rows), 3),
        "ctrl_value109_active_total": sum(r["ctrl_value109_active"] for r in rows),
        "ctrl_value109_changed_vs_native_total": sum(r["ctrl_value109_changed_vs_native"] for r in rows),
        "cand_value109_switch_rate_eligible": (
            sum(r["cand_value109_changed_vs_native"] for r in rows)
            / sum(r["cand_value109_active"] for r in rows)
            if sum(r["cand_value109_active"] for r in rows) else None
        ),
        "cand_value109_all_turn_coverage": (
            sum(r["cand_value109_changed_vs_native"] for r in rows)
            / sum(r["cand_decisions"] for r in rows)
            if sum(r["cand_decisions"] for r in rows) else None
        ),
        "value109_event_hazards": bool(args.value109_event_hazards),
        "cand_recovery112_eligible_total": sum(r["cand_recovery112_eligible"] for r in rows),
        "cand_recovery112_active_total": sum(r["cand_recovery112_active"] for r in rows),
        "cand_recovery112_fallbacks_total": sum(r["cand_recovery112_fallbacks"] for r in rows),
        "cand_recovery112_candidates_total": sum(r["cand_recovery112_candidates"] for r in rows),
        "cand_recovery112_changed_vs_native_total": sum(r["cand_recovery112_changed_vs_native"] for r in rows),
        "cand_recovery112_selected_not_equity_top_total": sum(r["cand_recovery112_selected_not_equity_top"] for r in rows),
        "cand_recovery112_score_guard_overrides_total": sum(r["cand_recovery112_score_guard_overrides"] for r in rows),
        "cand_recovery112_selected_model_score_sum": round(sum(r["cand_recovery112_selected_model_score_sum"] for r in rows), 6),
        "cand_recovery112_elapsed_ms_total": round(sum(r["cand_recovery112_elapsed_ms"] for r in rows), 3),
        "ctrl_recovery112_active_total": sum(r["ctrl_recovery112_active"] for r in rows),
        "ctrl_recovery112_changed_vs_native_total": sum(r["ctrl_recovery112_changed_vs_native"] for r in rows),
        "cand_recovery112_switch_rate_eligible": (
            sum(r["cand_recovery112_changed_vs_native"] for r in rows)
            / sum(r["cand_recovery112_active"] for r in rows)
            if sum(r["cand_recovery112_active"] for r in rows) else None
        ),
        "cand_recovery112_all_turn_coverage": (
            sum(r["cand_recovery112_changed_vs_native"] for r in rows)
            / sum(r["cand_decisions"] for r in rows)
            if sum(r["cand_decisions"] for r in rows) else None
        ),
        "recovery112_dupclear": bool(args.recovery112_dupclear),
        "cand_mlmc_switch_rate_eligible": (
            sum(r["cand_mlmc_changed_vs_native"] for r in rows)
            / sum(r["cand_mlmc_active"] for r in rows)
            if sum(r["cand_mlmc_active"] for r in rows) else None
        ),
        "cand_mlmc_all_turn_coverage": (
            sum(r["cand_mlmc_changed_vs_native"] for r in rows)
            / sum(r["cand_decisions"] for r in rows)
            if sum(r["cand_decisions"] for r in rows) else None
        ),
        "mlmc_turn_pair": bool(args.mlmc_turn_pair),
        "cand_ba_switch_rate_eligible": (
            sum(r["cand_ba_changed_vs_native"] for r in rows)
            / sum(r["cand_ba_active"] for r in rows)
            if sum(r["cand_ba_active"] for r in rows) else None
        ),
        "cand_ba_all_turn_coverage": (
            sum(r["cand_ba_changed_vs_native"] for r in rows)
            / sum(r["cand_decisions"] for r in rows)
            if sum(r["cand_decisions"] for r in rows) else None
        ),
        "bingo_access": bool(args.bingo_access),
        "cand_ce_root_switch_rate_eligible": (
            sum(r["cand_ce_root_switches"] for r in rows)
            / sum(r["cand_ce_root_comparisons"] for r in rows)
            if sum(r["cand_ce_root_comparisons"] for r in rows) else None
        ),
        "cand_ce_all_turn_coverage": (
            sum(r["cand_ce_root_switches"] for r in rows)
            / sum(r["cand_decisions"] for r in rows)
            if sum(r["cand_decisions"] for r in rows) else None
        ),
        "cand_ce_reply_switch_rate": (
            sum(r["cand_ce_reply_switches"] for r in rows)
            / sum(r["cand_ce_reply_trials"] for r in rows)
            if sum(r["cand_ce_reply_trials"] for r in rows) else None
        ),
        "counter_exposure": bool(args.counter_exposure),
        "learned_guard": bool(args.learned_guard),
        "shrink": args.shrink,
        "same_rack_correction": bool(args.same_rack_correction),
        "max_overrun_ms": max(r["overrun_max"] for r in rows),
        "ctrl_total_game_wall_s": round(sum(r["ctrl_wall"] for r in rows), 1),
        "cand_total_game_wall_s": round(sum(r["cand_wall"] for r in rows), 1),
        "deadline_ms": args.deadline_ms,
        "reserve_ms": args.reserve_ms,
        "worlds": args.worlds,
        "min_bag": args.min_bag,
        "chunk_clusters": args.chunk_clusters,
        "base_seed": args.base_seed,
        "official_seeds_used": False,
        "strength_inference_permitted": False,
    }
    (args.out / "summary.json").write_text(json.dumps({"summary": summary, "rows": rows}, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


def main():
    args = parse_args(); args.out.mkdir(parents=True, exist_ok=True)
    chunks = []; off = 0
    while off < args.clusters:
        cnt = min(args.chunk_clusters, args.clusters - off); chunks.append((args.base_seed + off, cnt)); off += cnt
    tasks = [(arm, start, count) for (start, count) in chunks for arm in ("control", "candidate")]
    print(f"tasks={len(tasks)} workers={args.workers} deadline_ms={args.deadline_ms}", flush=True)
    results = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for fut in as_completed([pool.submit(run_task, args, *t) for t in tasks]):
            res = fut.result(); results.append(res); print(json.dumps(res), flush=True)
    if any(r["status"] not in (0, "exists") for r in results):
        raise SystemExit(1)
    aggregate(args)


if __name__ == "__main__":
    main()
