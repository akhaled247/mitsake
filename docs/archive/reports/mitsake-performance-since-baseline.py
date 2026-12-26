#!/usr/bin/env python3
"""Render the recorded Mitsake strength evidence as a self-contained SVG."""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = ROOT / "reports/mitsake-performance-since-baseline.svg"


def read(name: str) -> dict:
    return json.loads((EXP / name).read_text(encoding="utf-8-sig"))


def f(x: float) -> str:
    return f"{x:.2f}"


def esc(s: str) -> str:
    return html.escape(s, quote=True)


hy = read("HY-001.json")
p0 = read("BENCH-champion_vs_heuristic_20261601_40games_2026-10-16.json")
ex041 = read("EX-041_guard_vs_heuristic_20261601_40games.json")
m794 = read("M-794_aggregate.json")
m951 = read("M-951/analysis.json")
ex041_report = (EXP / "EX-041_score_sacrifice_guard_results.md").read_text(encoding="utf-8-sig")
paired_match = re.search(
    r"Paired Δspread \(guard − champion\), same 40 seeds: \*\*\+?([\d.]+)\*\*, 95% CI \*\*\+?([\d.]+) to \+?([\d.]+)\*\*",
    ex041_report,
)
if not paired_match:
    raise RuntimeError("Could not read the recorded EX-041 paired interval")
ex041_delta = tuple(map(float, paired_match.groups()))

absolute = [
    {"id": "HY-001", "label": "Heuristic vs greedy", "n": hy["games"], "mean": hy["mean_spread"], "lo": hy["spread_ci95"][0], "hi": hy["spread_ci95"][1], "color": "#86a8ff"},
    {"id": "P0", "label": "Legacy champion vs heuristic", "n": p0["games"], "mean": p0["mean_spread"], "lo": p0["spread_ci95"][0], "hi": p0["spread_ci95"][1], "color": "#ff9585"},
    {"id": "EX-041", "label": "Guard champion vs heuristic", "n": ex041["games"], "mean": ex041["mean_spread"], "lo": ex041["spread_ci95"][0], "hi": ex041["spread_ci95"][1], "color": "#67d5a1"},
]
for arm, label in (("control", "Fixed depth 2 vs Macondo"), ("adaptive", "Adaptive depth 4 vs Macondo")):
    q = m794["arms"][arm]["absolute_spread_t95"]
    absolute.append({"id": "M-794", "label": label, "n": q["n"], "mean": q["mean"], "lo": q["lower"], "hi": q["upper"], "color": "#ffbf69" if arm == "control" else "#67d5a1"})
for arm, label in (("independent_sampling", "Independent sampling vs Macondo"), ("common_world_sampling", "Common-world sampling vs Macondo")):
    q = m951["absolute_spread"][arm]
    absolute.append({"id": "M-951", "label": label, "n": q["n"], "mean": q["mean"], "lo": q["lower"], "hi": q["upper"], "color": "#ffbf69" if arm == "independent_sampling" else "#c6a5ff"})

paired = [
    {"id": "EX-041", "label": "Guard vs legacy champion", "n": 40, "mean": ex041_delta[0], "lo": ex041_delta[1], "hi": ex041_delta[2], "status": "Promoted", "color": "#67d5a1"},
    {"id": "M-794", "label": "Adaptive depth 4 vs fixed depth 2", "n": 8, "mean": m794["comparisons"]["adaptive"]["paired_delta_vs_control_t95"]["mean"], "lo": m794["comparisons"]["adaptive"]["paired_delta_vs_control_t95"]["lower"], "hi": m794["comparisons"]["adaptive"]["paired_delta_vs_control_t95"]["upper"], "status": "Inconclusive", "color": "#ffbf69"},
    {"id": "M-951", "label": "Common-world vs independent", "n": 20, "mean": m951["paired_spread_delta"]["mean"], "lo": m951["paired_spread_delta"]["lower"], "hi": m951["paired_spread_delta"]["upper"], "status": "No advance", "color": "#c6a5ff"},
]

W, H = 1660, 980
parts = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">
<title id="title">Mitsake measured performance evidence from the earliest recorded baseline</title>
<desc id="desc">Two forest plots show absolute mean spread against each study's named opponent and paired treatment-minus-control spread, with 95 percent confidence intervals. Only EX-041 was promoted; M-794 and M-951 were inconclusive. M-001 was not present in the repository; HY-001 is the earliest quantified baseline.</desc>
<rect width="100%" height="100%" fill="#101722"/>
<text x="64" y="64" fill="#f3f6fb" font-family="system-ui, sans-serif" font-size="34" font-weight="700">Mitsake: measured strength evidence since the earliest recorded baseline</text>
<text x="66" y="99" fill="#b8c4d6" font-family="system-ui, sans-serif" font-size="17">Points are mean score spread (points/game); bars show the recorded 95% interval. Positive favors Mitsake.</text>
<rect x="52" y="128" width="770" height="660" rx="16" fill="#172231" stroke="#2b3a4d"/>
<rect x="842" y="128" width="766" height="660" rx="16" fill="#172231" stroke="#2b3a4d"/>
<text x="78" y="168" fill="#eaf0f8" font-family="system-ui, sans-serif" font-size="21" font-weight="650">A. Absolute spread against each study's opponent</text>
<text x="868" y="168" fill="#eaf0f8" font-family="system-ui, sans-serif" font-size="21" font-weight="650">B. Paired change vs matched control</text>
''']

# Panel A axis: -100 to +100 points/game.
ax0, ax1 = 375, 785
def sx_a(v: float) -> float: return ax0 + (v + 100) / 200 * (ax1 - ax0)
for t in (-100, -50, 0, 50, 100):
    x = sx_a(t)
    parts.append(f'<line x1="{f(x)}" y1="200" x2="{f(x)}" y2="690" stroke="{"#93a4b8" if t == 0 else "#2b3a4d"}" stroke-width="{"2" if t == 0 else "1"}"/>')
    parts.append(f'<text x="{f(x)}" y="713" text-anchor="middle" fill="#9eacbf" font-family="system-ui, sans-serif" font-size="13">{t:+d}</text>')
parts.append('<text x="580" y="744" text-anchor="middle" fill="#9eacbf" font-family="system-ui, sans-serif" font-size="14">Mean spread (points/game)</text>')
for i, row in enumerate(absolute):
    y = 226 + i * 62
    parts.append(f'<text x="78" y="{y+4}" fill="#78b7ff" font-family="system-ui, sans-serif" font-size="13" font-weight="700">{esc(row["id"])}</text>')
    parts.append(f'<text x="142" y="{y+4}" fill="#dce5f0" font-family="system-ui, sans-serif" font-size="14">{esc(row["label"])} <tspan fill="#91a0b4">(n={row["n"]})</tspan></text>')
    parts.append(f'<line x1="{f(sx_a(row["lo"]))}" y1="{y}" x2="{f(sx_a(row["hi"]))}" y2="{y}" stroke="{row["color"]}" stroke-width="3"/>')
    for v in (row["lo"], row["hi"]):
        parts.append(f'<line x1="{f(sx_a(v))}" y1="{y-6}" x2="{f(sx_a(v))}" y2="{y+6}" stroke="{row["color"]}" stroke-width="2"/>')
    parts.append(f'<circle cx="{f(sx_a(row["mean"]))}" cy="{y}" r="6" fill="{row["color"]}" stroke="#101722" stroke-width="2"/>')
    parts.append(f'<text x="{f(sx_a(row["mean"]))}" y="{y-10}" text-anchor="middle" fill="#eaf0f8" font-family="system-ui, sans-serif" font-size="12">{row["mean"]:+.1f}</text>')

# Panel B: paired treatment-minus-control.
bx0, bx1 = 1190, 1560
def sx_b(v: float) -> float: return bx0 + (v + 100) / 200 * (bx1 - bx0)
for t in (-100, -50, 0, 50, 100):
    x = sx_b(t)
    parts.append(f'<line x1="{f(x)}" y1="200" x2="{f(x)}" y2="510" stroke="{"#93a4b8" if t == 0 else "#2b3a4d"}" stroke-width="{"2" if t == 0 else "1"}"/>')
    parts.append(f'<text x="{f(x)}" y="534" text-anchor="middle" fill="#9eacbf" font-family="system-ui, sans-serif" font-size="13">{t:+d}</text>')
parts.append('<text x="1375" y="564" text-anchor="middle" fill="#9eacbf" font-family="system-ui, sans-serif" font-size="14">Treatment − control (points/game)</text>')
for i, row in enumerate(paired):
    y = 252 + i * 104
    parts.append(f'<text x="868" y="{y-10}" fill="#78b7ff" font-family="system-ui, sans-serif" font-size="13" font-weight="700">{esc(row["id"])} · n={row["n"]}</text>')
    parts.append(f'<text x="868" y="{y+12}" fill="#dce5f0" font-family="system-ui, sans-serif" font-size="14">{esc(row["label"])} — {esc(row["status"])} </text>')
    parts.append(f'<line x1="{f(sx_b(row["lo"]))}" y1="{y}" x2="{f(sx_b(row["hi"]))}" y2="{y}" stroke="{row["color"]}" stroke-width="4"/>')
    for v in (row["lo"], row["hi"]):
        parts.append(f'<line x1="{f(sx_b(v))}" y1="{y-8}" x2="{f(sx_b(v))}" y2="{y+8}" stroke="{row["color"]}" stroke-width="2"/>')
    parts.append(f'<circle cx="{f(sx_b(row["mean"]))}" cy="{y}" r="7" fill="{row["color"]}" stroke="#101722" stroke-width="2"/>')
    parts.append(f'<text x="{f(sx_b(row["mean"]))}" y="{y-12}" text-anchor="middle" fill="#eaf0f8" font-family="system-ui, sans-serif" font-size="13">{row["mean"]:+.1f}</text>')

parts.append('''<rect x="870" y="606" width="706" height="144" rx="12" fill="#101722" stroke="#324257"/>
<text x="894" y="638" fill="#67d5a1" font-family="system-ui, sans-serif" font-size="16" font-weight="700">Evidence summary</text>
<text x="894" y="666" fill="#dce5f0" font-family="system-ui, sans-serif" font-size="14">EX-041 was promoted: +53.25 paired points/game (95% CI +13.61 to +92.89).</text>
<text x="894" y="691" fill="#dce5f0" font-family="system-ui, sans-serif" font-size="14">M-794 and M-951 intervals cross zero; neither established an advancement.</text>
<text x="894" y="716" fill="#b8c4d6" font-family="system-ui, sans-serif" font-size="13">M955 is still running; its sealed outcomes are intentionally not plotted.</text>
<text x="64" y="832" fill="#f0bd67" font-family="system-ui, sans-serif" font-size="15" font-weight="650">Reading this carefully</text>
<text x="64" y="860" fill="#c2ccda" font-family="system-ui, sans-serif" font-size="14">No M-001 result file is present in the repository. HY-001 is the earliest surviving quantitative match record. Panel A changes opponent and historical setup across studies, so it is an evidence timeline, not a controlled learning curve.</text>
<text x="64" y="885" fill="#c2ccda" font-family="system-ui, sans-serif" font-size="14">Panel B contains matched treatment-control comparisons; only EX-041's interval excludes zero and was promoted. All scores are points/game under each study's stated rules and lexicon.</text>
<text x="64" y="930" fill="#8291a5" font-family="system-ui, sans-serif" font-size="12">Sources: HY-001.json; BENCH-champion_vs_heuristic_20261601_40games_2026-10-16.json; EX-041 results/40-game panel; M-794 disposition/aggregate; M-951 results/analysis.</text>
</svg>''')
OUT.write_text("\n".join(parts), encoding="utf-8")
print(OUT)
