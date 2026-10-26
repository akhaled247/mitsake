"""Sweep rollout_depth_ms_cap and measure depth-2 cap-hit rate (EX-182 court).

Uses a fixed decision trace: record PublicViews during one reference self-play, then
re-run search at each ms cap on the same positions (cap hit % vs ms is comparable).
"""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game, PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon

EX182_CANDIDATES = 12
EX182_TRIALS = 8
EX182_ROLLOUT_DEPTH = 2
EX182_POOL = "equity_score_union"
SELF_PLAY_BASE_SEED = 20263241
SELF_PLAY_MAX_DECISIONS = 24
TRACE_REFERENCE_MS_CAP = 1200.0
OPENING_REL = AI_VAULT_ROOT / "experiments" / "sample_opening.json"


def _git_head() -> str | None:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            capture_output=True,
            text=True,
            check=False,
            cwd=ROOT.parent,
        )
        if out.returncode == 0:
            return out.stdout.strip()
    except OSError:
        return None
    return None


def _agent(seed: int, ms_cap: float) -> SearchAgent:
    return SearchAgent(
        seed=seed,
        candidates=EX182_CANDIDATES,
        trials=EX182_TRIALS,
        rollout_depth=EX182_ROLLOUT_DEPTH,
        rollout_depth_ms_cap=ms_cap,
        candidate_pool=EX182_POOL,
        reply_eval="max_score",
        rollout_utility="legacy",
    )


def _copy_view(view: PublicView) -> PublicView:
    from collections import Counter

    return PublicView(
        board=view.board.copy(),
        rack=tuple(view.rack),
        unseen=Counter(view.unseen),
        opponent_rack_size=view.opponent_rack_size,
        bag_count=view.bag_count,
        scores=view.scores,
        player=view.player,
        lexicon=view.lexicon,
        endgame_mode=view.endgame_mode,
        consecutive_zeros=view.consecutive_zeros,
    )


def _collect_trace(lexicon, *, reference_ms_cap: float) -> list[PublicView]:
    opening_path = ROOT / OPENING_REL
    game = Game.load(str(opening_path), lexicon)
    agents = [
        _agent(SELF_PLAY_BASE_SEED, reference_ms_cap),
        _agent(SELF_PLAY_BASE_SEED + 1, reference_ms_cap),
    ]
    trace: list[PublicView] = []
    decisions = 0
    while not game.over and decisions < SELF_PLAY_MAX_DECISIONS:
        player = game.turn
        view = game.public_view(player)
        trace.append(_copy_view(view))
        move = agents[player].choose(view)
        game.apply(move)
        decisions += 1
    return trace


def _cap_fraction_on_trace(trace: list[PublicView], ms_cap: float) -> dict:
    cap_hits = 0
    rollout_ms_sum = 0.0
    wall_started = time.perf_counter()
    for view in trace:
        seed = SELF_PLAY_BASE_SEED + view.player
        agent = _agent(seed, ms_cap)
        agent.choose(view)
        stats = agent.last_stats
        assert stats is not None
        if stats.depth2_cap_hit:
            cap_hits += 1
        rollout_ms_sum += stats.rollout_elapsed_ms
    decisions = len(trace)
    wall_seconds = time.perf_counter() - wall_started
    frac = cap_hits / decisions if decisions else 0.0
    return {
        "ms_cap": ms_cap,
        "decisions": decisions,
        "depth2_cap_hits": cap_hits,
        "depth2_cap_hit_fraction": round(frac, 6),
        "depth2_cap_hit_percent": round(100.0 * frac, 2),
        "wall_seconds": round(wall_seconds, 3),
        "mean_rollout_elapsed_ms_per_decision": round(rollout_ms_sum / decisions, 3) if decisions else None,
    }


def _write_html(path: Path, report: dict) -> None:
    points = report["sweep"]
    xs = [p["ms_cap"] for p in points]
    ys = [p["depth2_cap_hit_percent"] for p in points]
    x_min, x_max = min(xs), max(xs)
    y_min, y_max = 0.0, 100.0
    width, height, pad_l, pad_r, pad_t, pad_b = 720, 420, 56, 24, 24, 48
    plot_w = width - pad_l - pad_r
    plot_h = height - pad_t - pad_b

    def x_px(x: float) -> float:
        if x_max == x_min:
            return pad_l + plot_w / 2
        return pad_l + (x - x_min) / (x_max - x_min) * plot_w

    def y_px(y: float) -> float:
        return pad_t + (1.0 - (y - y_min) / (y_max - y_min)) * plot_h

    poly = " ".join(f"{x_px(x):.1f},{y_px(y):.1f}" for x, y in zip(xs, ys, strict=True))
    circles = "\n".join(
        f'  <circle cx="{x_px(x):.1f}" cy="{y_px(y):.1f}" r="4" fill="#2563eb" />'
        f'<title>{x} ms: {y:.1f}%</title>'
        for x, y in zip(xs, ys, strict=True)
    )
    x_ticks = []
    for x in range(int(x_min), int(x_max) + 1, 500):
        px = x_px(float(x))
        x_ticks.append(
            f'<line x1="{px:.1f}" y1="{pad_t + plot_h}" x2="{px:.1f}" y2="{pad_t + plot_h + 6}" stroke="#666"/>'
            f'<text x="{px:.1f}" y="{height - 8}" text-anchor="middle" font-size="11" fill="#444">{x}</text>'
        )
    y_ticks = []
    for y in (0, 25, 50, 75, 100):
        py = y_px(y)
        y_ticks.append(
            f'<line x1="{pad_l - 6}" y1="{py:.1f}" x2="{pad_l}" y2="{py:.1f}" stroke="#666"/>'
            f'<text x="{pad_l - 10}" y="{py + 4:.1f}" text-anchor="end" font-size="11" fill="#444">{y}%</text>'
            f'<line x1="{pad_l}" y1="{py:.1f}" x2="{pad_l + plot_w}" y2="{py:.1f}" stroke="#e5e7eb"/>'
        )

    ref_ms = report["protocol"].get("trace_reference_ms_cap", TRACE_REFERENCE_MS_CAP)
    table_rows = "\n".join(
        f"<tr><td>{p['ms_cap']}</td><td>{p['depth2_cap_hit_percent']}</td>"
        f"<td>{p['depth2_cap_hits']}/{p['decisions']}</td><td>{p['wall_seconds']}</td></tr>"
        for p in points
    )
    git_head = report.get("git_head") or "?"
    engine = report.get("scrabble_engine", "?")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>Depth-2 cap-hit rate vs ms cap (EX-182 court)</title>
  <style>
    body {{ font-family: system-ui, sans-serif; margin: 24px; color: #111; max-width: 900px; }}
    h1 {{ font-size: 1.25rem; }}
    .meta {{ font-size: 0.875rem; color: #555; margin-bottom: 16px; }}
    table {{ border-collapse: collapse; margin-top: 20px; font-size: 0.875rem; }}
    th, td {{ border: 1px solid #ddd; padding: 6px 10px; text-align: right; }}
    th:first-child, td:first-child {{ text-align: left; }}
    th {{ background: #f3f4f6; }}
  </style>
</head>
<body>
  <h1>Depth-2 cap-hit rate vs rollout time cap</h1>
  <p class="meta">
    Court: EX-182 (k=12, trials=8, depth-2, equity_score_union). Fixed trace of
    {report["protocol"]["trace_decisions"]} decisions from self-play on
    <code>sample_opening.json</code> (reference cap {ref_ms} ms, base_seed={SELF_PLAY_BASE_SEED}).
    Each ms cap re-runs search on the same positions. Engine: <code>{engine}</code>, git <code>{git_head}</code>.
  </p>
  <svg width="{width}" height="{height}" role="img" aria-label="Cap hit percent vs ms cap">
    {''.join(y_ticks)}
    {''.join(x_ticks)}
    <polyline fill="none" stroke="#2563eb" stroke-width="2" points="{poly}" />
    {circles}
    <text x="{pad_l + plot_w / 2:.0f}" y="{height - 28}" text-anchor="middle" font-size="12" fill="#333">
      rollout_depth_ms_cap (ms)
    </text>
    <text x="16" y="{pad_t + plot_h / 2:.0f}" text-anchor="middle" font-size="12" fill="#333"
          transform="rotate(-90 16 {pad_t + plot_h / 2:.0f})">% searches with depth2_cap_hit</text>
  </svg>
  <table>
    <thead><tr><th>ms cap</th><th>cap hit %</th><th>hits / searches</th><th>wall (s)</th></tr></thead>
    <tbody>
    {table_rows}
    </tbody>
  </table>
</body>
</html>
"""
    path.write_text(html, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--min-ms", type=int, default=500)
    parser.add_argument("--max-ms", type=int, default=5000)
    parser.add_argument("--step-ms", type=int, default=250)
    parser.add_argument("--extra-ms", type=int, nargs="*", default=[1200])
    parser.add_argument(
        "--json-out",
        type=Path,
        default=AI_VAULT_ROOT / "experiments" / "diagnostics" / "ms_cap_sweep_depth2_cap_hits.json",
    )
    parser.add_argument(
        "--html-out",
        type=Path,
        default=AI_VAULT_ROOT / "experiments" / "diagnostics" / "ms_cap_sweep_depth2_cap_hits.html",
    )
    args = parser.parse_args()
    if args.step_ms <= 0:
        raise SystemExit("--step-ms must be positive")
    caps = list(range(args.min_ms, args.max_ms + 1, args.step_ms))
    if caps[-1] != args.max_ms:
        caps.append(args.max_ms)
    for extra in args.extra_ms or []:
        if extra not in caps:
            caps.append(extra)
    caps = sorted(set(caps))

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    print(f"Collecting trace (reference_ms_cap={TRACE_REFERENCE_MS_CAP}) ...", file=sys.stderr, flush=True)
    trace = _collect_trace(lexicon, reference_ms_cap=TRACE_REFERENCE_MS_CAP)
    print(f"Trace positions: {len(trace)}", file=sys.stderr, flush=True)

    sweep: list[dict] = []
    total_started = time.perf_counter()
    for i, ms_cap in enumerate(caps):
        print(f"[{i + 1}/{len(caps)}] ms_cap={ms_cap} ...", file=sys.stderr, flush=True)
        row = _cap_fraction_on_trace(trace, float(ms_cap))
        sweep.append(row)
        print(
            f"  cap_hit={row['depth2_cap_hit_percent']}% wall={row['wall_seconds']}s",
            file=sys.stderr,
            flush=True,
        )

    report = {
        "git_head": _git_head(),
        "scrabble_engine": os.environ.get("SCRABBLE_ENGINE", "rust"),
        "lexicon": lexicon.name,
        "frozen_court": "EX-182",
        "protocol": {
            "method": "fixed_trace_rerun",
            "opening": str(OPENING_REL),
            "self_play_base_seed": SELF_PLAY_BASE_SEED,
            "trace_reference_ms_cap": TRACE_REFERENCE_MS_CAP,
            "trace_decisions": len(trace),
            "kwargs": {
                "search_candidates": EX182_CANDIDATES,
                "search_trials": EX182_TRIALS,
                "search_rollout_depth": EX182_ROLLOUT_DEPTH,
                "search_candidate_pool": EX182_POOL,
            },
        },
        "sweep_range": {"min_ms": args.min_ms, "max_ms": args.max_ms, "step_ms": args.step_ms},
        "sweep": sweep,
        "total_wall_seconds": round(time.perf_counter() - total_started, 3),
    }

    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    args.json_out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    _write_html(args.html_out, report)
    print(json.dumps({"json_out": str(args.json_out), "html_out": str(args.html_out)}, indent=2))


if __name__ == "__main__":
    main()
