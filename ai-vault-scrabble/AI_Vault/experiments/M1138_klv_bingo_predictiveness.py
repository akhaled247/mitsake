"""M1138: outcome-blind association of KLV leaves and post-refill bingoability."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
import time
from collections import Counter
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from scrabble_engine.agents import _rank_search_candidates
from scrabble_engine.board import Board
from scrabble_engine.evaluate import leave_value, remaining_letters
from scrabble_engine.klv2_reader import configured_klv2_path, lexicon_uses_klv2
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.tiles import Tile
from M1127_static_exchange_opportunity_diagnostic import parse_view

EXP = Path(__file__).resolve().parent
FIX = EXP / "M1138_frozen_fixtures.json"
PROGRESS = EXP / "M1138_progress.jsonl"
OUT = EXP / "M1138_results.json"
SAMPLES = 128


def phase(bag: int) -> str | None:
    return "early" if bag >= 45 else "middle" if bag >= 20 else "late" if bag >= 7 else None


def action_key(action: dict) -> tuple:
    return tuple(sorted((int(p["row"]), int(p["col"]), str(p["letter"]).upper(), bool(p["is_blank"]))
                        for p in action.get("placements", [])))


def move_id(move) -> str:
    return hashlib.sha256(repr(move.placement_key()).encode("utf-8")).hexdigest()[:16]


def select_fixtures(lexicon) -> list[dict]:
    selected: dict[tuple[int, str], dict] = {}
    for cluster in range(37, 41):
        path = EXP / f"M1126_depth2_cluster{cluster:02d}_game0.trace.jsonl"
        pending = None
        for line in path.read_text(encoding="utf-8").splitlines():
            event = json.loads(line)
            if event.get("event") == "decision_start":
                pending = event
                continue
            if event.get("event") != "decision_complete" or pending is None:
                continue
            if event.get("engine") != "Mitsake":
                pending = None
                continue
            raw = pending["view"]
            ph = phase(int(raw["bag_count"]))
            action = event.get("action", {})
            if ph and (cluster, ph) not in selected and action.get("kind") == "play" and len(raw["rack"]) == 7:
                view = parse_view(raw, lexicon)
                plays = generate_plays(view.board, view.rack, lexicon)
                roots = _rank_search_candidates(plays, view, candidates=6, candidate_pool="equity")
                legal = any(m.placement_key() == action_key(action) for m in plays)
                if legal and len(roots) >= 6:
                    payload = json.dumps({"view": raw, "action": action}, sort_keys=True, separators=(",", ":"))
                    selected[(cluster, ph)] = {
                        "cluster": cluster, "phase": ph, "view": raw, "action": action,
                        "view_action_sha256": hashlib.sha256(payload.encode("utf-8")).hexdigest(),
                        "root_ids": [move_id(m) for m in roots[:6]],
                    }
            pending = None
    expected = {(cluster, ph) for cluster in range(37, 41) for ph in ("early", "middle", "late")}
    if set(selected) != expected:
        missing = sorted(expected - set(selected))
        raise RuntimeError(f"M1138 full-cohort preflight failed; missing eligible cluster/phase views: {missing}")
    return [selected[(cluster, ph)] for cluster in range(37, 41) for ph in ("early", "middle", "late")]


def average_ranks(values: list[float]) -> list[float]:
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [0.0] * len(values)
    start = 0
    while start < len(order):
        end = start + 1
        while end < len(order) and values[order[end]] == values[order[start]]:
            end += 1
        rank = (start + 1 + end) / 2.0
        for j in range(start, end):
            ranks[order[j]] = rank
        start = end
    return ranks


def spearman(x: list[float], y: list[float]) -> float | None:
    if len(x) < 2:
        return None
    a, b = average_ranks(x), average_ranks(y)
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    cov = sum((u - ma) * (v - mb) for u, v in zip(a, b))
    va = sum((u - ma) ** 2 for u in a)
    vb = sum((v - mb) ** 2 for v in b)
    return cov / (va * vb) ** 0.5 if va and vb else None


@lru_cache(maxsize=32768)
def intrinsic_bingo(rack_tokens: tuple[str, ...], lexicon_name: str) -> bool:
    rack = [Tile("?", True) if token == "?" else Tile(token, False) for token in rack_tokens]
    return any(len(move.placements) == 7 for move in generate_plays(Board(), rack, get_cached_lexicon(str(default_lexicon_path()))))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("preflight", "execute"))
    args = parser.parse_args()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    if not lexicon_uses_klv2(lexicon.name):
        raise RuntimeError("local NWL23 KLV2 is unavailable")
    if args.mode == "preflight":
        if FIX.exists() or PROGRESS.exists() or OUT.exists():
            raise RuntimeError("M1138 output already exists; refusing to overwrite")
        fixtures = select_fixtures(lexicon)
        manifest = {"experiment": "M1138", "preflight": "PASS_BEFORE_SAMPLING", "samples_per_root": SAMPLES,
                    "fixtures": fixtures}
        FIX.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"preflight": manifest["preflight"], "views": len(fixtures),
                          "clusters": sorted({r["cluster"] for r in fixtures}),
                          "phase_counts": dict(Counter(r["phase"] for r in fixtures))}, indent=2))
        return 0

    if not FIX.exists() or PROGRESS.exists() or OUT.exists():
        raise RuntimeError("execute requires a fresh frozen manifest and absent progress/results")
    manifest = json.loads(FIX.read_text(encoding="utf-8"))
    if manifest.get("preflight") != "PASS_BEFORE_SAMPLING" or len(manifest.get("fixtures", [])) != 12:
        raise RuntimeError("frozen cohort manifest is not complete")
    started = time.perf_counter()
    progress_rows = []
    clusters: dict[int, list[float]] = {c: [] for c in range(37, 41)}
    phase_rows: dict[str, list[float]] = {p: [] for p in ("early", "middle", "late")}
    for view_index, fixture in enumerate(manifest["fixtures"]):
        view = parse_view(fixture["view"], lexicon)
        if sum(view.unseen.values()) != view.opponent_rack_size + view.bag_count:
            raise RuntimeError("public unseen inventory mismatch")
        plays = generate_plays(view.board, view.rack, lexicon)
        roots = _rank_search_candidates(plays, view, candidates=6, candidate_pool="equity")[:6]
        if [move_id(m) for m in roots] != fixture["root_ids"]:
            raise RuntimeError("regenerated roots differ from frozen preflight")
        expanded = [token for token, count in view.unseen.items() for _ in range(count)]
        root_rows = []
        for root_index, move in enumerate(roots):
            leave = remaining_letters(view.rack, move.placements)
            draw_count = min(len(move.placements), view.bag_count)
            if len(leave) + draw_count != 7:
                raise RuntimeError("M1138 requires seven-tile post-refill racks")
            seed_material = f"M1138|{fixture['view_action_sha256']}|draws"
            draws_rng = random.Random(int(hashlib.sha256(seed_material.encode()).hexdigest()[:16], 16))
            hits = 0
            for sample_index in range(SAMPLES):
                draw = draws_rng.sample(expanded, draw_count)
                full_rack = tuple(sorted([*leave, *draw]))
                if len(full_rack) != 7:
                    raise RuntimeError("sampled rack is not seven tiles")
                hits += intrinsic_bingo(full_rack, lexicon.name)
            root_rows.append({"root_id": fixture["root_ids"][root_index], "root_index": root_index,
                              "leave": leave, "klv2_leave": leave_value(leave, lexicon_name=lexicon.name),
                              "bingo_hits": hits, "draws": SAMPLES, "post_refill_bingo_probability": hits / SAMPLES})
        corr = spearman([x["klv2_leave"] for x in root_rows], [x["post_refill_bingo_probability"] for x in root_rows])
        row = {"phase": fixture["phase"], "cluster": fixture["cluster"],
               "view_action_sha256": fixture["view_action_sha256"], "within_view_spearman": corr,
               "roots": root_rows, "public_inventory_conserved": True}
        progress_rows.append(row)
        if corr is not None:
            clusters[fixture["cluster"]].append(corr)
            phase_rows[fixture["phase"]].append(corr)
        with PROGRESS.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(row, separators=(",", ":")) + "\n")
            stream.flush()
        print(f"view={view_index+1}/12 cluster={fixture['cluster']} phase={fixture['phase']} rho={corr}", flush=True)

    cluster_means = {c: sum(v) / len(v) for c, v in clusters.items() if v}
    valid_views = [rho for vals in clusters.values() for rho in vals]
    bootstrap = []
    if len(cluster_means) == 4 and valid_views:
        rng = random.Random(1138)
        keys = sorted(cluster_means)
        for _ in range(10000):
            picked = [cluster_means[rng.choice(keys)] for __ in keys]
            bootstrap.append(sum(picked) / len(picked))
    ci = ([sorted(bootstrap)[249], sorted(bootstrap)[9749]] if bootstrap else None)
    mean_rho = sum(valid_views) / len(valid_views) if valid_views else None
    report = {"experiment": "M1138", "status": "COMPLETE_EXPLORATORY_DIAGNOSTIC",
              "runtime_seconds": time.perf_counter() - started, "samples_per_root": SAMPLES,
              "root_count": sum(len(x["roots"]) for x in progress_rows), "view_count": len(progress_rows),
              "independent_cluster_count": len(cluster_means), "mean_within_view_spearman": mean_rho,
              "cluster_bootstrap_95_ci": ci,
              "phase_mean_spearman": {p: (sum(v) / len(v) if v else None) for p, v in phase_rows.items()},
              "cluster_mean_spearman": cluster_means, "views": progress_rows,
              "lexicon_path": str(default_lexicon_path()),
              "klv2_path": str(configured_klv2_path()),
              "klv2_sha256": hashlib.sha256(configured_klv2_path().read_bytes()).hexdigest(),
              "limitations": ["only four independent M1126 clusters; the cluster interval is exploratory",
                              "M1126 is historical development data; no game outcomes were selected or used",
                              "intrinsic empty-board bingo availability is not board-specific scoring or win probability",
                              "no source/default change, match, or strength inference"]}
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("runtime_seconds", "view_count", "root_count",
              "mean_within_view_spearman", "cluster_bootstrap_95_ci", "phase_mean_spearman")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
