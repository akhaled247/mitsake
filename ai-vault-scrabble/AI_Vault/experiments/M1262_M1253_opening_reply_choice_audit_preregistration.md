# M1262: corrected paired opening vs reply choice audit

Date: 2026-12-21

## Reason for correction

M1261 completed but is protocol-invalid for its registered root count. `_rank_search_candidates(... candidates=12, candidate_pool="equity_score_union")` unions up to 12 equity-ranked and 12 score-ranked plays, yielding 12-24 roots. M1261 intended a union of up to 12 roots. Its outputs are preserved as a deviation record and are not used for inference.

## Frozen cohort and evaluation

- Reuse the 40 opening/reply position pairs frozen in `M1261_M1253_opening_reply_sample_freeze.json`. Those positions were selected by role and initial deal fingerprints, without game outcomes, before M1261 reference analysis.
- Use `candidates=6` from each source in `_rank_search_candidates(... candidate_pool="equity_score_union")`, yielding at most 12 distinct roots. Verify actual action is in the pool for every position; otherwise record it separately and stop before value interpretation.
- Use 64 newly sampled public-consistent opponent racks/position, with reference seed `126203121`; first 32 discovery, last 32 held-out. This seed is independent from invalid M1261's `126103121` reference block. Evaluate with native depth-2 legacy values.
- Primary descriptive estimand: reply minus opening held-out alternative-minus-played value, paired by the 40 initial deals. Bootstrap seed `126203221`, 20,000 paired cluster/world resamples. No strength or adoption gate.
- Verify source hashes against the frozen sample, exact pair fingerprints, candidate limits and completed evaluations. No games, official seeds or engine defaults.

This remains retrospective mechanism evidence on the M1253 panel. Even a positive result is only a hypothesis for a new outcome-blind development cohort.
