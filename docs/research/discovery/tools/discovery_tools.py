#!/usr/bin/env python3
"""Deterministic local tools for interdisciplinary research discovery.

Stdlib only. No network calls, no LLM calls, no writes unless a subcommand
explicitly says otherwise. All commands print JSON to stdout.

Subcommands
-----------
triggers          Scan docs/research/EXPERIMENTS.jsonl for event-triggered
                  stagnation signals (read-only; never interrupts a running job).
validate-proposal Validate a first-principles/transfer proposal JSON
                  (stage-proportional; --stage exploration|mechanism_development|
                  confirmation; default strict confirmation).
bayes             Exact rational Bayesian posterior over finite hypotheses.
ev                Expected value and lower-tail CVaR of finite payoff
                  distributions; selects the best expected-value action.
evsi              Exact value of sample information for a finite decision
                  problem with a signal channel.
transfer-search   Keyword search over the local transfer library JSONL.

Examples
--------
python docs/research/discovery/tools/discovery_tools.py triggers --json
python docs/research/discovery/tools/discovery_tools.py bayes --file problem.json
python docs/research/discovery/tools/discovery_tools.py transfer-search --query "ranking selection"
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parents[4] if len(Path(__file__).resolve().parents) > 4 else Path(__file__).resolve().parents[3]
DEFAULT_EXPERIMENTS = Path(__file__).resolve().parents[2] / "EXPERIMENTS.jsonl"
DEFAULT_LIBRARY = Path(__file__).resolve().parent.parent / "transfer_library.jsonl"


class ToolError(ValueError):
    """User-facing deterministic validation error."""


# ---------------------------------------------------------------------------
# JSONL and rational-number helpers
# ---------------------------------------------------------------------------

def iter_json_objects(text: str) -> tuple[list[dict[str, Any]], list[str]]:
    """Decode concatenated/partial JSONL objects, preserving parse issues."""
    objects: list[dict[str, Any]] = []
    issues: list[str] = []
    decoded = json.JSONDecoder()
    i = 0
    n = len(text)
    line_no = 1
    while i < n:
        ch = text[i]
        if ch.isspace():
            if ch == "\n":
                line_no += 1
            i += 1
            continue
        try:
            obj, end = decoded.raw_decode(text, i)
            if isinstance(obj, dict):
                objects.append(obj)
            else:
                issues.append(f"line {line_no}: ignored non-object JSON")
            line_no += text.count("\n", i, end)
            i = end
        except json.JSONDecodeError as exc:
            nl = text.find("\n", i)
            issues.append(f"line {line_no}: malformed JSON ({exc.msg})")
            i = n if nl < 0 else nl + 1
            line_no += 1
    return objects, issues


def frac(value: Any, label: str = "number") -> Fraction:
    """Parse a finite rational from int/float/decimal string."""
    if isinstance(value, bool) or value is None:
        raise ToolError(f"{label} must be a number")
    if isinstance(value, Fraction):
        return value
    if isinstance(value, int):
        return Fraction(value)
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ToolError(f"{label} must be finite")
        # use the shortest decimal representation intended by JSON
        return Fraction(str(value))
    if isinstance(value, str):
        s = value.strip()
        if not s:
            raise ToolError(f"{label} must be non-empty")
        try:
            return Fraction(s)
        except (ValueError, ZeroDivisionError) as exc:
            raise ToolError(f"{label} is not rational: {value!r}") from exc
    raise ToolError(f"{label} must be a number or numeric string")


def fstr(x: Fraction) -> str:
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def jnum(x: Fraction) -> dict[str, Any]:
    return {"exact": fstr(x), "float": float(x)}


def require_map(obj: Any, label: str) -> dict[str, Any]:
    if not isinstance(obj, dict):
        raise ToolError(f"{label} must be an object")
    return obj


def probability_map(raw: Any, label: str, expected: Iterable[str] | None = None) -> dict[str, Fraction]:
    m = require_map(raw, label)
    out: dict[str, Fraction] = {}
    for k, v in m.items():
        p = frac(v, f"{label}[{k!r}]")
        if p < 0:
            raise ToolError(f"{label}[{k!r}] must be >= 0")
        out[str(k)] = p
    if expected is not None:
        missing = set(expected) - set(out)
        if missing:
            raise ToolError(f"{label} missing keys: {sorted(missing)}")
    total = sum(out.values(), Fraction(0))
    if total <= 0:
        raise ToolError(f"{label} total must be > 0")
    return out


def normalise(weights: dict[str, Fraction], label: str) -> dict[str, Fraction]:
    total = sum(weights.values(), Fraction(0))
    if total <= 0:
        raise ToolError(f"{label} has zero total mass")
    return {k: v / total for k, v in weights.items()}


# ---------------------------------------------------------------------------
# Outcome classification and direction inference for stagnation detection
# ---------------------------------------------------------------------------

EVALUATED = {"accepted", "pending_validation", "no_advance"}


def classify_outcome(text: Any) -> str:
    t = str(text or "").lower().strip()
    if not t:
        return "unrecorded"
    # Infrastructure / integrity stops are not strength evidence.
    if any(k in t for k in (
        "integrity stop", "infrastructure failure",
        "aborted", "blocked /", "registered cohort infeasible",
    )):
        return "invalid_or_aborted"
    # Pending confirmation must be checked before generic "pass" / "no adoption".
    if any(k in t for k in (
        "screen gate passed", "screen passed", "confirmation only",
        "confirmation required", "advance to confirmation",
        "pending validation",
    )):
        return "pending_validation"
    if any(k in t for k in (
        "confirmation gate failed", "screen gate failed", "gate failed",
        "no advance", "no gain", "did not replicate", "not supported",
        "failed to advance", "regressed", "rejected",
    )):
        return "no_advance"
    if any(k in t for k in ("accepted", "adopted", "promoted")) and not any(
        k in t for k in ("no adoption", "no default", "not accepted", "not adopted")
    ):
        return "accepted"
    if "inconclusive" in t:
        return "inconclusive"
    if any(k in t for k in (
        "diagnostic", "postmortem", "retrospective", "feasibility",
        "activation", "preflight", "verification", "audit", "observational",
        "protocol identity", "integrity defect demonstrated", "failure mode",
        "integrity defect",
    )):
        return "diagnostic"
    return "other"


DIRECTION_RULES: list[tuple[str, str]] = [
    ("paired_sampling", r"common[-_ ]rack|paired[-_ ]trial|trial[-_ ]sampling|pair[-_ ]trial|paired sample|common random|\bcrn\b|shared[-_ ]prefix"),
    ("depth2_search", r"depth[-_ ]?2|\bd2\b|full depth|focused depth"),
    ("trial_budget", r"6x16|16 trials|16x|trial budget|trials\s*=\s*8|trials\s*=\s*16|6\s*x\s*16"),
    ("opponent_leave", r"opponent[-_ ]leave|opponent leave"),
    ("canonical_order", r"canonical.*unseen|unseen.*order|deterministic.*order|hidden.*order"),
    ("endgame", r"endgame|bag[-_ ]empty|pre[-_ ]endgame|rackout|witness|bag[-_ ]zero"),
    ("spatial_learned_proposal", r"spatial|contrastive|log[-_ ]likelihood|predictor|teacher|learned|proposal"),
    ("candidate_width", r"top[-_ ]12|candidate support|candidates?\s+12|candidate.*width|equity.*floor|lead_floor|candidate.*pool|score.*root|root.*replacement|root[-_ ]error"),
    ("leave_or_utility", r"leave|utility|equity.*eval|evaluation function|refill"),
    ("sampling_or_variance", r"sampling|variance|monte carlo|rollout|particle|determiniz|sampling gap|multifidelity|regret racing"),
]


def infer_direction(record: dict[str, Any]) -> tuple[str, str]:
    """Infer a coarse mechanism family and the matching text excerpt."""
    parts = [record.get("mechanism"), record.get("hypothesis"), record.get("config")]
    text = " | ".join(str(p or "") for p in parts).lower()
    for name, pattern in DIRECTION_RULES:
        m = re.search(pattern, text)
        if m:
            return name, m.group(0)
    return "unspecified", ""


def parse_metric(metrics: Any, keys: tuple[str, ...]) -> float | None:
    if not isinstance(metrics, dict):
        return None
    for key in keys:
        val = metrics.get(key)
        if isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(float(val)):
            return float(val)
    return None


def normalise_experiment(record: dict[str, Any]) -> dict[str, Any]:
    exp = record.get("experiment") or record.get("id") or record.get("experiment_id")
    outcome = record.get("outcome")
    cls = classify_outcome(outcome)
    direction, matched = infer_direction(record)
    metrics = record.get("metrics") if isinstance(record.get("metrics"), dict) else {}
    delta_mp = parse_metric(metrics, ("delta_mp", "mean_mp_delta", "mp_delta"))
    ci = metrics.get("mp_ci95") if isinstance(metrics.get("mp_ci95"), list) else metrics.get("ci95")
    return {
        "id": str(exp) if exp is not None else None,
        "date": record.get("date"),
        "direction": direction,
        "direction_match": matched,
        "outcome_class": cls,
        "outcome": outcome,
        "delta_mp": delta_mp,
        "mp_ci95": ci if isinstance(ci, list) and len(ci) == 2 else None,
        "next_action": record.get("next_action"),
        "artifact": record.get("artifact"),
    }


def scan_triggers(records: list[dict[str, Any]], *, window: int = 10,
                  no_advance_streak: int = 3,
                  concentration_threshold: float = 0.6,
                  nonreplication_count: int = 2,
                  closed_direction_count: int = 2) -> dict[str, Any]:
    """Compute event-triggered strategic reconsideration signals.

    Triggers do not restart sessions or interrupt active experiments. They are
    evidence that the next safe research boundary should include a bounded
    divergent/strategic reconsideration pass.
    """
    norm = [normalise_experiment(r) for r in records]
    evaluated = [n for n in norm if n["outcome_class"] in EVALUATED]
    recent = evaluated[-window:] if window > 0 else evaluated
    triggers: list[dict[str, Any]] = []

    # 1. No newly accepted improvement in recent evaluated experiments.
    if recent and all(n["outcome_class"] != "accepted" for n in recent):
        triggers.append({
            "id": "no_accepted_in_window",
            "severity": "high" if len(recent) >= 6 else "medium",
            "evidence": f"0 accepted in last {len(recent)} evaluated records "
                        f"({recent[0]['id']}..{recent[-1]['id']})",
            "recommendation": "At the next safe boundary, run a bounded strategic reconsideration: "
                              "challenge the dominant representation/assumptions and consider a distinct family.",
        })

    # 2. Consecutive no-advance outcomes at the end of the evaluated sequence.
    streak = 0
    streak_ids: list[str] = []
    for n in reversed(evaluated):
        if n["outcome_class"] == "no_advance":
            streak += 1
            streak_ids.append(str(n["id"]))
        else:
            break
    if streak >= no_advance_streak:
        triggers.append({
            "id": "consecutive_no_advance",
            "severity": "high",
            "evidence": f"{streak} consecutive no-advance evaluated outcomes: {', '.join(reversed(streak_ids))}",
            "recommendation": "Avoid another routine variant in the same family before a strategic check.",
        })

    # 3. Direction concentration without an accepted result.
    counts: dict[str, int] = {}
    for n in recent:
        counts[n["direction"]] = counts.get(n["direction"], 0) + 1
    if recent:
        top_dir, top_n = max(counts.items(), key=lambda kv: (kv[1], kv[0]))
        share = top_n / len(recent)
        if share >= concentration_threshold and top_dir not in ("unspecified", "diagnostic") and not any(
            n["outcome_class"] == "accepted" for n in recent
        ):
            triggers.append({
                "id": "direction_concentration",
                "severity": "medium",
                "evidence": f"{top_n}/{len(recent)} ({share:.0%}) recent evaluated records in '{top_dir}' with no accepted result",
                "recommendation": "Diversify the next portfolio slot toward a distinct representation or transfer candidate.",
            })

    # 4. Screen pass followed by confirmation failure (signal non-replication).
    pairs: list[dict[str, Any]] = []
    for i, n in enumerate(evaluated):
        if n["outcome_class"] != "pending_validation":
            continue
        for m in evaluated[i + 1:i + 4]:
            if m["outcome_class"] == "no_advance" and m["direction"] == n["direction"]:
                pairs.append({"direction": n["direction"], "screen": n["id"], "confirmation": m["id"]})
                break
    if len(pairs) >= nonreplication_count:
        triggers.append({
            "id": "repeated_screen_confirmation_failure",
            "severity": "high",
            "evidence": f"{len(pairs)} screen-pass -> confirmation-failure pairs: " +
                        ", ".join(f"{p['screen']}->{p['confirmation']} ({p['direction']})" for p in pairs),
            "recommendation": "Treat screen-level proxy/decision signals in these directions as non-predictive "
                              "until a distinct mechanism or representation is proposed.",
        })

    # 5. Multiple no-advance outcomes inside one or more directions.
    closed: dict[str, list[str]] = {}
    for n in recent:
        if n["outcome_class"] == "no_advance" and n["direction"] not in ("unspecified", "diagnostic"):
            closed.setdefault(n["direction"], []).append(str(n["id"]))
    closed = {k: v for k, v in closed.items() if len(v) >= closed_direction_count}
    if closed:
        triggers.append({
            "id": "repeated_closed_directions",
            "severity": "medium",
            "evidence": "; ".join(f"{k}: {', '.join(v)}" for k, v in sorted(closed.items())),
            "recommendation": "Treat these as candidate/cohort closures on tested conditions, not proof of mechanism exhaustion. "
                              "Do not merely retune the same configuration on the same cohort; a materially different representation, "
                              "objective, evaluator, activation regime, corrected foundation, or complementary mechanism may justify "
                              "new exploration/development with fresh evidence for confirmation.",
        })

    # 6. Diagnostic/invalid share: information gathering without a strength test.
    last8 = evaluated + [n for n in norm if n["outcome_class"] in ("diagnostic", "invalid_or_aborted", "inconclusive")]
    all_recent = sorted(
        [n for n in norm if n["id"]],
        key=lambda n: (str(n.get("date") or ""), n["id"]),
    )[-8:]
    non_strength = [n for n in all_recent if n["outcome_class"] in ("diagnostic", "invalid_or_aborted", "inconclusive")]
    if len(all_recent) >= 6 and len(non_strength) / len(all_recent) >= 0.25 and not any(
        n["outcome_class"] == "accepted" for n in all_recent
    ):
        triggers.append({
            "id": "diagnostic_or_invalid_drift",
            "severity": "low",
            "evidence": f"{len(non_strength)}/{len(all_recent)} recent records were diagnostic, aborted, or inconclusive "
                        f"({', '.join(str(n['id']) for n in non_strength)})",
            "recommendation": "Diagnostics are legitimate exploration/mechanism-development evidence. Extract a testable "
                              "mechanism or recoverable-value question from them; avoid accumulating uninterpreted proxy logs "
                              "or treating a proxy result as competitive confirmation.",
        })

    direction_summary: dict[str, dict[str, Any]] = {}
    for n in recent:
        d = direction_summary.setdefault(n["direction"], {"total": 0, "no_advance": 0, "pending": 0,
                                                           "accepted": 0, "ids": []})
        d["total"] += 1
        d["ids"].append(n["id"])
        if n["outcome_class"] == "no_advance":
            d["no_advance"] += 1
        elif n["outcome_class"] == "pending_validation":
            d["pending"] += 1
        elif n["outcome_class"] == "accepted":
            d["accepted"] += 1

    return {
        "schema": "mitsake-discovery-triggers-v1",
        "triggered": bool(triggers),
        "highest_severity": "high" if any(t["severity"] == "high" for t in triggers) else (
            "medium" if any(t["severity"] == "medium" for t in triggers) else (
                "low" if triggers else "none")),
        "triggers": triggers,
        "window_evaluated": len(recent),
        "evaluated_total": len(evaluated),
        "records_total": len(norm),
        "direction_summary": {k: v for k, v in sorted(direction_summary.items())},
        "recommended_action": (
            "At the next safe research boundary (never interrupt/cancel an in-flight job), "
            "use the stage-aware methodology (docs/research/METHODOLOGY.md): generate independent "
            "hypotheses before historical exposure, explore/reconsider with material differences, "
            "develop mechanisms with lightweight records, and reserve rigorous preregistration/confirmation "
            "and production promotion gates for the confirmation/promotion stages."
            if triggers else "No stagnation trigger fired; continue the active research route."
        ),
    }


def load_experiments(path: Path) -> tuple[list[dict[str, Any]], list[str]]:
    if not path.exists():
        raise ToolError(f"experiment register not found: {path}")
    return iter_json_objects(path.read_text(encoding="utf-8", errors="replace"))


# ---------------------------------------------------------------------------
# Proposal validation
# ---------------------------------------------------------------------------

TRANSFER_FIELDS = (
    "original_problem", "underlying_structure", "why_it_works_there",
    "scrabble_analog", "invalidating_differences", "proposed_adaptation",
    "expected_benefit", "failure_modes", "cheapest_falsification",
    "evidence_for_investment",
)


def nonempty_text(v: Any) -> bool:
    return isinstance(v, str) and bool(v.strip())


def validate_proposal(proposal: dict[str, Any], require_transfer: bool = False,
                      stage: str | None = None) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(proposal, dict):
        return {"ok": False, "errors": ["proposal must be a JSON object"], "warnings": [],
                "research_stage": stage or "confirmation"}
    declared_stage = proposal.get("research_stage") or proposal.get("stage")
    stage = stage or declared_stage or "confirmation"
    valid_stages = ("exploration", "mechanism_development", "confirmation", "promotion")
    if stage not in valid_stages:
        return {"ok": False, "errors": [f"research_stage must be one of {valid_stages}"],
                "warnings": [], "research_stage": stage}
    if declared_stage and declared_stage != stage:
        errors.append(f"research_stage mismatch: proposal declares {declared_stage!r} but validation stage is {stage!r}")
    lightweight = stage in ("exploration", "mechanism_development")
    for key in ("id", "focal_question"):
        if not nonempty_text(proposal.get(key)):
            errors.append(f"missing or empty {key}")
    if lightweight:
        forbidden = ("seed_block", "official_seeds_used", "confirmatory_claim",
                     "confirmation_claimed", "champion_default_change", "adoption_authorized")
        for key in forbidden:
            if proposal.get(key) not in (None, False, [], {}):
                errors.append(f"stage misclassification/bypass: {key} requires confirmation/promotion stage")
        idea_key = next((k for k in ("hypothesis", "idea", "representation", "mechanism",
                                     "observed_anomaly", "question") if nonempty_text(proposal.get(k))), None)
        if not idea_key:
            errors.append("exploration/mechanism_development proposal requires a non-empty "
                          "hypothesis/idea/representation/mechanism/observed_anomaly")
        if stage == "mechanism_development":
            probe_key = next((k for k in ("next_probe", "probe", "test_plan", "falsification_experiment",
                                          "investigation") if proposal.get(k)), None)
            if not probe_key:
                errors.append("mechanism_development proposal requires next_probe/probe/test_plan/falsification_experiment/investigation")
            mech_key = next((k for k in ("mechanism", "mechanism_hypothesis", "hypothesis") if nonempty_text(proposal.get(k))), None)
            if not mech_key:
                errors.append("mechanism_development proposal requires mechanism or hypothesis")
        optional_missing = [k for k in ("assumptions", "variables", "constraints", "derivation",
                                        "prediction", "alternatives", "evidence_needed")
                            if not proposal.get(k)]
        if optional_missing:
            warnings.append(f"{stage} stage: full mathematical/confirmation fields are optional here; "
                            f"missing {', '.join(optional_missing)} (add when they sharpen the probe or before confirmation)")
        if require_transfer and not isinstance(proposal.get("transfer"), dict):
            errors.append("transfer object is required for cross-domain transfer proposals")
        transfer = proposal.get("transfer")
        if transfer is not None:
            if not isinstance(transfer, dict):
                errors.append("transfer must be an object when present")
            else:
                missing_transfer = [field for field in TRANSFER_FIELDS if not nonempty_text(transfer.get(field))]
                if stage == "mechanism_development" and missing_transfer:
                    errors.append(f"transfer.{missing_transfer[0]} is required when a transfer object is declared")
                elif missing_transfer:
                    warnings.append(f"transfer fields missing ({', '.join(missing_transfer)}); complete before relying on a cross-domain claim")
        return {"ok": not errors, "errors": errors, "warnings": warnings, "research_stage": stage,
                "validation_mode": "lightweight_stage_proportional"}

    for key in ("representation",):
        if not nonempty_text(proposal.get(key)):
            errors.append(f"missing or empty {key}")

    assumptions = proposal.get("assumptions")
    if not isinstance(assumptions, list) or not assumptions or not all(nonempty_text(a) for a in assumptions):
        errors.append("assumptions must be a non-empty list of strings")

    variables = proposal.get("variables")
    if not isinstance(variables, list) or not variables:
        errors.append("variables must be a non-empty list")
    else:
        for i, v in enumerate(variables):
            if not isinstance(v, dict) or not nonempty_text(v.get("symbol")) or not nonempty_text(v.get("meaning")):
                errors.append(f"variables[{i}] must have non-empty symbol and meaning")

    if not nonempty_text(proposal.get("objective")):
        errors.append("missing or empty objective")
    constraints = proposal.get("constraints")
    if not isinstance(constraints, list) or not constraints or not all(nonempty_text(c) for c in constraints):
        errors.append("constraints must be a non-empty list of strings")

    derivation = proposal.get("derivation")
    if not isinstance(derivation, list) or not derivation or not all(nonempty_text(s) for s in derivation):
        errors.append("derivation must be a non-empty list of steps")

    if not nonempty_text(proposal.get("prediction")):
        errors.append("missing or empty prediction")

    exp = proposal.get("falsification_experiment")
    if not isinstance(exp, dict):
        errors.append("falsification_experiment must be an object")
    else:
        for key in ("change", "metric", "criterion", "budget"):
            if not nonempty_text(exp.get(key)):
                errors.append(f"falsification_experiment.{key} is required")

    alternatives = proposal.get("alternatives")
    if not isinstance(alternatives, list) or len(alternatives) < 2 or not all(nonempty_text(a) for a in alternatives):
        errors.append("alternatives must list at least two competing explanations/approaches")

    evidence_needed = proposal.get("evidence_needed")
    if not isinstance(evidence_needed, list) or not evidence_needed or not all(nonempty_text(e) for e in evidence_needed):
        errors.append("evidence_needed must be a non-empty list")

    transfer = proposal.get("transfer")
    if require_transfer and not isinstance(transfer, dict):
        errors.append("transfer object is required for cross-domain transfer proposals")
    if transfer is not None:
        if not isinstance(transfer, dict):
            errors.append("transfer must be an object when present")
        else:
            for field in TRANSFER_FIELDS:
                if not nonempty_text(transfer.get(field)):
                    errors.append(f"transfer.{field} is required")

    # Soft checks: prevent common shallow proposals.
    all_text = json.dumps(proposal, ensure_ascii=False).lower()
    if "above chance" in all_text and "threshold" not in all_text:
        warnings.append("criterion uses vague 'above chance'; state a numeric threshold and uncertainty rule")
    if "state" not in all_text and "state" in proposal.get("representation", "").lower():
        pass
    if isinstance(transfer, dict) and isinstance(transfer.get("invalidating_differences"), str):
        diff = transfer["invalidating_differences"].strip().lower()
        if diff in ("none", "n/a", "not applicable"):
            warnings.append("transfer.invalidating_differences says none; check for hidden perfect-information assumptions")

    return {"ok": not errors, "errors": errors, "warnings": warnings,
            "research_stage": stage, "validation_mode": "strict_confirmation"}


# ---------------------------------------------------------------------------
# Exact decision / probability calculations
# ---------------------------------------------------------------------------

def bayes_update(payload: dict[str, Any]) -> dict[str, Any]:
    """Exact rational posterior over finite hypotheses for one or more observations.

    payload: {"prior": {H: p}, "likelihood": {H: {obs: p}}, "observations": [obs, ...]}
    """
    prior_raw = probability_map(payload.get("prior"), "prior")
    if sum(prior_raw.values(), Fraction(0)) != 1:
        raise ToolError("prior probabilities must sum to 1")
    prior = normalise(prior_raw, "prior")
    likelihood_raw = require_map(payload.get("likelihood"), "likelihood")
    if set(likelihood_raw) != set(prior):
        raise ToolError("likelihood keys must equal prior keys")
    likelihood: dict[str, dict[str, Fraction]] = {}
    obs_space: set[str] | None = None
    for h in prior:
        row = probability_map(likelihood_raw[h], f"likelihood[{h!r}]")
        total = sum(row.values(), Fraction(0))
        if total != 1:
            raise ToolError(f"likelihood[{h!r}] probabilities must sum to 1 (got {fstr(total)})")
        likelihood[h] = normalise(row, f"likelihood[{h!r}]")
        keys = set(row)
        obs_space = keys if obs_space is None else obs_space | keys
    if "observations" in payload:
        obs_seq = payload["observations"]
    elif "observation" in payload:
        obs_seq = [payload["observation"]]
    else:
        raise ToolError("provide observation or observations")
    if not isinstance(obs_seq, list) or not obs_seq:
        raise ToolError("observations must be a non-empty list")

    history = []
    post = prior
    for obs in obs_seq:
        names = [str(x) for x in post]
        likelihoods = {}
        for h in names:
            if str(obs) not in likelihood[h]:
                raise ToolError(f"observation {obs!r} missing from likelihood[{h!r}]")
            likelihoods[h] = likelihood[h][str(obs)]
        unnorm = {h: post[h] * likelihoods[h] for h in names}
        evidence = sum(unnorm.values(), Fraction(0))
        if evidence <= 0:
            raise ToolError(f"observation {obs!r} has zero probability under the prior")
        post = {h: unnorm[h] / evidence for h in names}
        history.append({
            "observation": str(obs),
            "evidence_probability": jnum(evidence),
            "posterior": {h: jnum(post[h]) for h in names},
        })
    # Posterior predictive over pooled observation keys
    all_obs = sorted(obs_space or set())
    predictive = {}
    for obs in all_obs:
        total = Fraction(0)
        valid = True
        for h, p in post.items():
            if obs not in likelihood[h]:
                valid = False
                break
            total += p * likelihood[h][obs]
        if valid:
            predictive[obs] = jnum(total)
    entropy = -sum(float(p) * math.log2(float(p)) for p in post.values() if p > 0)
    return {
        "schema": "mitsake-bayes-v1",
        "uniform_prior": all(prior[h] == Fraction(1, len(prior)) for h in prior),
        "updates": history,
        "posterior": {h: jnum(post[h]) for h in post},
        "posterior_entropy_bits": round(entropy, 12),
        "posterior_predictive": predictive,
        "exact_posterior_fractions": {h: fstr(post[h]) for h in post},
    }


def _validate_distribution(raw: Any, label: str) -> list[dict[str, Any]]:
    if not isinstance(raw, list) or not raw:
        raise ToolError(f"{label} must be a non-empty list")
    prob_sum = Fraction(0)
    out: list[dict[str, Any]] = []
    for i, item in enumerate(raw):
        if not isinstance(item, dict):
            raise ToolError(f"{label}[{i}] must be an object")
        p = frac(item.get("prob"), f"{label}[{i}].prob")
        if p < 0:
            raise ToolError(f"{label}[{i}].prob must be >= 0")
        payoff = frac(item.get("payoff"), f"{label}[{i}].payoff")
        prob_sum += p
        out.append({
            "state": str(item.get("state", i)),
            "prob": p,
            "payoff": payoff,
        })
    if prob_sum <= 0:
        raise ToolError(f"{label} total probability mass must be > 0")
    if prob_sum != 1:
        raise ToolError(f"{label} probabilities must sum to 1 (got {fstr(prob_sum)})")
    return out


def lower_cvar(dist: list[dict[str, Any]], alpha: Fraction) -> Fraction:
    """Exact lower-tail CVaR / expected shortfall: mean of worst alpha mass.

    For discrete distributions, a boundary outcome is split so exactly alpha
    probability mass is included. alpha must satisfy 0 < alpha <= 1.
    """
    if alpha <= 0 or alpha > 1:
        raise ToolError("cvar_alpha must satisfy 0 < alpha <= 1")
    ordered = sorted(dist, key=lambda x: x["payoff"])
    remaining = alpha
    acc = Fraction(0)
    for item in ordered:
        take = min(item["prob"], remaining)
        acc += take * item["payoff"]
        remaining -= take
        if remaining == 0:
            break
    if remaining != 0:
        raise ToolError("distribution mass insufficient for CVaR")
    return acc / alpha


def expected_values(payload: dict[str, Any]) -> dict[str, Any]:
    actions = payload.get("actions")
    if not isinstance(actions, list) or not actions:
        raise ToolError("actions must be a non-empty list")
    alpha_raw = payload.get("cvar_alpha", "0.1")
    alpha = frac(alpha_raw, "cvar_alpha")
    results = []
    names = set()
    for i, act in enumerate(actions):
        if not isinstance(act, dict):
            raise ToolError(f"actions[{i}] must be an object")
        name = str(act.get("name", f"action_{i}"))
        if name in names:
            raise ToolError(f"duplicate action name {name!r}")
        names.add(name)
        dist = _validate_distribution(act.get("states"), f"actions[{i}].states")
        ev = sum((s["prob"] * s["payoff"] for s in dist), Fraction(0))
        cvar = lower_cvar(dist, alpha)
        results.append({
            "name": name,
            "expected_value": jnum(ev),
            "lower_cvar": jnum(cvar),
            "cvar_alpha": jnum(alpha),
            "distribution": [
                {"state": s["state"], "prob": jnum(s["prob"]), "payoff": jnum(s["payoff"])}
                for s in dist
            ],
        })
    best_ev = max(results, key=lambda r: r["expected_value"]["float"])
    best_cvar = max(results, key=lambda r: r["lower_cvar"]["float"])
    return {
        "schema": "mitsake-ev-v1",
        "alpha": jnum(alpha),
        "actions": results,
        "best_by_expected_value": best_ev["name"],
        "best_by_lower_cvar": best_cvar["name"],
        "risk_sensitive_differs": best_ev["name"] != best_cvar["name"],
    }


def value_of_information(payload: dict[str, Any]) -> dict[str, Any]:
    """Exact EVSI for finite states, actions, and an observation signal channel.

    payload:
      states: [{"name": s, "prior": p}, ...]
      actions: [{"name": a, "payoff": {s: v, ...}}, ...]
      signals: [{"name": z, "likelihood": {s: P(z|s), ...}}, ...]
    """
    states_raw = payload.get("states")
    if not isinstance(states_raw, list) or not states_raw:
        raise ToolError("states must be a non-empty list")
    prior: dict[str, Fraction] = {}
    for i, s in enumerate(states_raw):
        if not isinstance(s, dict) or not nonempty_text(s.get("name")):
            raise ToolError(f"states[{i}] requires name and prior")
        name = str(s["name"])
        if name in prior:
            raise ToolError(f"duplicate state {name!r}")
        p = frac(s.get("prior"), f"states[{i}].prior")
        if p < 0:
            raise ToolError(f"states[{i}].prior must be >= 0")
        prior[name] = p
    prior = normalise(prior, "states prior")

    actions_raw = payload.get("actions")
    actions: list[dict[str, Any]] = []
    if not isinstance(actions_raw, list) or not actions_raw:
        raise ToolError("actions must be a non-empty list")
    seen_actions = set()
    for i, a in enumerate(actions_raw):
        if not isinstance(a, dict) or not nonempty_text(a.get("name")):
            raise ToolError(f"actions[{i}] requires name and payoff map")
        name = str(a["name"])
        if name in seen_actions:
            raise ToolError(f"duplicate action {name!r}")
        seen_actions.add(name)
        pay_raw = require_map(a.get("payoff"), f"actions[{i}].payoff")
        pay = {}
        for s in prior:
            if s not in pay_raw:
                raise ToolError(f"actions[{i}].payoff missing state {s!r}")
            pay[s] = frac(pay_raw[s], f"actions[{i}].payoff[{s!r}]")
        actions.append({"name": name, "payoff": pay})

    signals_raw = payload.get("signals")
    signals: list[dict[str, Any]] = []
    if not isinstance(signals_raw, list) or not signals_raw:
        raise ToolError("signals must be a non-empty list")
    seen_sig = set()
    for i, sig in enumerate(signals_raw):
        if not isinstance(sig, dict) or not nonempty_text(sig.get("name")):
            raise ToolError(f"signals[{i}] requires name and likelihood map")
        name = str(sig["name"])
        if name in seen_sig:
            raise ToolError(f"duplicate signal {name!r}")
        seen_sig.add(name)
        lik_raw = require_map(sig.get("likelihood"), f"signals[{i}].likelihood")
        lik = {}
        for s in prior:
            if s not in lik_raw:
                raise ToolError(f"signals[{i}].likelihood missing state {s!r}")
            p = frac(lik_raw[s], f"signals[{i}].likelihood[{s!r}]")
            if p < 0 or p > 1:
                raise ToolError(f"signals[{i}].likelihood[{s!r}] must be in [0,1]")
            lik[s] = p
        # Require valid conditional distribution for each state across signals.
        signals.append({"name": name, "likelihood": lik})
    for s in prior:
        total = sum((sig["likelihood"][s] for sig in signals), Fraction(0))
        if total != 1:
            raise ToolError(f"signal likelihoods for state {s!r} must sum to 1 (got {fstr(total)})")

    def best_expected(posterior: dict[str, Fraction]) -> tuple[str, Fraction]:
        best_name = None
        best_val = None
        for action in actions:
            ev = sum((posterior[s] * action["payoff"][s] for s in posterior), Fraction(0))
            if best_val is None or ev > best_val:
                best_name, best_val = action["name"], ev
        assert best_name is not None and best_val is not None
        return best_name, best_val

    no_info_action, ev_no_info = best_expected(prior)
    signal_rows = []
    ev_with_info = Fraction(0)
    for sig in signals:
        unnorm = {s: prior[s] * sig["likelihood"][s] for s in prior}
        p_sig = sum(unnorm.values(), Fraction(0))
        if p_sig == 0:
            continue
        posterior = {s: unnorm[s] / p_sig for s in prior}
        act, ev_cond = best_expected(posterior)
        ev_with_info += p_sig * ev_cond
        signal_rows.append({
            "signal": sig["name"],
            "probability": jnum(p_sig),
            "posterior": {s: jnum(posterior[s]) for s in prior},
            "best_action": act,
            "conditional_expected_payoff": jnum(ev_cond),
        })
    evsi = ev_with_info - ev_no_info
    return {
        "schema": "mitsake-evsi-v1",
        "best_action_without_information": no_info_action,
        "expected_payoff_without_information": jnum(ev_no_info),
        "expected_payoff_with_information": jnum(ev_with_info),
        "expected_value_of_sample_information": jnum(evsi),
        "signals": sorted(signal_rows, key=lambda r: r["signal"]),
        "note": "Exact for the supplied finite signal channel; this is an upper bound if the real signal is "
                "noisier or the payoff model is misspecified.",
    }


# ---------------------------------------------------------------------------
# Transfer library search
# ---------------------------------------------------------------------------

def load_library(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    objs, issues = iter_json_objects(path.read_text(encoding="utf-8", errors="replace"))
    for o in objs:
        o.setdefault("_parse_issues", [])
    if issues:
        for o in objs:
            o["_parse_issues"] = issues
    return objs


def search_library(path: Path, query: str, limit: int = 5) -> dict[str, Any]:
    items = load_library(path)
    terms = [t for t in re.findall(r"[a-z0-9_+#-]+", query.lower()) if t]
    scored = []
    for item in items:
        hay = json.dumps(item, ensure_ascii=False).lower()
        score = sum(1 for t in terms if t in hay)
        if score:
            scored.append((score, item))
    scored.sort(key=lambda kv: (-kv[0], str(kv[1].get("id", ""))))
    return {
        "schema": "mitsake-transfer-search-v1",
        "query": query,
        "library": str(path),
        "total_records": len(items),
        "results": [dict(item, _match_score=score) for score, item in scored[:max(0, limit)]],
    }


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def read_payload(path: str | None) -> dict[str, Any]:
    if path:
        try:
            text = Path(path).read_text(encoding="utf-8-sig")
        except OSError as exc:
            raise ToolError(f"cannot read {path}: {exc}") from exc
    else:
        text = sys.stdin.read()
    try:
        payload = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ToolError(f"invalid JSON: {exc}") from exc
    if not isinstance(payload, dict):
        raise ToolError("JSON root must be an object")
    return payload


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("triggers", help="event-triggered stagnation scan (read-only)")
    p.add_argument("--experiments", default=str(DEFAULT_EXPERIMENTS))
    p.add_argument("--window", type=int, default=10)
    p.add_argument("--no-advance-streak", type=int, default=3)
    p.add_argument("--concentration-threshold", type=float, default=0.6)
    p.add_argument("--nonreplication-count", type=int, default=2)
    p.add_argument("--closed-direction-count", type=int, default=2)
    p.add_argument("--json", action="store_true", help="accepted for symmetry; output is always JSON")

    p = sub.add_parser("validate-proposal", help="validate a first-principles/transfer proposal JSON")
    p.add_argument("--file", required=True)
    p.add_argument("--require-transfer", action="store_true")
    p.add_argument("--stage", choices=["exploration", "mechanism_development", "confirmation", "promotion"],
                   default=None, help="research stage; defaults to proposal research_stage or strict confirmation")

    p = sub.add_parser("bayes", help="exact Bayesian posterior from JSON/--file or stdin")
    p.add_argument("--file")

    p = sub.add_parser("ev", help="expected value / CVaR of action distributions")
    p.add_argument("--file")

    p = sub.add_parser("evsi", help="exact value of sample information")
    p.add_argument("--file")

    p = sub.add_parser("transfer-search", help="search local transfer library")
    p.add_argument("--query", required=True)
    p.add_argument("--limit", type=int, default=5)
    p.add_argument("--library", default=str(DEFAULT_LIBRARY))

    args = ap.parse_args(argv)
    try:
        if args.cmd == "triggers":
            records, parse_issues = load_experiments(Path(args.experiments))
            result = scan_triggers(
                records, window=args.window, no_advance_streak=args.no_advance_streak,
                concentration_threshold=args.concentration_threshold,
                nonreplication_count=args.nonreplication_count,
                closed_direction_count=args.closed_direction_count,
            )
            result["source"] = str(args.experiments)
            result["parse_issues"] = parse_issues
        elif args.cmd == "validate-proposal":
            try:
                payload = json.loads(Path(args.file).read_text(encoding="utf-8-sig"))
            except (OSError, json.JSONDecodeError) as exc:
                raise ToolError(f"cannot read proposal: {exc}") from exc
            result = validate_proposal(payload, require_transfer=args.require_transfer, stage=args.stage)
        elif args.cmd == "bayes":
            result = bayes_update(read_payload(args.file))
        elif args.cmd == "ev":
            result = expected_values(read_payload(args.file))
        elif args.cmd == "evsi":
            result = value_of_information(read_payload(args.file))
        elif args.cmd == "transfer-search":
            result = search_library(Path(args.library), args.query, args.limit)
        else:
            raise ToolError(f"unknown command {args.cmd}")
    except ToolError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if args.cmd == "validate-proposal" and not result.get("ok"):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
