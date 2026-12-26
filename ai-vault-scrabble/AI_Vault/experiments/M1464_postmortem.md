# M1464: bounded retrospective postmortem of audited M1460/M1463 control arms

**Retrospective, outcome-conditioned diagnostic; no strength inference, no
source/default change, no seed invocation.** Scope: the 160 audited control-arm
games from M1460 (120) and M1463 (40), current champion defaults, using only
turn records and `public_view_before` / post-move boards. The combined control
record is 76-1-83 (mean spread +86.54 in wins, -85.40 in losses).

## 1. Loss signature is early scoring/bingo deficit, not missed maximum-score plays

| phase (bag before turn) | W net pts/game | L net pts/game | L: Search 50+ | L: opponent 50+ |
| --- | ---: | ---: | ---: | ---: |
| 31+ | +55.16 | **-63.18** | 1.13 | 2.11 |
| 15-30 | +20.86 | -6.00 | 0.25 | 0.30 |
| 7-14 | +4.17 | -5.47 | 0.07 | 0.18 |
| 1-6 | +13.36 | +9.22 | 0.13 | 0.08 |
| 0 | -7.00 | **-20.18** | 0.02 | 0.17 |

The first Search turn already differs by rack/deal quality, not decision error:
mean native maximum play score was **43.70** in wins vs **32.92** in losses
(36.8% vs 19.3% with a legal 50+ play), while chosen score was 42.41 vs 31.77
(mean raw max-score regret only 1.29 vs 1.14).

Across all Search turns, raw max-score regret was 2.04 points/turn in wins and
2.59 in losses; when a 50+ max-score play existed, Search failed to take it in
only 9/246 win turns and 2/136 loss turns. Late-phase raw regret was higher in
losses (bag 7-14: 4.07 vs 2.12; bag 1-6: 3.65 vs 2.23; bag 0: 2.15 vs 1.03),
and in losses the opponent made the final play in **56/83** games with mean
final-play score **37.96** vs Search's 18.78 when Search moved last. These are
descriptive associations, not causal effects.

## 2. Recurring actionable failure mode: stochastic action instability under the 4-trial budget

On 36 retrospective public views stratified 6 per W/L x early/mid/late
(canonical sorted unseen ordering to remove the M1461 order defect), we ran the
unchanged champion 6-candidate depth-1 search with four independent seeds:

- **7/36 (19.4%)** roots changed action across those four seeds; this was
  **5/18 (27.8%) in loss games vs 2/18 (11.1%) in win games**.
- A 6-candidate **16-trial** arm differed from the 4-trial modal action on
  **3/36** roots, all 3 from loss games (3/18 losses, 0/18 wins).
- Mean decision wall: 4 trials ~61-81 ms; 16 trials ~233-258 ms; max 564.57 ms
  across the 16-trial calls, zero over 2,000 ms. The current champion uses only
  ~3-4% of its 2,000 ms decision budget.

The 4-trial per-candidate estimate is sampling-noisy: seed choice alone can
flip the selected move, disproportionately in states from losing games. This
identifies a concrete, cheaply testable search-budget mechanism: more
independent depth-1 trials per candidate (6x16) to reduce selection variance
and use idle clock budget. This observation does not show that more trials
improve game outcomes; it requires a fresh preregistered paired screen.

## Evidence

`M1464_postmortem.json`; runner `mitsake/scripts/m1464_postmortem.py`. The
postmortem used no hidden rack/order fields and produced no panel/match result.
