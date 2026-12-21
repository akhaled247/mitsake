# M1238 M1099 phase-specific bingo audit

**Descriptive association; no causal or strength claim.** All 40 complete M1099 games across 20 seat-swapped clusters were included. The replay parsed **961** legal plays, checked raw scores against all nonterminal logged scores, reconciled terminal actor score deltas including rack settlement, and confirmed all four phases in every game.

Macondo averaged **1.286 early bingoes/game in losses** versus **0.737 in wins** (win-minus-loss **-0.549**, paired-cluster bootstrap 95% CI **[-1.000,-0.100]**). Midgame was 0.810 versus 0.474 (difference **-0.336**, CI **[-0.720,+0.050]**). Mitsake produced more early bingoes in wins (1.158 vs 0.667; difference **+0.491**, CI **[+0.095,+0.917]**) and more midgame bingoes (0.842 vs 0.238; **+0.604**, CI **[+0.200,+1.015]**). Macondo early/mid raw placement points were also higher in losses by **36.08 / 40.94** points per game; Mitsake scored less by **28.79 / 49.42** points.

The early bingo-count associations line up with M1099's early/mid score deficits. They do not distinguish rack opportunity from move conversion, board exposure, or other state effects. M1237 found the first Mitsake rack did not show worse point opportunity in losses, but its intervals were broad. Next, measure all early/mid legal bingo opportunities and conversions in M1099 to locate whether the later gap is opportunity-driven or choice-driven; do not tune from raw bingo counts.

Integrity: independent replay reproduced the numeric contrasts and all 20,000 cluster-bootstrap intervals exactly. Inputs are the frozen M1099 panel summary and turn trace; hashes are in the result. Artifacts contain numeric outcomes and opaque game/cluster hashes only. Runtime was **6.051 s**.
