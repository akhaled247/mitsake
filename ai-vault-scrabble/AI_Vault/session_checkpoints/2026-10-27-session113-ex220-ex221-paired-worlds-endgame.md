---
title: Session 113 - EX-220 paired worlds and EX-221 exact endgame disposition
agent_load: default
---

# Session 113 - EX-220 / EX-221

**Date:** 2026-10-27. **Initiative:** `NWL23-MACONDO-ELITE`. **Phase:** `S-BELIEF-SEARCH-CORE` remains active. **Rev:** `a330ea3` + working tree.

## Changes and gates

- EX-220 implemented a Rust paired complete-world sampler: each candidate trial uses a common opponent rack and common residual draw order without replacement. Seed block `20263871`-`20263880`; EX-220 SC-RUN used `20263871`-`20263875`.
- EX-220 SC-RUN against `macondo-simming`: mean **−56.0**, 95% CI **−120.0..+8.0**, score rate **0.20**, 1-0-4; **CRUSHED** by mean. No confirm.
- EX-220 timeline: `experiments/traces/EX-220-SCRUN-timeline.jsonl`; results: `experiments/EX-220_scrun_results.md`.
- EX-220 registered hasty guardrail (`20263921`-`20263925`) completed: mean **+8.2** (95% CI **−57.8..+74.2**), score rate .40, 2-0-3; non-collapse only. Artifact `experiments/bench-external/EX-220_guardrail_20263921_5games.json`.
- EX-221 expanded the empty-bag exact solver threshold from 6 to 10 as a court parameter only. Rust/Python solvers, bindings, panel/timeline CLI, JSON diagnostics, and tests were updated. Default threshold remains 6.
- Rust extension rebuilt with `maturin develop --release`.
- Full pytest after engine changes: **420 passed, 1 skipped** in 373.16s. After timeline telemetry correction: **422 passed, 1 skipped** in 371.05s. Focused endgame/harness set 23 passed; focused timeline set 8 passed.

## EX-221 evidence

- Seeds `20263881`-`20263885`; panel artifact `experiments/bench-external/EX-221_scrun_20263881_5games.json`.
- Mean **−101.4**, 95% CI **−161.9..−40.9**, score rate **0.00**, 0-0-5; **CRUSHED**. No 20-game confirm and no rung promotion.
- Exact search ran in 4/5 games (5 solves), totaling **669,717 nodes / 42.134s**. Worst panel loss `20263884` was −189 with zero exact solves. Seed `20263883` lost −85 after a 517,227-node / 33.90s solve.
- Attempted matching five-game replay; stopped at approximately **3.8 GB** resident memory inside exact search. The empty incomplete file was removed.
- EX-221 registered hasty guardrail (`20263926`-`20263930`) was attempted and stopped in its first long exact solve at approximately **3.7 GB**; no complete JSON or guardrail classification. The block is consumed and will not be reused.
- Individual traces completed for seeds `20263884` and `20263885`. Seed84 replay: 26 turns, final −71 vs panel −189, opening −68, 87-point `WEASONS` bingo on turn 2, and a final exact solve of 146,691 nodes / 7.76s after the deficit. Seed85 replay: 22 turns, final +39 vs panel −67, another example of M-222 replay divergence.
- Results and disposition: `experiments/EX-221_expanded_exact_endgame_results.md`. EX-221 rejected; do not use threshold 10 in champion.

## External mechanism survey

Updated `experiments/M-218_external_mechanism_survey.md` with Macondo [PR #480](https://github.com/domino14/macondo/pull/480) Bayesian play-likelihood rack weights and [PR #531](https://github.com/domino14/macondo/pull/531) inference replay / leave-imputation diagnostics. Mechanisms only; no GPL code copied.

## Routing

- M-223 disposition is recorded. Rung 13 remains **BLOCKED**; EX-220 and EX-221 do not clear it.
- M-225 preregistered EX-222 and registered fresh seeds `20263901`-`20263920` before implementation/panel: `experiments/EX-222_observed_play_rack_posterior_preregistration.md`.
- Seed blocks `20263921`-`20263930` were used/attempted for post-change guardrails; the next fresh block starts at `20263931`.
- Next task: M-226 implement a public-play-conditioned posterior over opponent rack particles, propagate public refill multisets, and pass weighted samples into Rust search. Must use public information only and fall back uniformly on unsupported transitions.
- No panel claims beyond the JSON artifacts above. Mission remains active through `macondo-elite`.
