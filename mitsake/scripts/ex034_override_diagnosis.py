"""EX-034: diagnose stored EX-033 overrides. Does not play games."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.ex031_stage_margin import (
    BOOTSTRAP_DRAWS,
    champion_defaults_ok,
    cluster_mean_interval,
    interpolated_percentile,
    leave_one_out_sensitive,
    primary_rows,
)

BOOTSTRAP_SEED = 20261631
SOURCE = AI_VAULT_ROOT / "experiments" / "EX-033_stage_margin_main_2026-10-14.json"
OUT = AI_VAULT_ROOT / "experiments" / "EX-034_override_diagnosis_2026-10-14.json"


def _mean(values: list[float]) -> float | None:
    if not values:
        return None
    return sum(values) / len(values)


def _percentiles(values: list[float]) -> dict:
    if not values:
        return {}
    ordered = sorted(values)
    return {
        key: interpolated_percentile(ordered, probability)
        for key, probability in (("p10", 0.10), ("p25", 0.25), ("p50", 0.50), ("p75", 0.75), ("p90", 0.90))
    }


def negative_mass(rows: list[dict]) -> float:
    return sum(min(float(row["margin"]), 0.0) for row in rows)


def position_concentration(rows: list[dict]) -> dict:
    negative = [row for row in rows if float(row["margin"]) < 0]
    mass = negative_mass(negative)
    if not negative or mass == 0:
        return {"n_negative": len(negative), "k": 0, "share": None, "label": "NONE"}
    k = max(1, math.ceil(0.10 * len(negative)))
    worst = sorted(negative, key=lambda row: float(row["margin"]))[:k]
    share = negative_mass(worst) / mass
    return {
        "n_negative": len(negative),
        "k": k,
        "share": share,
        "label": "CONCENTRATED" if share >= 0.50 else "SPREAD",
    }


def game_concentration(rows: list[dict]) -> dict:
    mass = negative_mass(rows)
    if mass == 0:
        return {"share": None, "label": "NONE", "game_index": None}
    by_game: dict[int, float] = {}
    for row in rows:
        by_game[int(row["game_index"])] = by_game.get(int(row["game_index"]), 0.0) + min(float(row["margin"]), 0.0)
    game_index, game_mass = min(by_game.items(), key=lambda item: item[1])
    share = game_mass / mass
    return {
        "game_index": game_index,
        "share": share,
        "label": "CONCENTRATED" if share >= 0.50 else "SPREAD",
    }


def component_deltas(row: dict) -> dict:
    score = float(row["search_score"]) - float(row["heuristic_score"])
    leave = None
    if row.get("search_leave") is not None and row.get("heuristic_leave") is not None:
        leave = float(row["search_leave"]) - float(row["heuristic_leave"])
    exposure = None
    if row.get("search_exposure") is not None and row.get("heuristic_exposure") is not None:
        exposure = float(row["search_exposure"]) - float(row["heuristic_exposure"])
    contributions = {"score": score}
    if leave is not None:
        contributions["leave"] = leave
    if exposure is not None:
        contributions["exposure"] = -exposure
    positive = {name: value for name, value in contributions.items() if value > 0}
    if not positive:
        favoring = "STORED_TERMS_OPPOSE"
    else:
        favoring = max(positive.items(), key=lambda item: (item[1], {"score": 2, "leave": 1, "exposure": 0}[item[0]]))[0]
    return {
        "score_delta": score,
        "leave_delta": leave,
        "exposure_delta": exposure,
        "favoring_term": favoring,
        "predicted_reply_paired": None,
    }


def _interval(rows: list[dict], key: str = "margin") -> dict:
    return cluster_mean_interval(rows, seed=BOOTSTRAP_SEED, draws=BOOTSTRAP_DRAWS, value_key=key)


def score_sacrifice_gate(harmful: list[dict]) -> dict:
    flagged = []
    for row in harmful:
        copy = dict(row)
        copy["score_down"] = 1.0 if float(row["search_score"]) < float(row["heuristic_score"]) else 0.0
        flagged.append(copy)
    fraction = _mean([row["score_down"] for row in flagged])
    interval = _interval(flagged, "score_down")
    ci = interval["ci95"]
    passed = (
        fraction is not None
        and fraction >= 0.60
        and ci is not None
        and ci[0] > 0.50
    )
    return {"fraction": fraction, "ci95": ci, "passed": passed, "n": len(harmful)}


def exploratory_rule_margin(rows: list[dict]) -> list[dict]:
    """Reject an override only when search's immediate score is strictly lower."""
    scored = []
    for row in rows:
        copy = dict(row)
        reject = bool(row.get("override")) and float(row["search_score"]) < float(row["heuristic_score"])
        copy["policy_margin"] = 0.0 if reject or not row.get("override") else float(row["margin"])
        copy["rejected_override"] = reject
        scored.append(copy)
    return scored


def analyze(rows: list[dict]) -> dict:
    selected = primary_rows(rows)
    agreements = [row for row in selected if not row.get("override")]
    disagreements = [row for row in selected if row.get("override")]
    for row in disagreements:
        row.update(component_deltas(row))
    agreement_rows = []
    for row in selected:
        marked = dict(row)
        marked["agree"] = 0.0 if row.get("override") else 1.0
        agreement_rows.append(marked)
    disagreement_values = [float(row["margin"]) for row in disagreements]
    harmful = [row for row in disagreements if float(row["margin"]) < 0]
    helpful = [row for row in disagreements if float(row["margin"]) > 0]
    groups: dict[str, list[dict]] = {}
    for row in disagreements:
        groups.setdefault(row["favoring_term"], []).append(row)
    gate = score_sacrifice_gate(harmful)
    rule = None
    if gate["passed"]:
        scored = exploratory_rule_margin(selected)
        rule_interval = _interval(scored, "policy_margin")
        rule = {
            "name": "keep_heuristic_when_search_score_is_lower",
            "status": "EXPLORATORY",
            "confirmed": False,
            "rejected_overrides": sum(1 for row in scored if row["rejected_override"]),
            "mean": rule_interval["mean"],
            "ci95": rule_interval["ci95"],
            "sensitivity": leave_one_out_sensitive(
                [{"game_index": row["game_index"], "margin": row["policy_margin"]} for row in scored]
            ),
        }
    else:
        rule = {"name": None, "status": "NO_RULE", "confirmed": False}
    return {
        "positions": len(selected),
        "games": len({int(row["game_index"]) for row in selected}),
        "agreements": len(agreements),
        "disagreements": len(disagreements),
        "agreement": _interval(agreement_rows, "agree"),
        "disagreement_margin": {
            **_interval(disagreements),
            "median": None if not disagreement_values else interpolated_percentile(sorted(disagreement_values), 0.50),
            "percentiles": _percentiles(disagreement_values),
            "sensitivity": leave_one_out_sensitive(disagreements),
        },
        "position_concentration": position_concentration(disagreements),
        "game_concentration": game_concentration(disagreements),
        "components": {
            "predicted_reply_paired": "unavailable",
            "groups": {
                name: {
                    "n": len(items),
                    "games": len({int(row["game_index"]) for row in items}),
                    "mean_margin": _mean([float(row["margin"]) for row in items]),
                    "mean_score_delta": _mean([float(row["score_delta"]) for row in items]),
                    "mean_leave_delta": _mean([float(row["leave_delta"]) for row in items if row["leave_delta"] is not None]),
                    "mean_exposure_delta": _mean(
                        [float(row["exposure_delta"]) for row in items if row["exposure_delta"] is not None]
                    ),
                }
                for name, items in sorted(groups.items())
            },
            "harmful_score_down": gate,
            "note": "Groups describe stored differences. They are not causes.",
        },
        "exploratory_rule": rule,
        "champion_change_authorized": False,
        "held_out_ran": False,
    }


def main() -> None:
    if not champion_defaults_ok():
        raise SystemExit("champion defaults changed; refusing to summarize")
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")
    payload = json.loads(SOURCE.read_text(encoding="utf-8"))
    summary = analyze(payload["positions"])
    summary["experiment"] = "EX-034"
    summary["source"] = str(SOURCE.relative_to(ROOT)).replace("\\", "/")
    summary["bootstrap_seed"] = BOOTSTRAP_SEED
    summary["champion_defaults_ok"] = True
    OUT.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    rule = summary["exploratory_rule"]
    print(json.dumps({
        "positions": summary["positions"],
        "games": summary["games"],
        "agreement_rate": summary["agreement"]["mean"],
        "agreement_ci": summary["agreement"]["ci95"],
        "disagreements": summary["disagreements"],
        "disagreement_mean": summary["disagreement_margin"]["mean"],
        "disagreement_ci": summary["disagreement_margin"]["ci95"],
        "position_concentration": summary["position_concentration"],
        "game_concentration": summary["game_concentration"],
        "groups": {name: item["n"] for name, item in summary["components"]["groups"].items()},
        "rule": rule["status"],
    }, indent=2))


if __name__ == "__main__":
    main()
