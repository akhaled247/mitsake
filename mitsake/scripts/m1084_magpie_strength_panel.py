"""Run a frozen, seat-swapped MAGPIE-vs-champion exploratory strength panel."""
from __future__ import annotations

import argparse
import json
import math
import random
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.lexicon import Lexicon
from scripts import m1083_magpie_feasibility as adapter

PANEL_ID = "M1088 official-table MAGPIE panel with pre-game startup recovery"
DATA_COMMIT = "130416c41b961a4b31550d5796867517630aae16"
TABLE_SHA256 = "34c072d285e64973cfa0bd044f4d70f128677578c30993a35d85a5c607bc0417"
TABLE_SIZE = 397459
BOOTSTRAP_SEED = 1084
BOOTSTRAP_REPLICATES = 20000


def _percentile(sorted_values: list[float], p: float) -> float:
    position = (len(sorted_values) - 1) * p
    low = math.floor(position)
    high = math.ceil(position)
    fraction = position - low
    return sorted_values[low] * (1.0 - fraction) + sorted_values[high] * fraction


def cluster_outcome(games: list[dict]) -> dict:
    if len(games) != 2 or {g["magpie_seat"] for g in games} != {0, 1}:
        raise ValueError("each cluster must contain exactly both seat assignments")
    if len({g["source_seed"] for g in games}) != 1:
        raise ValueError("seat-swapped games must share one source seed")
    points = 0.0
    wins = draws = losses = 0
    spread = 0.0
    magpie_wall = 0.0
    champion_wall = 0.0
    for game in games:
        if game["forfeit_player"] is not None or game["end_reason"] not in ("playout", "six_zeros"):
            raise ValueError("incomplete or forfeited game cannot enter the panel analysis")
        if game["winner"] is None:
            points += 0.5
            draws += 1
        elif game["winner"] == game["magpie_seat"]:
            points += 1.0
            wins += 1
        else:
            losses += 1
        signed_spread = game["spread"] if game["magpie_seat"] == 0 else -game["spread"]
        spread += signed_spread / 2.0
        magpie_wall += game["charged_game_wall_ms_by_engine"]["MAGPIE"]
        champion_wall += game["charged_game_wall_ms_by_engine"]["Mitsake champion"]
    return {
        "seed": games[0]["source_seed"],
        "magpie_match_points": points / 2.0,
        "magpie_wins": wins,
        "draws": draws,
        "magpie_losses": losses,
        "magpie_mean_spread": spread,
        "magpie_wall_ms": magpie_wall,
        "champion_wall_ms": champion_wall,
    }


def bootstrap_summary(clusters: list[dict]) -> dict:
    if not clusters:
        raise ValueError("no completed clusters")
    rng = random.Random(BOOTSTRAP_SEED)
    score_values = [float(c["magpie_match_points"]) for c in clusters]
    spread_values = [float(c["magpie_mean_spread"]) for c in clusters]
    boot_score: list[float] = []
    boot_spread: list[float] = []
    n = len(clusters)
    for _ in range(BOOTSTRAP_REPLICATES):
        indexes = [rng.randrange(n) for _ in range(n)]
        boot_score.append(sum(score_values[i] for i in indexes) / n)
        boot_spread.append(sum(spread_values[i] for i in indexes) / n)
    boot_score.sort()
    boot_spread.sort()
    return {
        "clusters": n,
        "games": n * 2,
        "magpie_wins": sum(int(c["magpie_wins"]) for c in clusters),
        "draws": sum(int(c["draws"]) for c in clusters),
        "magpie_losses": sum(int(c["magpie_losses"]) for c in clusters),
        "magpie_score_rate": sum(score_values) / n,
        "magpie_score_rate_ci95_cluster_bootstrap": [
            _percentile(boot_score, 0.025), _percentile(boot_score, 0.975)
        ],
        "paired_score_rate_delta_vs_0_5": sum(score_values) / n - 0.5,
        "paired_score_rate_delta_ci95_cluster_bootstrap": [
            _percentile(boot_score, 0.025) - 0.5,
            _percentile(boot_score, 0.975) - 0.5,
        ],
        "magpie_mean_spread_per_game": sum(spread_values) / n,
        "magpie_mean_spread_ci95_cluster_bootstrap": [
            _percentile(boot_spread, 0.025), _percentile(boot_spread, 0.975)
        ],
        "charged_wall_total_ms": {
            "MAGPIE": sum(float(c["magpie_wall_ms"]) for c in clusters),
            "Mitsake champion": sum(float(c["champion_wall_ms"]) for c in clusters),
        },
        "bootstrap_replicates": BOOTSTRAP_REPLICATES,
        "bootstrap_rng_seed": BOOTSTRAP_SEED,
        "unit": "seat-swapped seed cluster",
    }


def audit_search_provenance(progress_path: Path) -> dict:
    magpie_decisions = 0
    exact_decisions = 0
    for line_number, line in enumerate(progress_path.read_text(encoding="utf-8").splitlines(), 1):
        row = json.loads(line)
        if row.get("event_type") != "completed_decision" or row.get("actor") != "MAGPIE":
            continue
        magpie_decisions += 1
        view = row["public_view_before"]
        provenance = row["search_provenance"]
        if view["bag_count"] == 0:
            exact_decisions += 1
            if (provenance.get("mode") != "exact_bag_empty" or not provenance.get("exact_complete")
                    or provenance.get("status") != "finished"
                    or provenance.get("rack_policy") != "publicly_deduced_empty_bag"):
                raise ValueError(f"incomplete exact-search provenance at line {line_number}")
        elif (provenance.get("mode") != "monte_carlo_native_unseen"
              or not isinstance(provenance.get("iterations"), int)
              or provenance["iterations"] <= 0
              or provenance.get("rack_policy") != "magpie_native_random_unseen"):
            raise ValueError(f"invalid nonempty-bag simulation provenance at line {line_number}")
    if magpie_decisions == 0:
        raise ValueError("trace has no MAGPIE decisions")
    return {"magpie_decisions": magpie_decisions, "finished_exact_decisions": exact_decisions}


def _audit_last_game(progress_path: Path, offset: int, lexicon: Lexicon) -> tuple[dict, dict]:
    """Audit the just-finished game before allowing the next seat or seed."""
    with progress_path.open("rb") as stream:
        stream.seek(offset)
        segment = stream.read()
    scratch = REPO / ".tools"
    scratch.mkdir(parents=True, exist_ok=True)
    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(prefix="m1084-audit-", suffix=".jsonl",
                                         dir=scratch, delete=False) as temp:
            temp.write(segment)
            temp_path = Path(temp.name)
        trace = adapter.audit_trace(temp_path, lexicon)
        search = audit_search_provenance(temp_path)
        if trace["games"] != 1:
            raise ValueError("the latest durable segment is not exactly one complete game")
        return trace, search
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-seed", required=True, type=int)
    parser.add_argument("--clusters", required=True, type=int)
    parser.add_argument("--progress", required=True, type=Path)
    parser.add_argument("--cluster-progress", required=True, type=Path)
    parser.add_argument("--summary", required=True, type=Path)
    args = parser.parse_args()
    outputs = (args.progress, args.cluster_progress, args.summary)
    if any(path.exists() for path in outputs):
        raise FileExistsError("panel output exists; refusing overwrite or seed reuse")
    table = adapter.MAGPIE_DATA / "strategy" / "winpct_english.csv"
    actual_hash = adapter.sha256(table)
    if actual_hash != TABLE_SHA256 or table.stat().st_size != TABLE_SIZE:
        raise RuntimeError(f"official MAGPIE table mismatch: sha256={actual_hash}, bytes={table.stat().st_size}")
    if args.clusters <= 0:
        raise ValueError("clusters must be positive")
    lexicon = Lexicon(adapter.LEXICON_FILE.read_text(encoding="utf-8").splitlines(),
                      name="NWL23", path=str(adapter.LEXICON_FILE))
    args.progress.parent.mkdir(parents=True, exist_ok=True)
    args.cluster_progress.parent.mkdir(parents=True, exist_ok=True)
    args.progress.write_text("", encoding="utf-8")
    cluster_summaries: list[dict] = []
    with args.cluster_progress.open("x", encoding="utf-8", buffering=1) as cluster_file:
        for offset in range(args.clusters):
            seed = args.base_seed + offset
            pair = []
            for seat in (1, 0):
                offset = args.progress.stat().st_size
                game = adapter.run_game(seed, seat, progress_path=args.progress, lexicon=lexicon)
                game_trace, game_search = _audit_last_game(args.progress, offset, lexicon)
                if game["forfeit_player"] is not None or game["end_reason"] not in ("playout", "six_zeros"):
                    raise ValueError(f"game {seed}, seat {seat} ended without a valid terminal result")
                cluster_file.write(json.dumps({
                    "event_type": "game_verified", "seed": seed, "magpie_seat": seat,
                    "game": game, "trace_audit": game_trace, "search_audit": game_search,
                }, sort_keys=True) + "\n")
                cluster_file.flush()
                pair.append(game)
            outcome = cluster_outcome(pair)
            record = {
                "event_type": "cluster_complete", "seed": seed,
                "games": pair, "cluster_outcome": outcome,
            }
            cluster_file.write(json.dumps(record, sort_keys=True) + "\n")
            cluster_file.flush()
            cluster_summaries.append(outcome)
    trace_audit = adapter.audit_trace(args.progress, lexicon)
    search_audit = audit_search_provenance(args.progress)
    if trace_audit["games"] != 2 * args.clusters:
        raise ValueError("trace game count does not equal the frozen seat-swapped design")
    summary = {
        "experiment": PANEL_ID,
        "base_seed": args.base_seed,
        "clusters": args.clusters,
        "all_games_completed": True,
        "seed_block": [args.base_seed, args.base_seed + args.clusters - 1],
        "comparison": "current Mitsake champion vs MAGPIE v0.2.0",
        "primary": "MAGPIE win/draw match-point rate, paired by seed cluster",
        "strength_inference": "exploratory; report cluster bootstrap interval, no promotion",
        "table": {
            "source": "official jvc56/MAGPIE-DATA",
            "data_commit": DATA_COMMIT,
            "path": "data/strategy/winpct_english.csv",
            "sha256": TABLE_SHA256,
            "bytes": TABLE_SIZE,
            "documented_training": "10 million CSW24 self-play games; English tile distribution",
            "heldout_domain_limit": "games use NWL23; table training lexicon is CSW24",
        },
        "magpie_sha256": adapter.EXPECTED_MAGPIE_SHA256,
        "magpie_source_commit": "ee66d1627a30082281916c3d7d90c05f67689d8f",
        "rules_lexicon": "NWL23",
        "workers_each": 4,
        "clock_cap_ms_per_side_per_game": adapter.GAME_CLOCK_MS,
        "magpie_simulation_cap_seconds": adapter.SEARCH_TLIM_SECONDS,
        "magpie_simulation_plies": adapter.SEARCH_PLIES,
        "magpie_exact_endgame_cap_seconds": adapter.ENDGAME_TLIM_SECONDS,
        "champion": {"depth": 1, "candidates": 6, "trials": 4, "rollout": "legacy/max_score"},
        "trace_audit": trace_audit,
        "search_provenance_audit": search_audit,
        "statistics": bootstrap_summary(cluster_summaries),
        "runner_sha256": adapter.sha256(Path(__file__).resolve()),
        "adapter_sha256": adapter.sha256(Path(adapter.__file__).resolve()),
        "progress_path": str(args.progress),
        "cluster_progress_path": str(args.cluster_progress),
    }
    args.summary.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: summary[k] for k in ("experiment", "clusters", "trace_audit", "search_provenance_audit", "statistics")}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
