import hashlib
import statistics
from scripts.m1247_holdout_audit import (
    BOOTSTRAP_SEED,
    CLUSTERS,
    MASTER_SEED,
    WORLDS,
    _bootstrap,
    audit_records,
    np,
)


def _fixture():
    selected = []
    for i, seed in enumerate(range(20302611, 20302635)):
        roots = [{"key": [[0, j, "A", False]]} for j in range(6)]
        selected.append({
            "seed": seed,
            "source": "M1247",
            "candidate_roots": roots,
            "actions": {
                "independent": {"key": roots[0]["key"], "notation": f"A{i}"},
                "common_world": {"key": roots[1]["key"], "notation": f"B{i}"},
            },
            "simulations": {"independent": 24, "common_world": 30},
            "search_wall_ms": {"independent": 100.0, "common_world": 90.0},
        })
    frozen = {"status": "ACTIONS_FROZEN_BEFORE_HOLDOUT", "selected": selected}
    records = []
    for i, row in enumerate(selected):
        for w in range(WORLDS):
            assignment = int.from_bytes(hashlib.sha256(
                f"M1247:holdout:M1247:{row['seed']}:{w}:{MASTER_SEED}".encode()
            ).digest()[:8], "big")
            world_id = hashlib.sha256(f"{assignment}:M1247".encode()).hexdigest()[:20]
            arms = {}
            for arm, spread in (("independent", -1), ("common_world", 1)):
                root_wall = row["search_wall_ms"][arm]
                arms[arm] = {
                    "terminal": True,
                    "world_id": world_id,
                    "world_index": w,
                    "arm": arm,
                    "root_action": row["actions"][arm]["notation"],
                    "public_action_trace_sha256": "a" * 64,
                    "spread_actor_minus_opponent": spread,
                    "match_points": float(spread > 0),
                    "outcome": "W" if spread > 0 else "L",
                    "charged_wall_ms_by_seat": [root_wall, 20.0],
                    "root_selection_wall_ms": root_wall,
                    "game_total_charged_wall_ms": root_wall + 20.0,
                    "decisions_by_seat": [0, 1],
                    "continuation_searches": [{"player": 1, "wall_ms": 20.0,
                                                "deadline_overrun_ms": 0.0}],
                }
            records.append({
                "view_index": i,
                "world_index": w,
                "seed_cluster": row["seed"],
                "world_id": world_id,
                **arms,
                "paired_match_point_delta": 1.0,
                "paired_spread_delta": 2,
            })
    values = [1.0] * CLUSTERS
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    points_ci = _bootstrap(values, rng)
    spread_ci = _bootstrap([2.0] * CLUSTERS, rng)
    summary = {
        "status": "COMPLETE_SEEDLESS_FULLGAME_DIAGNOSTIC",
        "games": 2 * CLUSTERS * WORLDS,
        "independent_clusters": CLUSTERS,
        "paired_worlds_per_cluster": WORLDS,
        "cluster_match_point_delta_mean": 1.0,
        "cluster_match_point_delta_bootstrap_95_ci": points_ci,
        "cluster_spread_delta_mean": 2.0,
        "cluster_spread_delta_bootstrap_95_ci": spread_ci,
    }
    return frozen, records, summary


def test_m1247_holdout_audit_replays_mapping_and_bootstrap():
    frozen, progress, summary = _fixture()
    result = audit_records(frozen, progress, summary)
    assert result["stage"] == "integrity_pass"
    assert result["complete_games"] == 1536
    assert result["champion_promotion_authorized"] is False


def test_m1247_holdout_audit_rejects_world_mapping_error():
    frozen, progress, summary = _fixture()
    progress[0]["world_id"] = "incorrect"
    result = audit_records(frozen, progress, summary)
    assert result["stage"] == "integrity_failed"
    assert result["integrity_errors"]


def test_m1247_bootstrap_matches_registered_rng_sequence():
    values = [((i * 37) % 101) / 13.0 - 2.5 for i in range(CLUSTERS)]
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    registered = [statistics.fmean(rng.choice(values, size=CLUSTERS, replace=True))
                  for _ in range(20_000)]
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    replayed = _bootstrap(values, rng)
    expected = np.quantile(registered, [0.025, 0.975], method="linear")
    assert np.allclose(replayed, expected, rtol=0.0, atol=1e-14)


def test_m1247_holdout_audit_fails_closed_on_malformed_spread():
    frozen, progress, summary = _fixture()
    progress[0]["independent"]["spread_actor_minus_opponent"] = None
    result = audit_records(frozen, progress, summary)
    assert result["stage"] == "integrity_failed"
    assert result["integrity_errors"]
