"""Hash-checked independent analysis for M637 public paired-world diagnostics."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
FREEZE = EXP / "M-637_implementation_freeze.json"
COHORT = EXP / "M-637_public_state_cohort.json"
COHORT_FREEZE = EXP / "M-637_cohort_freeze.json"
VALUES = EXP / "M-637_legal_world_values.jsonl"
MANIFEST = EXP / "M-637_collection_manifest.json"
RESULT = EXP / "M-637_analysis.json"
ROOT_COUNT = 4
WORLDS = 32
BOOTSTRAPS = 20_000
BOOTSTRAP_SEED = 63750001


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if RESULT.exists():
        raise SystemExit("refusing to overwrite M637 analysis")
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    cohort_freeze = json.loads(COHORT_FREEZE.read_text(encoding="utf-8"))
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    frozen_analyzer = next((x for x in freeze["inputs"]
                            if x["path"].endswith("m637_analyze_legal_world_covariance.py")), None)
    if frozen_analyzer is None or frozen_analyzer["sha256"] != sha(Path(__file__).resolve()):
        raise SystemExit("M637 analyzer differs from frozen implementation")
    if cohort.get("status") != "READY_TO_FREEZE" or cohort_freeze.get("cohort_sha256") != sha(COHORT):
        raise SystemExit("M637 cohort is not frozen/eligible")
    if manifest.get("status") != "COMPLETE":
        raise SystemExit("M637 collection/evaluation manifest is incomplete")
    if manifest["values"]["sha256"] != sha(VALUES):
        raise SystemExit("M637 values hash mismatch")
    if manifest["implementation_freeze_sha256"] != sha(FREEZE):
        raise SystemExit("M637 implementation freeze hash mismatch")
    if manifest["cohort_sha256"] != sha(COHORT):
        raise SystemExit("M637 cohort hash mismatch")

    public_forbidden = {"actual_rack", "opponent_rack", "true_rack", "bag_order", "hidden_rack"}
    if any(public_forbidden.intersection(state.keys()) for state in cohort["states"]):
        raise SystemExit("M637 public cohort contains a forbidden hidden-state field")
    rows = [json.loads(line) for line in VALUES.read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(rows) != len(cohort["states"]) or manifest["states_evaluated"] != len(rows):
        raise SystemExit("M637 value rows do not match frozen state cohort")

    state_results = []
    game_to_state_indices: dict[int, list[int]] = {}
    for index, row in enumerate(rows):
        if len(row["paired"]) != WORLDS or len(row["independent"]) != WORLDS * ROOT_COUNT:
            raise SystemExit(f"M637 world count mismatch in state {index}")
        paired = np.zeros((WORLDS, ROOT_COUNT), dtype=np.float64)
        p_by_world = {}
        for world in row["paired"]:
            wid = int(world["world_id"])
            if not 0 <= wid < WORLDS or len(world["values"]) != ROOT_COUNT:
                raise SystemExit(f"bad paired world row in state {index}")
            if world["rack_seed"] != 63720001 + index * 1000 + wid * 10 \
                    or world["evaluator_seed"] != 63740001 + index * 1000 + wid * 10:
                raise SystemExit("paired world seed derivation mismatch")
            p_by_world[wid] = world
            paired[wid] = world["values"]
        if set(p_by_world) != set(range(WORLDS)):
            raise SystemExit(f"missing paired world IDs in state {index}")

        independent = np.full((WORLDS, ROOT_COUNT), np.nan, dtype=np.float64)
        ids = []
        rack_seeds = set()
        eval_seeds = set()
        for item in row["independent"]:
            arm = int(item["arm"])
            wid = int(item["world_id"])
            if not (0 <= arm < ROOT_COUNT and 0 <= wid < WORLDS):
                raise SystemExit("invalid independent sample index")
            if not np.isnan(independent[wid, arm]):
                raise SystemExit("duplicate independent sample")
            independent[wid, arm] = float(item["value"])
            ids.append(int(item["independent_world_id"]))
            rack_seeds.add(int(item["rack_seed"]))
            eval_seeds.add(int(item["evaluator_seed"]))
        if len(set(ids)) != WORLDS * ROOT_COUNT or len(rack_seeds) != WORLDS * ROOT_COUNT \
                or len(eval_seeds) != WORLDS * ROOT_COUNT or not np.isfinite(independent).all():
            raise SystemExit("independent world identities are not unique/complete")

        pair_rows = []
        for i in range(ROOT_COUNT):
            for j in range(i + 1, ROOT_COUNT):
                paired_var = float(np.var(paired[:, i] - paired[:, j], ddof=1))
                independent_var = float(np.var(independent[:, i], ddof=1) + np.var(independent[:, j], ddof=1))
                ratio = paired_var / independent_var if independent_var > 0.0 else None
                pair_rows.append({"rank_i": i + 1, "rank_j": j + 1,
                                  "paired_difference_variance": paired_var,
                                  "independent_difference_variance": independent_var,
                                  "variance_ratio": ratio})
        ratios = [x["variance_ratio"] for x in pair_rows if x["variance_ratio"] is not None]
        covariance = np.cov(paired, rowvar=False, ddof=1).tolist()
        state_summary = {
            "state_index": index, "seed": row["seed"], "phase": row["phase"],
            "bag_count": row["bag_count"], "game_index": row["game_index"],
            "median_pair_variance_ratio": float(np.median(ratios)),
            "any_positive_pair_covariance": bool(any(covariance[i][j] > 0.0
                                                      for i in range(ROOT_COUNT) for j in range(i + 1, ROOT_COUNT))),
            "paired_covariance_matrix": covariance,
            "pairwise": pair_rows,
        }
        state_results.append(state_summary)
        game_to_state_indices.setdefault(int(row["seed"]), []).append(index)

    rng = np.random.default_rng(BOOTSTRAP_SEED)
    game_ids = sorted(game_to_state_indices)
    state_medians = np.array([x["median_pair_variance_ratio"] for x in state_results])
    bootstrap = np.empty(BOOTSTRAPS, dtype=np.float64)
    for b in range(BOOTSTRAPS):
        sampled_games = rng.choice(game_ids, size=len(game_ids), replace=True)
        values = [state_results[i]["median_pair_variance_ratio"]
                  for game in sampled_games for i in game_to_state_indices[int(game)]]
        bootstrap[b] = np.median(values)
    ci = np.quantile(bootstrap, [0.025, 0.975], method="linear").tolist()
    below_state_fraction = float(np.mean(state_medians < 1.0))
    overall_median = float(np.median(state_medians))
    transfer_gate = below_state_fraction >= 0.60 and ci[1] < 1.0
    positive_fraction = float(np.mean([s["any_positive_pair_covariance"] for s in state_results]))
    result = {
        "experiment_id": "M-637", "status": "COMPLETE",
        "implementation_freeze_sha256": sha(FREEZE), "cohort_sha256": sha(COHORT),
        "values_sha256": sha(VALUES), "bootstrap_seed": BOOTSTRAP_SEED,
        "bootstrap_replicates": BOOTSTRAPS, "state_count": len(rows),
        "game_count": len(game_ids), "overall_state_median_variance_ratio": overall_median,
        "game_cluster_bootstrap_95_ci": [float(ci[0]), float(ci[1])],
        "state_groups_with_median_ratio_below_1_fraction": below_state_fraction,
        "state_groups_with_any_positive_root_covariance_fraction": positive_fraction,
        "transfer_gate": bool(transfer_gate), "states": state_results,
        "interpretation_limit": "Legal-state depth-2 return covariance diagnostic only; not move accuracy, full-game strength, or authorization to alter production search.",
    }
    RESULT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"result": str(RESULT.relative_to(ROOT)), "sha256": sha(RESULT),
                      "transfer_gate": transfer_gate, "median_ratio": overall_median,
                      "ci95": ci, "state_fraction_below_1": below_state_fraction,
                      "positive_covariance_state_fraction": positive_fraction}, indent=2))


if __name__ == "__main__":
    main()
