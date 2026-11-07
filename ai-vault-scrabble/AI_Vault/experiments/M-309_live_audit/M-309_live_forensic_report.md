# M-309 live-game forensic audit

**Scope:** EX-263/EX-264 live panel records only. Same-seed replay traces are excluded. Results are observational and do not establish a strength gain or clear rung 13.

## Integrity and corpus

Valid games: **25**; excluded games: **0**; valid turns: **636**; excluded turns: **0**.

The script checks continuous turn indices; alternating seats and player-to-agent mapping; 15×15 boards; exact board, score, and bag continuity; nonterminal move-score transitions; search-relative spread transitions; terminal event presence; and final score/spread agreement with panel JSON. It scans turn-field names for hidden rack, bag-order, or unseen-tile data; none are present in the accepted traces. Public rack-size counts are retained. Exclusion details are in `exclusions.json`.

| Court | Valid games / turns | Mitsake decisions | Actual replies | Losses | Mean final spread (game bootstrap 95% CI) |
|---|---:|---:|---:|---:|---:|
| EX-263 | 5 / 120 | 60 | 58 | 3 | 37.6 ([-49.4, 137.0]) |
| EX-264 | 20 / 516 | 255 | 251 | 13 | -18.8 ([-52.25, 16.851]) |

Court configurations differ and are not pooled as a strength estimate. Per-turn reply summaries are descriptive; uncertainty intervals resample independent games.

## When losses develop

### EX-263

Late-game entry (first Mitsake move at bag ≤14): ahead in 3 games (1 eventual losses), behind in 2 (2 eventual losses). Phase uses bag count: opening >60, midgame 15–60, late 0–14.

| Phase | Replies | Mean reply score | 70+ replies | Lead flips | Games represented with final loss |
|---|---:|---:|---:|---:|---:|
| late | 13 | 34.615 | 2 | 2 | 3 |
| midgame | 29 | 32.69 | 2 | 7 | 3 |
| opening | 16 | 32.375 | 3 | 5 | 3 |
Mean reply spread movement by phase (before → after; delta): late 47.231 → 12.615 (-34.615); midgame 65.69 → 33 (-32.69); opening 24.062 → -8.312 (-32.375).

| Bag before reply | Replies | Mean reply score | 70+ replies | Lead flips | Games represented with final loss |
|---|---:|---:|---:|---:|---:|
| 0-14 | 13 | 34.615 | 2 | 2 | 3 |
| 15-30 | 10 | 37.5 | 2 | 2 | 3 |
| 31-60 | 19 | 30.158 | 0 | 5 | 3 |
| 61+ | 16 | 32.375 | 3 | 5 | 3 |
Mean reply spread movement by bag bin (before → after; delta): 0-14 47.231 → 12.615 (-34.615); 15-30 92 → 54.5 (-37.5); 31-60 51.842 → 21.684 (-30.158); 61+ 24.062 → -8.312 (-32.375).

Spread trajectory across every move (spread is Mitsake-relative; delta = after minus before):

| Mover | Moves | Before mean / median (p10-p90) | After mean / median (p10-p90) | Delta mean / median (p10-p90) |
|---|---:|---:|---:|---:|
| Mitsake | 60 | 14.233 / -2.0 (-64.2-164.5) | 49.833 / 24.5 (-23.6-218.5) | 35.6 / 29.0 (15.9-70.2) |
| Macondo | 60 | 48.4 / 22.5 (-23.6-218.5) | 15.933 / -4.5 (-66.5-196.9) | -32.467 / -27.5 (-72.0--10.8) |

Reply-score distribution: mean 33.034, median 29.0, p75 41.25, p90 72.0, p95 76.75, max 99; historical 70+ marker 7/58 (12.1%). Consecutive adjacent reply-pair totals: n=53, mean 65.189, median 55.0, p90 105.2, max 130. Lead flips: 14/58 (24.1%).

| Spread margin before reply | Replies | Mean reply score | Mean spread before → after | 70+ replies | Lead flips |
|---|---:|---:|---:|---:|---:|
| -50..-1 | 14 | 32.357 | -18.5 → -50.857 | 2 | 0 |
| -99..-51 | 3 | 26 | -71 → -97 | 0 | 0 |
| 1..49 | 21 | 30.905 | 22.19 → -8.714 | 2 | 11 |
| 100+ | 11 | 27.273 | 205.818 → 178.545 | 1 | 0 |
| 50..99 | 9 | 48.444 | 71.778 → 23.333 | 2 | 3 |

### EX-264

Late-game entry (first Mitsake move at bag ≤14): ahead in 6 games (1 eventual losses), behind in 14 (12 eventual losses). Phase uses bag count: opening >60, midgame 15–60, late 0–14.

| Phase | Replies | Mean reply score | 70+ replies | Lead flips | Games represented with final loss |
|---|---:|---:|---:|---:|---:|
| late | 80 | 26.413 | 7 | 9 | 13 |
| midgame | 113 | 38.195 | 18 | 39 | 13 |
| opening | 58 | 30.983 | 8 | 21 | 13 |
Mean reply spread movement by phase (before → after; delta): late 17.65 → -8.762 (-26.413); midgame 30.743 → -7.451 (-38.195); opening 21.534 → -9.448 (-30.983).

| Bag before reply | Replies | Mean reply score | 70+ replies | Lead flips | Games represented with final loss |
|---|---:|---:|---:|---:|---:|
| 0-14 | 80 | 26.413 | 7 | 9 | 13 |
| 15-30 | 39 | 44.615 | 10 | 15 | 13 |
| 31-60 | 74 | 34.811 | 8 | 24 | 13 |
| 61+ | 58 | 30.983 | 8 | 21 | 13 |
Mean reply spread movement by bag bin (before → after; delta): 0-14 17.65 → -8.762 (-26.413); 15-30 33.692 → -10.923 (-44.615); 31-60 29.189 → -5.622 (-34.811); 61+ 21.534 → -9.448 (-30.983).

Spread trajectory across every move (spread is Mitsake-relative; delta = after minus before):

| Mover | Moves | Before mean / median (p10-p90) | After mean / median (p10-p90) | Delta mean / median (p10-p90) |
|---|---:|---:|---:|---:|
| Mitsake | 255 | -8.098 / -10.0 (-78.0-62.6) | 23.675 / 20.0 (-50.0-103.6) | 31.773 / 28.0 (12.4-67.6) |
| Macondo | 261 | 23.506 / 17.0 (-48.0-103.0) | -8.977 / -12.0 (-80.0-66.0) | -32.483 / -26.0 (-76.0--10.0) |

Reply-score distribution: mean 32.773, median 26.0, p75 41.0, p90 76.0, p95 84.0, max 116; historical 70+ marker 33/251 (13.2%). Consecutive adjacent reply-pair totals: n=231, mean 66.147, median 57.0, p90 109.0, max 192. Lead flips: 69/251 (27.5%).

| Spread margin before reply | Replies | Mean reply score | Mean spread before → after | 70+ replies | Lead flips |
|---|---:|---:|---:|---:|---:|
| -50..-1 | 56 | 27.768 | -23.339 → -51.107 | 5 | 0 |
| -99..-51 | 21 | 23.286 | -62.857 → -86.143 | 1 | 0 |
| 0 | 2 | 22.5 | 0 → -22.5 | 0 | 0 |
| 1..49 | 100 | 37.15 | 23.11 → -14.04 | 17 | 65 |
| 100+ | 28 | 30.036 | 133.75 → 103.714 | 4 | 0 |
| 50..99 | 42 | 36.952 | 69.524 → 32.571 | 6 | 4 |
| <=-100 | 2 | 14.5 | -107 → -121.5 | 0 | 0 |

## Ranked supported patterns

Ranks below are descriptive support in this corpus, not causal estimates. Game counts and court-specific replication matter more than turn counts.

1. **Loss of an existing lead — EX-264: 17/20 games** (85%; Wilson 95% CI [0.6396, 0.9476]). Games with a reply moving spread from positive to zero or below.
2. **Single large reply swings — EX-264: 16/20 games** (80%; Wilson 95% CI [0.584, 0.9193]). Games with one or more 70+ actual replies; marker retained for historical comparability.
3. **Cumulative reply erosion — EX-264: 16/20 games** (80%; Wilson 95% CI [0.584, 0.9193]). Games with adjacent actual-reply totals ≥100; descriptive marker, not a tuned threshold.
4. **Late-game replies in losing games — EX-264: 13/20 games** (65%; Wilson 95% CI [0.4329, 0.8188]). Losing games with at least one late reply; this is an association, not evidence of a conversion failure.
5. **Single large reply swings — EX-263: 5/5 games** (100%; Wilson 95% CI [0.5655, 1.0]). Games with one or more 70+ actual replies; marker retained for historical comparability.
6. **Cumulative reply erosion — EX-263: 5/5 games** (100%; Wilson 95% CI [0.5655, 1.0]). Games with adjacent actual-reply totals ≥100; descriptive marker, not a tuned threshold.

Cumulative erosion is summarized by adjacent two-reply totals in the continuous distribution above. The small number of independent games prevents a precise estimate of recurrence. Use the counts as pattern flags, not thresholds to optimize.

## Representative live games

Examples are the largest actual Macondo replies. The table links each to the immediately preceding Mitsake move when that move is present.

| Court / seed / turn | Reply points | Prior Mitsake move (score) | Spread before → after reply | Bag |
|---|---:|---|---:|---:|
| EX-264 / 20265500 / 6 | 116 | L2 FAH 32 (32) | 13 → -103 | 57 |
| EX-264 / 20265494 / 18 | 104 | J10 WE 28 (28) | 34 → -70 | 18 |
| EX-264 / 20265491 / 7 | 101 | M8 TRAMCAR 24 (24) | 65 → -36 | 54 |
| EX-263 / 20265486 / 17 | 99 | 3B BOYO 25 (25) | 65 → -34 | 8 |
| EX-264 / 20265498 / 4 | 98 | J4 ENCASED 84 (84) | 4 → -94 | 64 |
| EX-264 / 20265500 / 16 | 90 | H1 ShALLOWED 89 (89) | 70 → -20 | 19 |
| EX-264 / 20265493 / 25 | 89 | 7M BIZ 17 (17) | 169 → 80 | 3 |
| EX-264 / 20265498 / 16 | 89 | 13A ROUSInG 79 (79) | 30 → -59 | 21 |
| EX-264 / 20265492 / 18 | 87 | 4J DAUBE 24 (24) | 35 → -52 | 22 |
| EX-264 / 20265506 / 18 | 87 | A7 CINQ 45 (45) | 2 → -85 | 20 |
| EX-263 / 20265488 / 1 | 86 | H4 CERIA 20 (20) | 20 → -66 | 81 |
| EX-264 / 20265491 / 17 | 86 | 13E FEW 41 (41) | 8 → -78 | 9 |

Cross-court recurrence by independent games:

| Pattern | EX-263 | EX-264 |
|---|---:|---:|
| Lead lost on a reply | 4/5 (80%; [0.3755, 0.9638]) | 17/20 (85%; [0.6396, 0.9476]) |
| One or more 70+ replies | 5/5 (100%; [0.5655, 1.0]) | 16/20 (80%; [0.584, 0.9193]) |
| Adjacent reply pair sum ≥100 | 5/5 (100%; [0.5655, 1.0]) | 16/20 (80%; [0.584, 0.9193]) |

## Chosen moves versus alternatives

Unavailable in EX-263/EX-264 actual-turn data. The logs do not record candidate alternatives, per-move values, shared sampled worlds, or per-alternative compute. Live choices are not reconstructed from replay. Any future comparison must be labeled model-based, use equal compute, and share public-consistent sampled worlds; it must not use an inferred hidden opponent rack.

## Findings and hypotheses

**Verified:** the counted replies, score/spread changes, phase/bag strata, final outcomes, and predecessor move links occur in the validated live records. EX-263/264 results are stratified by configuration. The fixed 70+ marker is descriptive only.

**Hypotheses:** whether a preceding Mitsake move exposed a high scoring reply, whether repeated replies caused cumulative loss, and whether late conversion choices were suboptimal require matched-position counterfactual/model-based evidence. No causal claim is made.

## Recommendation

Do not select a strategy experiment from this 25-game observational corpus alone. Collect more preregistered live games with integrity-checked position telemetry and candidate-level equal-compute evaluations using shared public-consistent sampled worlds. This audit is diagnostic only: it establishes no strength gain and does not clear rung 13.

## Reproduction

Run from repository root:

```powershell
python mitsake/scripts/m309_live_loss_audit.py
```

Outputs: `M-309_live_audit/audit_summary.json`, `games.csv`, `turns.csv`, and `exclusions.json`. No panel, replay, implementation change, weight tuning, or defaults change is part of this analysis.
