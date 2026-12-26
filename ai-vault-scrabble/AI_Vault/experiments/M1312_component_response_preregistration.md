# M1312 bounded leave/reply component response diagnostic

**Status:** fresh development diagnostic only; no games-vs-opponent, match seed reservation, strength claim, or default change. **Date:** 2026-12-22.

## Question and method

Does a bounded change to either legacy depth-one KLV2 leave weight or sampled max-reply-score charge alter the selected legal root after the existing score-sacrifice guard, when candidate support and sampled opponent racks are held fixed?

Collect one fresh public SearchAgent-turn position from each of eight distinct deterministic self-play games, seeds `13112001-13112008`, SearchAgent against SearchAgent using the current six-root/four-trial depth-one configuration. Admit only a play state with bag 20-45 and at least ten board tiles. No positions or hidden-rack outcomes from M1311 or earlier experiment artifacts are inputs.

On each public view, obtain the current native equity-six candidate order and generate four shared opponent-rack samples from the public unseen multiset using a separately seeded diagnostic RNG. For every candidate, measure immediate score `S`, KLV2 leave `L`, and mean native max-reply score `R` on exactly those four racks. Rescore all candidates as `S - w_reply*R + w_leave*L`, with score coefficient fixed at one and existing score-sacrifice guard applied after selection. Test the frozen 3x3 grid `w_leave,w_reply ∈ {0.8,1.0,1.2}`. Baseline `(1,1)` must reproduce existing shared-rack champion utility and selected index exactly on all eight positions.

## Cheap falsification and stop rule

This is a mechanism/activation test, not an estimate of competitive strength. Stop without implementing production parameters or launching terminal games if fewer than eight eligible independent game roots are collected, baseline utility/index parity fails on any root, or no leave-only or reply-only perturbation changes the post-guard action on at least two of eight roots. Report raw changes and score-guard vetoes separately. The 3x3 grid is a bounded sensitivity screen, not a tuning search; do not select a winner from it.

If the diagnostic passes, the next step is to score only activated coefficient conditions on fresh, independently sampled legal terminal worlds, with every root retained in the aggregate. A small current-Macondo development-game screen requires its own prospective registration and fresh match seeds. No parameter is added to champion defaults without that external strength gate.
