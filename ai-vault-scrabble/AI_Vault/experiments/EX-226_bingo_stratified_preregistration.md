---
title: EX-226 bingo-stratified rack sampling preregistration
agent_load: optional
---

# EX-226: bingo-stratified hidden-rack worlds

Registered after reserving fresh seeds in `docs/plan/benchmark-seeds.md`, at current HEAD `24f491e` plus uncommitted EX-225 code. Rung 13 remains blocked.

Hypothesis: uniform eight-trial opponent-rack sampling often misses bingo-capable racks that cause large losses. Allocating half the worlds to bingo-capable rack multisets and half to the complement, then weighting each stratum by its exact hypergeometric probability, will reduce variance in opponent-bingo threat estimates without changing the expected uniform-rack trial value.

Single primary intervention: opt-in Rust `search_depth2_rack_sampling=bingo_stratified`. Build a canonical set of seven-tile bingo-capable rack multisets from the NWL23 lexicon, representing blank copies explicitly. Classify opponent rack samples by set membership. For each candidate's eight trials, draw four uniformly without replacement from the bingo-capable conditional distribution and four from the complement conditional distribution, each from current unseen tile counts. Compute exact stratum probability from multiset hypergeometric mass; candidate value is `P(B)*mean_B + (1-P(B))*mean_notB`. If either stratum has zero mass, fall back to eight uniform draws. All downstream legal-state transition, replies, counters, terminal settlement, candidate ranking and guard remain EX-225/EX-182 settings. No posterior update, policy weights, move evaluator, or trial count changes.

Freeze: four draws per stratum; event B is any 7-tile rack multiset whose sorted tiles plus zero/one blank substitution can spell an NWL23 seven-letter word. The event is a rack capability prior, not a claim that the current board admits the bingo. Exact mass and conditional draw probabilities are computed from remaining tile multiplicities, including blanks; no copied rack data tables. The simulator's normal legal reply generation still determines board playability.

Court: Rust, depth2, cap1200ms, candidates12, trials8, `equity_score_union`, inner eval score, legal_state transitions, max-score reply, legacy utility, spread objective, uniform base opponent model, exact threshold6, score-sacrifice guard on. EX-222/223/224/225 parameters unchanged. Default off pending evidence.

Seeds: SC-RUN 20264031–20264035; if not crushed, 20-game confirm 20264031–20264050 including screen prefix; hasty-cgp guardrail 20264051–20264055. Crushed screen mean<=-40 OR score rate<=.15. Confirm significant_win mean>=+8 AND CI95 lower>0; significant_loss mean<=-8 AND CI95 upper<0; otherwise ambiguous. No seed reuse or threshold changes.

Gates: pre/post full pytest from `mitsake`, release maturin build; tests for canonical rack multiset generation, blank/duplicate cases, exact probability against exhaustive tiny-bag enumeration, conditional sampler frequencies on tiny bags, and weighted expectation against brute-force uniform expectation. No panel during full pytest. Screen, eligible confirm, guardrail and matching timelines; report JSON/MD with metrics, provenance, 3–5 loss patterns, exact CLI and diagnostics. Any panel timeout consumes its block.

Provenance: original mechanism transfer from González Romero et al., [*Heuristics and Fishing in Scrabble*](https://www.lirmm.fr/ecai2012/images/stories/ecai_doc/pdf/workshop/W33_ComputerGames.pdf), on probabilistic bingo-capable rack classes; opponent hidden-rack sampling motivation from Sheppard, [*World-championship-caliber Scrabble*](https://ijcai.org/proceedings/2007/239). Mechanism only; no source/data tables copied.
