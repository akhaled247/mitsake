# M821 disposition: candidate-width guard repair and fresh screen

**Outcome: directional local diagnostic pass; no strength inference or promotion.** The M820 guard stop was an implementation/configuration failure, not a hypothesis result. M821 used fresh positions and seeds.

## Correctness and integrity

- Bagless mode now permits only candidate widths 12 and 24; default remains 12. Width24 without the opt-in flag does not activate bagless search, and width16 remains rejected in bagless mode.
- Release native build succeeded. Focused Rust fixed-depth serial/parallel action/value/interruption test passed; all nine focused Python bagless tests passed. M821 preflight accepted both registered configurations and made zero search/Macondo calls.
- Eight eligible states were captured from local seeds 8210101-8210109 (8210102 was ineligible). Eight paired evaluations and eight local Macondo v0.13.9 SIMMING actions completed. All 24 selected moves applied legally and preserved tile invariants; no fallback occurred. Macondo returned for all states.
- No official benchmark seed, full game, cloud transfer, or production/champion change. M820 attempted seeds 8200101-8200109 remain retired and were not reused.

## Frozen diagnostic result

At width12, Mitsake matched 6/8 cached-per-position Macondo references; width24 matched 7/8, a paired gain of one position. Median completed depth was 6 for both arms; fallback counts were 0/0. The registered directional criterion passed exactly at its +1 minimum.

Cost was mixed: median treatment/control decision-wall ratio was **1.000**; the geometric process-CPU ratio was **1.256**. One easy state took 93ms at width12 and 603ms at width24, while both reached depth six; most other pairs were near parity under the six-second cap. Thus wider support shows a small decision-alignment signal with roughly 26% geometric CPU overhead and high per-position variability. Eight Macondo policy choices are not an exact oracle or strength test.

## Decision and next action

Keep candidate width24 available only within the existing default-off bagless route; keep the route's default width12 and leave champion/defaults unchanged. Do not extend M821 data or tune on these positions. The result justifies investigating a separate endgame leaf-value mechanism, because the two previously unsupported references became available with wider support but valuation differences remain even when supported.

Pinned Macondo v0.13.9's bagless path uses a bounded negamax endgame solver with greedy completion at leaves. Its default leaf playout applies an opponent-stuck-tile conservation adjustment when estimating root-player continuations; Mitsake's current `greedy_finish` always selects the highest immediate score. Reimplementing a bounded, cached conservation-aware leaf is a promising, falsifiable integration, but needs its own preregistration, correctness and runtime gates. Macondo is GPL-3.0; reimplement the documented mechanism with provenance, do not copy source.

The M796 restriction still bars a full competitive panel on this host until its execution environment is resolved. The current AC sleep timer is disabled, but the start-menu power button is configured to sleep and the system log confirms prior explicit power-button Modern Standby events. NWL23 cloud-processing rights remain unresolved under M815. No M821 result bypasses either boundary.

Artifacts: `external_runs/M821/`; reproduction commands and frozen inputs are in the preregistration and manifest.
