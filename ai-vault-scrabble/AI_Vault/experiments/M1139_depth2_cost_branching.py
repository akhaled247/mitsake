"""M1139: relate historical depth-2 decision wall to public legal branching."""
from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from M1127_static_exchange_opportunity_diagnostic import parse_view

EXP = Path(__file__).resolve().parent
OUT = EXP / "M1139_results.json"
ROWS = EXP / "M1139_decisions.jsonl"


def action_key(action: dict) -> tuple:
    return tuple(sorted((int(p["row"]), int(p["col"]), str(p["letter"]).upper(), bool(p["is_blank"]))
                        for p in action.get("placements", [])))


def phase(bag: int) -> str:
    return "early" if bag >= 45 else "middle" if bag >= 20 else "late" if bag >= 7 else "bag_lt_7"


def ranks(values: list[float]) -> list[float]:
    order = sorted(range(len(values)), key=lambda i: values[i])
    output = [0.0] * len(values)
    left = 0
    while left < len(order):
        right = left + 1
        while right < len(order) and values[order[right]] == values[order[left]]:
            right += 1
        rank = (left + 1 + right) / 2
        for index in order[left:right]:
            output[index] = rank
        left = right
    return output


def spearman(x: list[float], y: list[float]) -> float | None:
    if len(x) < 2:
        return None
    a, b = ranks(x), ranks(y)
    ma, mb = statistics.mean(a), statistics.mean(b)
    cov = sum((u - ma) * (v - mb) for u, v in zip(a, b))
    va = sum((u - ma) ** 2 for u in a)
    vb = sum((v - mb) ** 2 for v in b)
    return cov / math.sqrt(va * vb) if va and vb else None


def percentile(values: list[float], q: float) -> float:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(q * len(ordered)))]


def main() -> int:
    if OUT.exists() or ROWS.exists():
        raise RuntimeError("M1139 artifacts already exist; refusing overwrite")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    started = time.perf_counter()
    rows: list[dict] = []
    cluster_rows: dict[int, list[dict]] = defaultdict(list)
    nonplays = Counter()
    trace_hashes = {}
    for cluster in range(1, 41):
        trace_path = EXP / f"M1126_depth2_cluster{cluster:02d}_game0.trace.jsonl"
        trace_hashes[trace_path.name] = hashlib.sha256(trace_path.read_bytes()).hexdigest()
        pending = None
        starts = completes = 0
        for line_number, line in enumerate(trace_path.read_text(encoding="utf-8").splitlines(), 1):
            event = json.loads(line)
            if event.get("event") == "decision_start":
                if pending is not None:
                    raise RuntimeError(f"unmatched decision_start in cluster {cluster} line {line_number}")
                pending = event
                starts += 1
                continue
            if event.get("event") != "decision_complete":
                continue
            if pending is None:
                raise RuntimeError(f"decision_complete without start in cluster {cluster} line {line_number}")
            completes += 1
            if event.get("engine") == "Mitsake":
                wall = float(event.get("wall_ms", -1))
                if not math.isfinite(wall) or wall < 0 or not event.get("valid", False):
                    raise RuntimeError(f"invalid wall/action record in cluster {cluster} line {line_number}")
                raw = pending["view"]
                view = parse_view(raw, lexicon)
                if (sum(view.unseen.values()) != view.opponent_rack_size + view.bag_count or
                    view.board.tile_count() + len(view.rack) + view.opponent_rack_size + view.bag_count != 100):
                    raise RuntimeError(f"public tile inventory mismatch in cluster {cluster} line {line_number}")
                action = event.get("action", {})
                kind = action.get("kind")
                if kind == "play":
                    legal = generate_plays(view.board, view.rack, lexicon)
                    if not any(move.placement_key() == action_key(action) for move in legal):
                        raise RuntimeError(f"recorded action illegal in cluster {cluster} line {line_number}")
                    row = {"cluster": cluster, "phase": phase(view.bag_count), "wall_ms": wall,
                           "legal_play_count": len(legal), "board_tiles": view.board.tile_count(),
                           "bag_count": view.bag_count}
                    rows.append(row)
                    cluster_rows[cluster].append(row)
                else:
                    nonplays[kind or "missing"] += 1
            pending = None
        if pending is not None or starts != completes:
            raise RuntimeError(f"trace pairing mismatch in cluster {cluster}: starts={starts}, completes={completes}")

    if len(cluster_rows) != 40:
        raise RuntimeError("not all 40 clusters contributed legal play decisions")
    correlations = {}
    for cluster, group in cluster_rows.items():
        correlations[cluster] = spearman([math.log1p(r["legal_play_count"]) for r in group],
                                         [math.log1p(r["wall_ms"]) for r in group])
    valid_cluster_corr = [v for v in correlations.values() if v is not None]
    overall = spearman([math.log1p(r["legal_play_count"]) for r in rows],
                       [math.log1p(r["wall_ms"]) for r in rows])
    rng = random.Random(1139)
    bootstrap = []
    for _ in range(10000):
        chosen = [rng.choice(valid_cluster_corr) for _ in valid_cluster_corr]
        bootstrap.append(statistics.mean(chosen))
    bootstrap.sort()
    ci = [bootstrap[249], bootstrap[9749]]
    top_threshold = percentile([r["wall_ms"] for r in rows], 0.90)
    top = [r for r in rows if r["wall_ms"] >= top_threshold]
    rest = [r for r in rows if r["wall_ms"] < top_threshold]
    top_to_rest_roots = statistics.median(r["legal_play_count"] for r in top) / statistics.median(r["legal_play_count"] for r in rest)
    by_phase = {}
    for name in ("early", "middle", "late", "bag_lt_7"):
        group = [r for r in rows if r["phase"] == name]
        if group:
            by_phase[name] = {"decisions": len(group), "median_wall_ms": statistics.median(r["wall_ms"] for r in group),
                              "median_legal_plays": statistics.median(r["legal_play_count"] for r in group),
                              "spearman_log_count_wall": spearman([math.log1p(r["legal_play_count"]) for r in group],
                                                                  [math.log1p(r["wall_ms"]) for r in group])}
    gate = overall is not None and overall >= 0.50 and ci[0] > 0 and top_to_rest_roots >= 2.0
    report = {"experiment": "M1139", "status": "COMPLETE_DESCRIPTIVE_DIAGNOSTIC",
              "runtime_seconds": time.perf_counter() - started, "clusters": 40,
              "legal_play_decisions": len(rows), "nonplay_decisions": dict(nonplays),
              "spearman_log_legal_count_vs_log_wall": overall, "cluster_bootstrap_95_ci": ci,
              "top_wall_decile_threshold_ms": top_threshold, "top_wall_decile_decisions": len(top),
              "top_to_remainder_median_legal_root_ratio": top_to_rest_roots,
              "top_wall_decile_median_wall_ms": statistics.median(r["wall_ms"] for r in top),
              "remainder_median_wall_ms": statistics.median(r["wall_ms"] for r in rest),
              "phase_summary": by_phase, "per_cluster_spearman": correlations,
              "branching_led_tail_gate": bool(gate), "trace_sha256": trace_hashes,
              "limitations": ["historical wall_ms is from M1126; no fresh timing was collected",
                              "root count is descriptive and does not identify internal search stage cost",
                              "forty game0 traces are clustered by seed; no strength inference"]}
    with ROWS.open("x", encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row, separators=(",", ":")) + "\n")
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("runtime_seconds", "legal_play_decisions", "nonplay_decisions",
              "spearman_log_legal_count_vs_log_wall", "cluster_bootstrap_95_ci",
              "top_to_remainder_median_legal_root_ratio", "branching_led_tail_gate")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
