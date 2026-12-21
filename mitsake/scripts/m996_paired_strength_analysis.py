"""Post-run descriptive analysis for preregistered M-996 paired Macondo panels.

Compares baseline and candidate EX043 panel JSON outputs on the same seat-swapped seed
block. Descriptive only: no confirmatory adoption verdict and no win-rate claim from spread.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from statistics import median
from typing import Any, Mapping, Sequence

try:
    import scipy.stats as student_t_dist
except ImportError:  # pragma: no cover - exercised when scipy missing at runtime
    student_t_dist = None  # type: ignore[assignment]

ANALYSIS_CLASS = "M996_PAIRED_STRENGTH_DESCRIPTIVE"
EXPLORATORY_MATCH_POINTS_CLUSTER_MAX = 29

LIMITATION = (
    "This report is a local post-run descriptive summary for one preregistered paired "
    "baseline/candidate comparison on a shared seat-swapped seed block. Per-game win/draw/"
    "loss counts use explicit integer final scores only (score_a/score_b or score_search/"
    "score_opponent); spread_search alone cannot determine W/D/L. Counts are not adjusted "
    "for seat swap and must not be read as a confirmatory win rate. "
    "Cluster-level spread and match-point intervals use Student-t CIs over seed clusters "
    "(one paired observation per seed, averaging the two seat-swapped games). Small cluster "
    "counts widen uncertainty; match-point CIs are labeled exploratory when the cluster "
    "count is too small for confirmatory strength inference. Decision-wall ratios compare "
    "total Mitsake full_decision_wall_ms_total per game. This tool does not gate champion "
    "defaults, adoption, or confirmatory strength claims."
)

SPREAD_NOTE = "No win-rate or confirmatory strength claim may be inferred from spread_search alone."

# Preregistered M-996 paired strength package (fail closed unless both panels match).
M996_BASELINE_TRIALS = 4
M996_CANDIDATE_TRIALS = 64
M996_PROTOCOL = "macondo ToCGP(formatForBot); docs/plan/bench-external-protocol.md"
M996_PACKAGE_FIELDS: dict[str, Any] = {
    "candidates": 6,
    "search_rollout_depth": 1,
    "search_rollout_utility": "legacy",
    "search_reply_eval": "max_score",
    "search_total_decision_deadline_ms": 2500,
    "search_exact_endgame_tile_threshold": 6,
    "opponent_bot": "macondo-elite",
    "macondo_bot_code": "SIMMING_BOT",
    "lexicon": "NWL23",
    "seat_swap_pairs": True,
    "preserve_agent_racks": False,
}
M996_ARM_SPECIFIC_TOP_LEVEL_KEYS = frozenset(
    {
        "trials",
        "experiment_id",
        "arm",
        "turn_telemetry_jsonl",
    }
)
M996_SEARCH_CONFIG_PARITY_EXCLUDED_KEYS = frozenset(
    {
        "search_diagnostics",
        "search_native_warmup_ms",
    }
)

M996_PINNED_OPPONENT_VERSION = (
    "v0.13.9+8a2a24b+NWL23.kwg+NWL23.klv2+cgp-bot-context-bound-m964+SIMMING_BOT"
)
M996_PINNED_MACONDO_EXE_SHA256 = (
    "25d0cca69144b2f309fdb80ae1d56c311f6a996b06c41b1c1bd52d2c8220e070"
)
M996_PINNED_MACONDO_HELPER_SHA256 = (
    "5fd165327903aefc617ace8c9d07820555e9a77ad222aad375589ed3fd898e54"
)
M996_PINNED_NWL23_KWG_SHA256 = (
    "3e74af981fdd974e107283f686da0fe4b7ec84ad0d825d444330c338c33b91ba"
)
M996_PINNED_NWL23_KLV2_SHA256 = (
    "37dea945c29c3773eb4cd5a4117f3d3256c8b548cd3bf3b5ce8a219cb5e0a3fa"
)
M996_PINNED_REFERENCE_WRAPPER_SHA256 = (
    "01c35edf2e741215e23d90d53845d2786d652d3e7e1bd8113b2b3e4d96e9de1a"
)
M996_REQUIRED_WORKERS: dict[str, str] = {
    "MITSAKE_SEARCH_PARALLEL_WORKERS": "1",
    "MACONDO_BOT_SIM_THREADS": "1",
    "GOMAXPROCS": "1",
    "MACONDO_BOT_DECISION_TIMEOUT_SEC": "2.5",
    "MACONDO_CGP_BOT_TIMEOUT_SIM": "600",
}
M996_SYNTHETIC_WRAPPER_SHA256 = "synthetic_m996_outer_wrapper_sha256_for_tests_only"
M996_SYNTHETIC_NATIVE_EXTENSION_SHA256 = "synthetic_native_extension_sha256_for_m996_tests"


class AnalysisError(ValueError):
    """Validation or analysis failure (fail closed)."""


def require_scipy() -> Any:
    if student_t_dist is None:
        raise AnalysisError(
            "scipy is required for Student-t critical values; install scipy in the mitsake venv "
            "(e.g. pip install scipy)"
        )
    return student_t_dist


def expected_game_seed(base_seed: int, game_index: int) -> int:
    return int(base_seed) + int(game_index) // 2


def atomic_write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    fd, tmp_name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".tmp",
        dir=str(path.parent),
        text=True,
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_name, path)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def _finite_number(
    value: object,
    *,
    name: str,
    positive: bool = False,
) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise AnalysisError(f"{name} missing or not numeric")
    number = float(value)
    if not math.isfinite(number):
        raise AnalysisError(f"{name} nonfinite")
    if positive and number <= 0.0:
        raise AnalysisError(f"{name} must be positive")
    return number


def _require_strict_int(value: object, *, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise AnalysisError(f"{name} missing or not a strict integer")
    return value


def _outcome_from_scores(score_a: int, score_b: int) -> float:
    if score_a > score_b:
        return 1.0
    if score_a == score_b:
        return 0.5
    return 0.0


def _resolve_pair_strict_ints(
    left: object,
    right: object,
    *,
    game_index: int,
    pair_name: str,
) -> tuple[int, int]:
    prefix = f"game_index {game_index}: {pair_name}"
    if left is None or right is None:
        raise AnalysisError(f"{prefix}: both final score fields required")
    sa = _require_strict_int(left, name=f"{prefix} (left)")
    sb = _require_strict_int(right, name=f"{prefix} (right)")
    return sa, sb


def _resolve_scores_and_outcome(row: dict[str, Any], *, game_index: int) -> tuple[int, int, float, float]:
    spread = _finite_number(row.get("spread_search"), name=f"game_index {game_index}: spread_search")

    score_a = row.get("score_a")
    score_b = row.get("score_b")
    has_ab = score_a is not None or score_b is not None

    score_search = row.get("score_search")
    score_opponent = row.get("score_opponent")
    has_search = score_search is not None or score_opponent is not None

    sa: int | None = None
    sb: int | None = None

    if has_ab:
        sa, sb = _resolve_pair_strict_ints(
            score_a, score_b, game_index=game_index, pair_name="score_a/score_b"
        )
    elif has_search:
        sa, sb = _resolve_pair_strict_ints(
            score_search,
            score_opponent,
            game_index=game_index,
            pair_name="score_search/score_opponent",
        )
    else:
        raise AnalysisError(
            f"game_index {game_index}: missing final scores "
            "(require score_a and score_b, or score_search and score_opponent)"
        )

    implied = float(sa - sb)
    if not math.isclose(implied, spread, rel_tol=0.0, abs_tol=1e-6):
        raise AnalysisError(
            f"game_index {game_index}: final-score difference ({implied}) != spread_search ({spread})"
        )
    outcome = _outcome_from_scores(sa, sb)
    return sa, sb, spread, outcome


def _normalize_lexicon(value: object) -> str | None:
    if not isinstance(value, str) or not value.strip():
        return None
    return value.strip().upper()


def _m996_provenance_identity(panel: Mapping[str, Any]) -> dict[str, Any]:
    m996_prov = panel.get("m996_provenance")
    if not isinstance(m996_prov, dict):
        raise AnalysisError("m996_provenance missing or not an object")
    base = m996_prov.get("m962_panel_provenance")
    if not isinstance(base, dict):
        base = panel.get("m962_provenance")
    if not isinstance(base, dict):
        raise AnalysisError("m962_panel_provenance (or m962_provenance) missing or not an object")

    native = base.get("native_extension")
    if not isinstance(native, dict) or not isinstance(native.get("sha256"), str) or not native["sha256"]:
        raise AnalysisError("m996 provenance native_extension.sha256 missing")

    def _file_sha(key: str) -> str | None:
        blob = base.get(key)
        if blob is None:
            return None
        if not isinstance(blob, dict):
            raise AnalysisError(f"m996 provenance {key} must be an object when present")
        digest = blob.get("sha256")
        if digest is not None and not isinstance(digest, str):
            raise AnalysisError(f"m996 provenance {key}.sha256 invalid")
        return digest

    workers = base.get("workers")
    if not isinstance(workers, dict):
        raise AnalysisError("m996 provenance workers missing or not an object")

    capture = {
        "include_search_public_views_in_turns": m996_prov.get("include_search_public_views_in_turns"),
        "include_search_rack_in_turns": m996_prov.get("include_search_rack_in_turns"),
        "include_macondo_rack_in_turns": m996_prov.get("include_macondo_rack_in_turns"),
    }
    ref_sha = m996_prov.get("reference_wrapper_sha256")
    if not isinstance(ref_sha, str) or not ref_sha:
        raise AnalysisError("m996_provenance.reference_wrapper_sha256 missing")

    wrapper_sha = m996_prov.get("wrapper_sha256")
    if not isinstance(wrapper_sha, str) or not wrapper_sha:
        raise AnalysisError("m996_provenance.wrapper_sha256 missing")

    return {
        "git_revision": panel.get("git_revision"),
        "opponent_version": panel.get("opponent_version"),
        "protocol": panel.get("protocol"),
        "native_extension_sha256": native["sha256"],
        "macondo_exe_sha256": _file_sha("macondo_exe"),
        "macondo_helper_sha256": _file_sha("macondo_helper"),
        "nwl23_kwg_sha256": _file_sha("nwl23_kwg"),
        "nwl23_klv2_sha256": _file_sha("nwl23_klv2"),
        "workers": workers,
        "m996_capture_flags": capture,
        "reference_wrapper_sha256": ref_sha,
        "wrapper_sha256": wrapper_sha,
    }


def _digest_matches(base: Mapping[str, Any], key: str, expected: str, *, label: str) -> str | None:
    blob = base.get(key)
    if not isinstance(blob, dict):
        return f"{label}: m962_panel_provenance.{key} missing or not an object"
    digest = blob.get("sha256")
    if digest != expected:
        return f"{label}: m962_panel_provenance.{key}.sha256 {digest!r} != pinned {expected!r}"
    return None


def _workers_env_errors(workers: Mapping[str, Any], *, label: str) -> list[str]:
    errors: list[str] = []
    if set(workers) != set(M996_REQUIRED_WORKERS):
        errors.append(
            f"{label}: workers keys {sorted(workers)} != pinned {sorted(M996_REQUIRED_WORKERS)}"
        )
        return errors
    for key, expected in M996_REQUIRED_WORKERS.items():
        actual = workers.get(key)
        if actual != expected:
            errors.append(f"{label}: workers[{key!r}]={actual!r} expected {expected!r}")
    return errors


def validate_m996_arm_panel(
    panel: Mapping[str, Any],
    *,
    label: str,
    expected_trials: int,
) -> None:
    errors: list[str] = []

    for key, expected in M996_PACKAGE_FIELDS.items():
        actual = panel.get(key)
        if key == "lexicon":
            if _normalize_lexicon(actual) != _normalize_lexicon(expected):
                errors.append(f"{label}: {key}={actual!r} expected {expected!r}")
            continue
        if actual != expected:
            errors.append(f"{label}: {key}={actual!r} expected {expected!r}")

    trials = panel.get("trials")
    if trials != expected_trials:
        errors.append(f"{label}: trials={trials!r} expected {expected_trials}")

    for required in ("git_revision", "opponent_version", "protocol"):
        value = panel.get(required)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{label}: {required} missing or empty")

    if panel.get("protocol") != M996_PROTOCOL:
        errors.append(f"{label}: protocol does not match preregistered M-996 protocol")

    if panel.get("search_decision_diagnostics") is not False:
        errors.append(
            f"{label}: search_decision_diagnostics={panel.get('search_decision_diagnostics')!r} "
            "expected False"
        )

    if panel.get("opponent_version") != M996_PINNED_OPPONENT_VERSION:
        errors.append(
            f"{label}: opponent_version={panel.get('opponent_version')!r} "
            f"expected pinned {M996_PINNED_OPPONENT_VERSION!r}"
        )

    m996_prov = panel.get("m996_provenance")
    if not isinstance(m996_prov, dict):
        errors.append(f"{label}: m996_provenance missing or not an object")
    else:
        ref_sha = m996_prov.get("reference_wrapper_sha256")
        if ref_sha != M996_PINNED_REFERENCE_WRAPPER_SHA256:
            errors.append(
                f"{label}: reference_wrapper_sha256 {ref_sha!r} != pinned "
                f"{M996_PINNED_REFERENCE_WRAPPER_SHA256!r}"
            )
        base = m996_prov.get("m962_panel_provenance")
        if not isinstance(base, dict):
            base = panel.get("m962_provenance")
        if isinstance(base, dict):
            for asset_key, pinned in (
                ("macondo_exe", M996_PINNED_MACONDO_EXE_SHA256),
                ("macondo_helper", M996_PINNED_MACONDO_HELPER_SHA256),
                ("nwl23_kwg", M996_PINNED_NWL23_KWG_SHA256),
                ("nwl23_klv2", M996_PINNED_NWL23_KLV2_SHA256),
            ):
                digest_error = _digest_matches(base, asset_key, pinned, label=label)
                if digest_error:
                    errors.append(digest_error)
            workers = base.get("workers")
            if isinstance(workers, dict):
                errors.extend(_workers_env_errors(workers, label=label))
            else:
                errors.append(f"{label}: m996 provenance workers missing or not an object")

    try:
        _m996_provenance_identity(panel)
    except AnalysisError as exc:
        errors.append(f"{label}: {exc}")

    if errors:
        raise AnalysisError("; ".join(errors))


def _m996_shared_search_config_keys(panel: Mapping[str, Any]) -> set[str]:
    return {
        key
        for key in panel
        if key.startswith("search_") and key not in M996_SEARCH_CONFIG_PARITY_EXCLUDED_KEYS
    }


def _validate_m996_shared_search_config_parity(
    baseline_panel: Mapping[str, Any],
    candidate_panel: Mapping[str, Any],
) -> None:
    keys = _m996_shared_search_config_keys(baseline_panel) | _m996_shared_search_config_keys(
        candidate_panel
    )
    mismatches: list[str] = []
    for key in sorted(keys):
        baseline_has = key in baseline_panel
        candidate_has = key in candidate_panel
        if not baseline_has or not candidate_has:
            mismatches.append(key)
            continue
        if baseline_panel[key] != candidate_panel[key]:
            mismatches.append(key)
    if mismatches:
        raise AnalysisError(
            "baseline and candidate top-level search configuration mismatch "
            f"(keys: {', '.join(mismatches)})"
        )


def validate_m996_paired_panel_alignment(
    baseline_panel: Mapping[str, Any],
    candidate_panel: Mapping[str, Any],
) -> None:
    validate_m996_arm_panel(baseline_panel, label="baseline", expected_trials=M996_BASELINE_TRIALS)
    validate_m996_arm_panel(
        candidate_panel, label="candidate", expected_trials=M996_CANDIDATE_TRIALS
    )
    _validate_m996_shared_search_config_parity(baseline_panel, candidate_panel)

    baseline_id = _m996_provenance_identity(baseline_panel)
    candidate_id = _m996_provenance_identity(candidate_panel)
    if baseline_id != candidate_id:
        mismatches = [
            key
            for key in baseline_id
            if baseline_id[key] != candidate_id[key]
        ]
        raise AnalysisError(
            "baseline and candidate panel provenance/metadata mismatch "
            f"(fields: {', '.join(sorted(mismatches))})"
        )


def validate_panel_structure(
    panel: Mapping[str, Any],
    *,
    label: str,
    base_seed: int,
    games: int,
) -> list[dict[str, Any]]:
    errors: list[str] = []

    if "scheduled_games" not in panel:
        errors.append(f"{label}: scheduled_games missing")
    else:
        try:
            scheduled = _require_strict_int(panel["scheduled_games"], name=f"{label}: scheduled_games")
        except AnalysisError:
            errors.append(f"{label}: scheduled_games={panel['scheduled_games']!r} expected int {games}")
        else:
            if scheduled != games:
                errors.append(f"{label}: scheduled_games={scheduled!r} expected {games}")

    if "games" not in panel:
        errors.append(f"{label}: games missing")
    else:
        try:
            panel_games = _require_strict_int(panel["games"], name=f"{label}: games")
        except AnalysisError:
            errors.append(f"{label}: games={panel['games']!r} expected int {games}")
        else:
            if panel_games != games:
                errors.append(f"{label}: games={panel_games!r} expected {games}")

    if "truncated_games" not in panel:
        errors.append(f"{label}: truncated_games missing")
    else:
        try:
            truncated_games = _require_strict_int(panel["truncated_games"], name=f"{label}: truncated_games")
        except AnalysisError:
            errors.append(f"{label}: truncated_games={panel['truncated_games']!r} expected int 0")
        else:
            if truncated_games != 0:
                errors.append(f"{label}: truncated_games={truncated_games!r} expected 0")

    incomplete = panel.get("incomplete")
    if incomplete is True:
        errors.append(f"{label}: incomplete=True")

    game_seeds = panel.get("game_seeds")
    expected_seeds = [expected_game_seed(base_seed, i) for i in range(games)]
    if game_seeds is not None:
        try:
            parsed = [int(x) for x in game_seeds]
        except (TypeError, ValueError):
            errors.append(f"{label}: game_seeds not a list of ints")
        else:
            if parsed != expected_seeds:
                errors.append(f"{label}: game_seeds do not match base_seed seat-swap schedule")

    games_detail = panel.get("games_detail")
    if not isinstance(games_detail, list):
        errors.append(f"{label}: games_detail missing or not a list")
        if errors:
            raise AnalysisError("; ".join(errors))
        return []

    if len(games_detail) != games:
        errors.append(f"{label}: games_detail length {len(games_detail)} != {games}")

    rows_by_index: dict[int, dict[str, Any]] = {}
    for raw in games_detail:
        if not isinstance(raw, dict):
            errors.append(f"{label}: games_detail row is not an object")
            continue
        if "index" not in raw:
            errors.append(f"{label}: games_detail row missing index")
            continue
        try:
            index = int(raw["index"])
        except (TypeError, ValueError):
            errors.append(f"{label}: invalid index {raw.get('index')!r}")
            continue
        if index in rows_by_index:
            errors.append(f"{label}: duplicate games_detail index {index}")
        rows_by_index[index] = raw

        if "seed" not in raw:
            errors.append(f"{label}: game_index {index}: missing seed")
            continue
        try:
            seed = int(raw["seed"])
        except (TypeError, ValueError):
            errors.append(f"{label}: game_index {index}: invalid seed")
            continue
        expected = expected_game_seed(base_seed, index)
        if seed != expected:
            errors.append(f"{label}: game_index {index}: seed {seed} != expected {expected}")

        if raw.get("truncated") is True:
            errors.append(f"{label}: game_index {index}: truncated=True")
        end_reason = raw.get("end_reason")
        if not isinstance(end_reason, str) or not end_reason.strip():
            errors.append(f"{label}: game_index {index}: missing end_reason")

        try:
            _finite_number(raw.get("spread_search"), name=f"{label} game_index {index}: spread_search")
            _finite_number(
                raw.get("full_decision_wall_ms_total"),
                name=f"{label} game_index {index}: full_decision_wall_ms_total",
                positive=True,
            )
            _resolve_scores_and_outcome(raw, game_index=index)
        except AnalysisError as exc:
            errors.append(str(exc))

    missing = sorted(set(range(games)) - set(rows_by_index))
    if missing:
        errors.append(f"{label}: missing games_detail indices {missing}")

    if errors:
        raise AnalysisError("; ".join(errors))

    return [rows_by_index[i] for i in range(games)]


def _normalize_game_rows(rows: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    normalized: list[dict[str, Any]] = []
    for row in rows:
        index = int(row["index"])
        spread = _finite_number(row["spread_search"], name="spread_search")
        wall = _finite_number(row["full_decision_wall_ms_total"], name="wall", positive=True)
        _, _, _, outcome = _resolve_scores_and_outcome(row, game_index=index)
        normalized.append(
            {
                "index": index,
                "seed": int(row["seed"]),
                "spread_search": spread,
                "outcome_a": outcome,
                "full_decision_wall_ms_total": wall,
            }
        )
    return normalized


def _arm_descriptive(games: Sequence[dict[str, Any]]) -> dict[str, Any]:
    spreads = [g["spread_search"] for g in games]
    wins = sum(1 for g in games if g["outcome_a"] == 1.0)
    draws = sum(1 for g in games if g["outcome_a"] == 0.5)
    losses = sum(1 for g in games if g["outcome_a"] == 0.0)
    walls = [g["full_decision_wall_ms_total"] for g in games]
    return {
        "n_games": len(games),
        "wins": wins,
        "draws": draws,
        "losses": losses,
        "mean_spread_search": sum(spreads) / len(spreads) if spreads else None,
        "mean_full_decision_wall_ms_total": sum(walls) / len(walls) if walls else None,
        "median_full_decision_wall_ms_total": median(walls) if walls else None,
    }


def _student_t_ci(
    values: Sequence[float],
    *,
    confidence_two_sided: float | None = 0.95,
    one_sided_upper: bool = False,
) -> dict[str, Any]:
    scipy = require_scipy()
    n = len(values)
    mean = sum(values) / n if n else float("nan")
    payload: dict[str, Any] = {"n": n, "mean": mean}
    if n < 2:
        payload.update({"sd": None, "se": None, "df": None, "ci_lower": None, "ci_upper": None})
        return payload
    sd = float(scipy.tstd(values))
    se = sd / math.sqrt(n)
    df = n - 1
    if one_sided_upper:
        quantile = float(scipy.t.ppf(0.95, df))
        payload.update(
            {
                "sd": sd,
                "se": se,
                "df": df,
                "interval": "one_sided_95_upper_on_mean",
                "ci_lower": None,
                "ci_upper": mean + quantile * se,
                "t_quantile": quantile,
            }
        )
    else:
        alpha = 1.0 - (confidence_two_sided or 0.95)
        quantile = float(scipy.t.ppf(1.0 - alpha / 2.0, df))
        payload.update(
            {
                "sd": sd,
                "se": se,
                "df": df,
                "interval": "two_sided_95_student_t",
                "ci_lower": mean - quantile * se,
                "ci_upper": mean + quantile * se,
                "t_quantile": quantile,
            }
        )
    return payload


def run_analysis(
    baseline_panel: Mapping[str, Any],
    candidate_panel: Mapping[str, Any],
    *,
    base_seed: int,
    games: int,
) -> dict[str, Any]:
    require_scipy()
    if games < 1 or games % 2:
        raise AnalysisError("--games must be a positive even integer")

    validate_m996_paired_panel_alignment(baseline_panel, candidate_panel)

    baseline_rows = validate_panel_structure(
        baseline_panel, label="baseline", base_seed=base_seed, games=games
    )
    candidate_rows = validate_panel_structure(
        candidate_panel, label="candidate", base_seed=base_seed, games=games
    )

    baseline_games = _normalize_game_rows(baseline_rows)
    candidate_games = _normalize_game_rows(candidate_rows)

    for index in range(games):
        if int(baseline_games[index]["seed"]) != int(candidate_games[index]["seed"]):
            raise AnalysisError(
                f"game_index {index}: baseline seed {baseline_games[index]['seed']} != "
                f"candidate seed {candidate_games[index]['seed']}"
            )

    n_clusters = games // 2
    cluster_rows: list[dict[str, Any]] = []
    paired_spread_delta: list[float] = []
    paired_match_points_delta: list[float] = []
    paired_log_wall_ratio: list[float] = []

    for cluster_k in range(n_clusters):
        seed = base_seed + cluster_k
        g0_b, g1_b = baseline_games[2 * cluster_k], baseline_games[2 * cluster_k + 1]
        g0_c, g1_c = candidate_games[2 * cluster_k], candidate_games[2 * cluster_k + 1]
        for tag, pair in (("baseline", (g0_b, g1_b)), ("candidate", (g0_c, g1_c))):
            if int(pair[0]["seed"]) != seed or int(pair[1]["seed"]) != seed:
                raise AnalysisError(f"cluster {cluster_k} ({tag}): seed pairing broken (expected {seed})")
            if int(pair[0]["index"]) != 2 * cluster_k or int(pair[1]["index"]) != 2 * cluster_k + 1:
                raise AnalysisError(f"cluster {cluster_k} ({tag}): index pairing broken")

        mean_spread_b = 0.5 * (g0_b["spread_search"] + g1_b["spread_search"])
        mean_spread_c = 0.5 * (g0_c["spread_search"] + g1_c["spread_search"])
        spread_delta = mean_spread_c - mean_spread_b
        paired_spread_delta.append(spread_delta)

        mp_b = 0.5 * (g0_b["outcome_a"] + g1_b["outcome_a"])
        mp_c = 0.5 * (g0_c["outcome_a"] + g1_c["outcome_a"])
        paired_match_points_delta.append(mp_c - mp_b)

        wall_b = 0.5 * (g0_b["full_decision_wall_ms_total"] + g1_b["full_decision_wall_ms_total"])
        wall_c = 0.5 * (g0_c["full_decision_wall_ms_total"] + g1_c["full_decision_wall_ms_total"])
        paired_log_wall_ratio.append(math.log(wall_c / wall_b))

        cluster_rows.append(
            {
                "cluster_index": cluster_k,
                "seed": seed,
                "baseline": {
                    "spreads": [g0_b["spread_search"], g1_b["spread_search"]],
                    "mean_spread_search": mean_spread_b,
                    "match_points_mean": mp_b,
                    "mean_full_decision_wall_ms_total": wall_b,
                },
                "candidate": {
                    "spreads": [g0_c["spread_search"], g1_c["spread_search"]],
                    "mean_spread_search": mean_spread_c,
                    "match_points_mean": mp_c,
                    "mean_full_decision_wall_ms_total": wall_c,
                },
                "candidate_minus_baseline": {
                    "mean_spread_search": spread_delta,
                    "match_points_mean": mp_c - mp_b,
                    "wall_time_ratio": wall_c / wall_b,
                    "log_wall_time_ratio": math.log(wall_c / wall_b),
                },
            }
        )

    spread_ci = _student_t_ci(paired_spread_delta)
    match_points_ci = _student_t_ci(paired_match_points_delta)
    match_points_exploratory = n_clusters <= EXPLORATORY_MATCH_POINTS_CLUSTER_MAX
    log_wall_ci = _student_t_ci(paired_log_wall_ratio, one_sided_upper=True)
    mean_log_wall = log_wall_ci["mean"]
    geomean_wall_ratio = math.exp(mean_log_wall) if math.isfinite(mean_log_wall) else None
    one_sided_upper_ratio = (
        math.exp(log_wall_ci["ci_upper"])
        if log_wall_ci.get("ci_upper") is not None
        else None
    )

    return {
        "analysis_class": ANALYSIS_CLASS,
        "analysis_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "confirmatory_verdict": None,
        "limitation": LIMITATION,
        "spread_note": SPREAD_NOTE,
        "parameters": {
            "base_seed": base_seed,
            "games": games,
            "n_seed_clusters": n_clusters,
            "seat_swap_schedule": "seed = base_seed + game_index // 2",
        },
        "baseline_arm": _arm_descriptive(baseline_games),
        "candidate_arm": _arm_descriptive(candidate_games),
        "paired_by_seed_cluster": {
            "candidate_minus_baseline_spread_search": spread_ci,
            "candidate_minus_baseline_match_points": {
                **match_points_ci,
                "exploratory": match_points_exploratory,
                "exploratory_reason": (
                    f"n_seed_clusters={n_clusters} <= {EXPLORATORY_MATCH_POINTS_CLUSTER_MAX}"
                    if match_points_exploratory
                    else None
                ),
            },
            "decision_wall_ms_total": {
                "paired_log_ratio_candidate_over_baseline": log_wall_ci,
                "geometric_mean_ratio_candidate_over_baseline": geomean_wall_ratio,
                "one_sided_95_upper_bound_ratio": one_sided_upper_ratio,
            },
        },
        "clusters": cluster_rows,
    }


def _synthetic_m996_provenance(*, turn_jsonl: str) -> dict[str, Any]:
    m962 = {
        "native_extension": {
            "sha256": M996_SYNTHETIC_NATIVE_EXTENSION_SHA256,
            "path": "synthetic.so",
        },
        "macondo_exe": {
            "sha256": M996_PINNED_MACONDO_EXE_SHA256,
            "path": "synthetic/macondo.exe",
        },
        "macondo_helper": {
            "sha256": M996_PINNED_MACONDO_HELPER_SHA256,
            "path": "synthetic/helper",
        },
        "nwl23_kwg": {"sha256": M996_PINNED_NWL23_KWG_SHA256, "path": "synthetic/NWL23.kwg"},
        "nwl23_klv2": {"sha256": M996_PINNED_NWL23_KLV2_SHA256, "path": "synthetic/NWL23.klv2"},
        "opponent_version": M996_PINNED_OPPONENT_VERSION,
        "workers": dict(M996_REQUIRED_WORKERS),
    }
    return {
        "required_head": "synthetic_head_for_tests_only",
        "turn_telemetry_jsonl": turn_jsonl,
        "include_search_public_views_in_turns": True,
        "include_search_rack_in_turns": True,
        "include_macondo_rack_in_turns": False,
        "wrapper_sha256": M996_SYNTHETIC_WRAPPER_SHA256,
        "reference_wrapper_sha256": M996_PINNED_REFERENCE_WRAPPER_SHA256,
        "m962_panel_provenance": m962,
    }


def build_synthetic_pair(
    *,
    base_seed: int = 990_000,
    games: int = 4,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Deterministic minimal panels for tests (two seed clusters, four games)."""

    def game_row(
        *,
        index: int,
        spread: float,
        wall_ms: float,
        score_search: int | None = None,
        score_opponent: int | None = None,
    ) -> dict[str, Any]:
        seed = expected_game_seed(base_seed, index)
        row: dict[str, Any] = {
            "index": index,
            "seed": seed,
            "spread_search": spread,
            "full_decision_wall_ms_total": wall_ms,
            "end_reason": "synthetic",
            "truncated": False,
        }
        if score_search is not None and score_opponent is not None:
            row["score_search"] = score_search
            row["score_opponent"] = score_opponent
            row["score_a"] = score_search
            row["score_b"] = score_opponent
        return row

    baseline_detail = [
        game_row(index=0, spread=20.0, wall_ms=1000.0, score_search=320, score_opponent=300),
        game_row(index=1, spread=0.0, wall_ms=1000.0, score_search=300, score_opponent=300),
        game_row(index=2, spread=10.0, wall_ms=2000.0, score_search=310, score_opponent=300),
        game_row(index=3, spread=10.0, wall_ms=2000.0, score_search=305, score_opponent=295),
    ]
    candidate_detail = [
        game_row(index=0, spread=30.0, wall_ms=1100.0, score_search=330, score_opponent=300),
        game_row(index=1, spread=10.0, wall_ms=900.0, score_search=310, score_opponent=300),
        game_row(index=2, spread=0.0, wall_ms=1800.0, score_search=300, score_opponent=300),
        game_row(index=3, spread=20.0, wall_ms=2200.0, score_search=310, score_opponent=290),
    ]
    seeds = [expected_game_seed(base_seed, i) for i in range(games)]
    shared = {
        **M996_PACKAGE_FIELDS,
        "protocol": M996_PROTOCOL,
        "git_revision": "synthetic_git_revision_m996",
        "opponent_version": M996_PINNED_OPPONENT_VERSION,
        "search_decision_diagnostics": False,
        "scheduled_games": games,
        "games": games,
        "truncated_games": 0,
        "game_seeds": seeds,
    }
    baseline = {
        **shared,
        "experiment_id": "M-996-PAIRED-SYNTH-BASELINE",
        "arm": "baseline",
        "trials": M996_BASELINE_TRIALS,
        "turn_telemetry_jsonl": "synthetic/baseline/turns.jsonl",
        "m996_provenance": _synthetic_m996_provenance(turn_jsonl="synthetic/baseline/turns.jsonl"),
        "games_detail": baseline_detail,
    }
    candidate = {
        **shared,
        "experiment_id": "M-996-PAIRED-SYNTH-CANDIDATE",
        "arm": "candidate",
        "trials": M996_CANDIDATE_TRIALS,
        "turn_telemetry_jsonl": "synthetic/candidate/turns.jsonl",
        "m996_provenance": _synthetic_m996_provenance(turn_jsonl="synthetic/candidate/turns.jsonl"),
        "games_detail": candidate_detail,
    }
    return baseline, candidate


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline-panel", type=Path, required=True)
    parser.add_argument("--candidate-panel", type=Path, required=True)
    parser.add_argument("--base-seed", type=int, required=True)
    parser.add_argument("--games", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args(argv)

    if args.games < 1 or args.games % 2:
        print("--games must be a positive even integer", file=sys.stderr)
        return 2

    if args.output.exists() and not args.overwrite:
        print(f"refusing to overwrite {args.output}", file=sys.stderr)
        return 2

    for path, label in ((args.baseline_panel, "baseline"), (args.candidate_panel, "candidate")):
        if not path.is_file():
            print(f"missing {label} panel: {path}", file=sys.stderr)
            return 2

    def load_panel(path: Path) -> dict[str, Any]:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            raise AnalysisError(f"invalid JSON: {path}") from None
        if not isinstance(data, dict):
            raise AnalysisError(f"panel root must be an object: {path}")
        return data

    try:
        baseline_panel = load_panel(args.baseline_panel)
        candidate_panel = load_panel(args.candidate_panel)
        report = run_analysis(
            baseline_panel,
            candidate_panel,
            base_seed=args.base_seed,
            games=args.games,
        )
    except AnalysisError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    report["inputs"] = {
        "baseline_panel": str(args.baseline_panel),
        "candidate_panel": str(args.candidate_panel),
        "base_seed": args.base_seed,
        "games": args.games,
    }
    atomic_write_json(args.output, report)
    print(f"wrote {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())