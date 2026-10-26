"""Aggregate depth2_cap_hit_fraction from vault artifacts → HTML bar chart."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

import json
import html
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VAULT = AI_VAULT_ROOT / "experiments"
OUT = VAULT / "diagnostics" / "cap_hit_runs_catalog.html"


def _pct(frac: float | None) -> float:
    if frac is None:
        return 0.0
    return round(frac * 100.0, 2)


def _label_bench(path: Path, data: dict) -> str:
    ex = data.get("experiment_id") or path.stem
    opp = data.get("opponent_bot") or data.get("macondo_bot_code") or "?"
    ms = data.get("search_rollout_depth_ms_cap")
    reply = data.get("search_reply_eval", "max_score")
    gap = data.get("search_depth2_equity_gap_max")
    trials = data.get("trials")
    n = data.get("games") or len(data.get("games_detail") or [])
    bits = [str(ex), f"{n}g", str(opp)]
    if ms is not None:
        bits.append(f"{int(ms) if float(ms) == int(ms) else ms}ms")
    if reply and reply != "max_score":
        bits.append(reply)
    if gap is not None:
        bits.append(f"gap={gap}")
    if trials is not None:
        bits.append(f"t={trials}")
    return " · ".join(bits)


def _collect_bench_external() -> list[dict]:
    rows: list[dict] = []
    bench = VAULT / "bench-external"
    if not bench.is_dir():
        return rows
    for path in sorted(bench.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            continue
        diag = data.get("search_diagnostics") or {}
        frac = diag.get("depth2_cap_hit_fraction")
        if frac is None:
            continue
        rows.append(
            {
                "label": _label_bench(path, data),
                "pct": _pct(float(frac)),
                "kind": "panel",
                "source": path.relative_to(ROOT).as_posix(),
                "hits": diag.get("depth2_cap_hits_total"),
                "decisions": diag.get("search_decisions_total"),
            }
        )
    return rows


def _collect_profile_jsons() -> list[dict]:
    rows: list[dict] = []
    for path in sorted(VAULT.glob("**/*.json")):
        if "bench-external" in path.parts or "diagnostics" in path.parts:
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            continue

        def add(frac, label_suffix: str, hits=None, decisions=None):
            if frac is None:
                return
            rows.append(
                {
                    "label": f"{path.stem} {label_suffix}".strip(),
                    "pct": _pct(float(frac)),
                    "kind": "profile",
                    "source": path.relative_to(ROOT).as_posix(),
                    "hits": hits,
                    "decisions": decisions,
                }
            )

        if "depth2_cap_hit_fraction" in data:
            add(
                data.get("depth2_cap_hit_fraction"),
                data.get("mode") or data.get("fixture") or "",
                data.get("depth2_cap_hits"),
                data.get("search_decisions") or data.get("decisions"),
            )
        for key in ("self_play", "opening", "midgame", "trace_segments_at_1200ms"):
            block = data.get(key)
            if isinstance(block, dict) and "depth2_cap_hit_fraction" in block:
                add(
                    block.get("depth2_cap_hit_fraction"),
                    key,
                    block.get("depth2_cap_hits"),
                    block.get("decisions") or block.get("search_decisions"),
                )
        segments = data.get("trace_segments_at_1200ms")
        if isinstance(segments, dict):
            for seg_name, seg in segments.items():
                if isinstance(seg, dict) and "depth2_cap_hit_fraction" in seg:
                    add(
                        seg.get("depth2_cap_hit_fraction"),
                        f"trace/{seg_name}",
                        seg.get("depth2_cap_hits"),
                        seg.get("decisions"),
                    )
        for fixture in data.get("fixtures") or []:
            if isinstance(fixture, dict) and fixture.get("depth2_cap_hit_fraction") is not None:
                name = fixture.get("name") or fixture.get("fixture") or "fixture"
                add(
                    fixture.get("depth2_cap_hit_fraction"),
                    str(name),
                    fixture.get("depth2_cap_hits"),
                    fixture.get("search_decisions"),
                )
    return rows


def _collect_ms_sweep() -> list[dict]:
    path = VAULT / "diagnostics" / "ms_cap_sweep_depth2_cap_hits.json"
    if not path.is_file():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    rows: list[dict] = []
    for point in data.get("sweep") or []:
        ms = point.get("ms_cap")
        frac = point.get("depth2_cap_hit_fraction")
        if ms is None or frac is None:
            continue
        rows.append(
            {
                "label": f"sweep EX-182 trace @ {ms}ms",
                "pct": _pct(float(frac)),
                "kind": "sweep",
                "source": path.relative_to(ROOT).as_posix(),
                "hits": point.get("depth2_cap_hits"),
                "decisions": point.get("decisions"),
            }
        )
    return rows


def _dedupe_sort(rows: list[dict]) -> list[dict]:
    seen: set[tuple] = set()
    out: list[dict] = []
    for r in rows:
        key = (r["source"], r["label"], r["pct"])
        if key in seen:
            continue
        seen.add(key)
        out.append(r)
    out.sort(key=lambda r: (-r["pct"], r["label"]))
    return out


def _render_html(rows: list[dict]) -> str:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    n = len(rows)
    chart_h = 420
    margin_l, margin_b, margin_t = 56, 120, 40
    bar_w = max(4, min(14, int(1100 / max(n, 1))))
    width = margin_l + n * (bar_w + 3) + 40
    max_bar_h = chart_h - margin_b - margin_t

    bars_svg: list[str] = []
    labels_svg: list[str] = []
    for i, r in enumerate(rows):
        x = margin_l + i * (bar_w + 3)
        h = max(0.0, min(1.0, r["pct"] / 100.0)) * max_bar_h
        y = margin_t + (max_bar_h - h)
        color = {"sweep": "#6366f1", "panel": "#2563eb", "profile": "#059669"}.get(r["kind"], "#64748b")
        title = html.escape(
            f"{r['label']} — {r['pct']}%"
            + (
                f" ({r['hits']}/{r['decisions']})"
                if r.get("hits") is not None and r.get("decisions")
                else ""
            )
        )
        bars_svg.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w}" height="{h:.1f}" fill="{color}">'
            f"<title>{title}</title></rect>"
        )
        lx = x + bar_w / 2
        short = html.escape(r["label"][:28] + ("…" if len(r["label"]) > 28 else ""))
        labels_svg.append(
            f'<text x="{lx:.1f}" y="{chart_h - 8}" transform="rotate(-55 {lx:.1f} {chart_h - 8})" '
            f'text-anchor="end" font-size="8" fill="#333">{short}</text>'
        )

    grid = []
    for pct in (0, 25, 50, 75, 100):
        y = margin_t + max_bar_h * (1 - pct / 100)
        grid.append(f'<line x1="{margin_l}" y1="{y:.1f}" x2="{width - 20}" y2="{y:.1f}" stroke="#e5e7eb"/>')
        grid.append(
            f'<text x="{margin_l - 6}" y="{y + 4:.1f}" text-anchor="end" font-size="10" fill="#666">{pct}%</text>'
        )

    table_rows = "".join(
        f"<tr><td>{html.escape(r['label'])}</td><td>{r['pct']:.2f}</td>"
        f"<td>{html.escape(r['kind'])}</td><td><code>{html.escape(r['source'])}</code></td></tr>"
        for r in rows
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>Cap-hit fraction catalog</title>
  <style>
    body {{ font-family: system-ui, sans-serif; margin: 24px; color: #111; max-width: 1200px; }}
    h1 {{ font-size: 1.25rem; }}
    .meta {{ font-size: 0.875rem; color: #555; margin-bottom: 12px; }}
    .legend span {{ margin-right: 16px; font-size: 0.8rem; }}
    .swatch {{ display: inline-block; width: 12px; height: 12px; vertical-align: middle; margin-right: 4px; }}
    table {{ border-collapse: collapse; margin-top: 20px; font-size: 0.75rem; width: 100%; }}
    th, td {{ border: 1px solid #ddd; padding: 4px 8px; text-align: left; }}
    th {{ background: #f3f4f6; }}
    td:nth-child(2) {{ text-align: right; }}
    code {{ font-size: 0.7rem; word-break: break-all; }}
  </style>
</head>
<body>
  <h1>Depth-2 cap-hit fraction — all vault runs</h1>
  <p class="meta">Generated {now} by <code>scripts/build_cap_hit_runs_bar_chart.py</code>.
  {n} series. Fraction = decisions where depth-2 trial budget was exhausted (panel aggregate or profile).</p>
  <p class="legend">
    <span><i class="swatch" style="background:#2563eb"></i>panel (bench-external)</span>
    <span><i class="swatch" style="background:#6366f1"></i>ms sweep (fixed trace)</span>
    <span><i class="swatch" style="background:#059669"></i>profile JSON</span>
  </p>
  <svg width="{width}" height="{chart_h}" role="img" aria-label="Bar chart cap hit percent">
    {''.join(grid)}
    {''.join(bars_svg)}
    {''.join(labels_svg)}
    <text x="{width/2:.0f}" y="{chart_h - 2}" text-anchor="middle" font-size="11" fill="#333">run (sorted by cap-hit % desc)</text>
    <text x="12" y="{margin_t + max_bar_h/2:.0f}" text-anchor="middle" font-size="11" fill="#333"
          transform="rotate(-90 12 {margin_t + max_bar_h/2:.0f})">cap-hit %</text>
  </svg>
  <table>
    <thead><tr><th>Label</th><th>%</th><th>Kind</th><th>Source</th></tr></thead>
    <tbody>{table_rows}</tbody>
  </table>
</body>
</html>"""


def main() -> int:
    rows = _collect_bench_external() + _collect_profile_jsons() + _collect_ms_sweep()
    rows = _dedupe_sort(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(_render_html(rows), encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)} ({len(rows)} bars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
