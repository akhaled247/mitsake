# M1237 M1099 first-rack opportunity audit

**Descriptive result; no causal or strength claim.** All 40 M1099 games (20 seat-swapped seed clusters) were included. Native and Python legal sets matched on all 40 first Mitsake racks, and every logged first play matched the legal move and score. Wins were 19 games; losses 21.

First-turn bingo availability was 1/19 in wins (5.3%) and 5/21 in losses (23.8%): win-minus-loss **-18.55 percentage points**, cluster-bootstrap 95% CI **[-40.91, 0.00]**. Maximum legal first-turn score averaged **29.74** in wins and **37.24** in losses (difference **-7.50 points**, CI **[-19.05,+2.76]**). Chosen-score regret averaged **2.42** in wins and **1.05** in losses (difference **+1.37**, CI **[-0.79,+3.90]**).

This 20-cluster panel does not support the simple claim that M1099 losses began with worse first-rack scoring opportunity or greater immediate score regret. The bingo count is sparse (one winning game, five losses), and all confidence intervals are broad; the direction could be sampling noise or rack luck. The early/mid deficit pattern remains unexplained. Continue toward later early-game and midgame decision mechanisms rather than tuning first-turn scoring from this cohort.

Integrity: hashes match the M1099 turn trace and serialized panel summary; the full 40-game cluster map and all 20,000 paired-cluster bootstrap draws independently reproduced the saved contrasts. Artifacts contain only opaque game/cluster hashes and numeric summaries, no rack, board, move, or hidden-state identities. Runtime was **7.611 s**.
