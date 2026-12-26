# M1400 preregistration — frozen spatial-head proposal activation

## Question and frozen model

Do M1373's frozen unconditional and actor-win spatial heads, evaluated on their exact trained temporal input (an actor's own post-move/post-refill public afterstate before the opponent's intervening move), predict the actor's next actual placement on fresh independent local games? This is proposal-feasibility evidence, not engine strength. No retraining, tuning, action substitution, or final-outcome analysis.

Use only `training/M1373_models/candidate.pt` with the model hash in `M1373_models/fit.json`. Inputs follow M1243/M1373 board, ownership, rack/unseen, score, bag, ply and last-move-type features. For each player, save its post-refill afterstate after its move; at that player's next turn, evaluate the exact prior afterstate against the actual new squares and the current legal-placement square union. The model never sees the current opponent rack or any hidden tile split.

## Fresh cohort and metrics

Generate 120 complete local games with the frozen M1122 native top-2/top-4/top-8 policy schedule and fresh seeds `14000001`–`14000120`, using the local NWL23 lexicon and one CPU worker. For every observed play-to-play actor transition, compute average precision of both `self_square` and `self_win_square` outputs over 225 squares against the actual next own placement squares. Also compute length-matched top-k recall (`k` equals actual new-square count), fraction of each head's top-20 squares in the union of current legal placements, and the same measures for a fixed premium-square score (`TW=4,DW=3,TL=2,DL=1`) and the exact expected random-ranking AP baseline. No game totals, W/D/L, hidden racks, or action traces may be stored or inspected.

Aggregate by independent game seed. Use a 20,000-resample game-cluster bootstrap with seed `14000123`. Report both head AP, deltas vs premium and random, top-k recall, top-20 legal coverage and its premium delta, sample counts, inference/runtime, model/data/code hashes. Save only aggregate JSON/Markdown, not state rows or placements.

## Advance bar

Proceed to a separate public-root support/action screen only if the `self_win_square` mean AP exceeds both premium and random baselines with both game-cluster 95% CI lower bounds >0, and its top-20 legal-placement coverage is not below the premium baseline. Otherwise close the frozen proposal idea. This bar tests prediction/proposal feasibility only; a later screen must measure added legal support, action selection frequency, CPU cost, and independent terminal value before any engine integration. No official seeds, Macondo panel, or champion/default change.
