# M696 disposition: no general cross-profile transfer

**Date:** 2026-11-17. **Primary family:** Data, opponent characterization, or empirical behavioral models (streak 1 after M695 Opponent action/reply policy). **Status:** preregistered evidence-against criterion met, with a disclosed post-collection scoring-protocol deviation. **No strength inference.**

## Finding

The frozen M632 T6/T4 phase model versus fixed T4 had equal-profile mean action log-likelihood gain **-0.1169 nats/eligible play**, with 95% game-cluster bootstrap CI **[-0.1971, -0.0317]**. Both profile coverage gates passed. HASTY was strongly negative (-0.5023 nats/play; 232 plays); SIMMING was positive (+0.2686; 241 plays). The preregistered upper-CI-below-zero evidence-against criterion was met for the registered HASTY/SIMMING mixture. Treat the result as profile-specific predictive evidence, not as a claim about playing strength or integration value.

## Protocol qualification

All 40 games completed under the 3,600-second cap (970.46s), with balanced seats, exact fresh seed coverage, legal move replay, tile conservation, no rack leaks, and adequate phase support. Before any M696 likelihood calculation, the scorer twice stopped on frozen-artifact schema mismatches: EX043 merged the lexicon as lowercase `lexicon`, and M632 recorded its map as `frozen_temperatures`. Two narrow metadata/model-record corrections were made and tested before the single scoring run. Amendments 01 and 02 preserve both failures; original and corrected scoring freezes are retained. No thresholds, seeds, action support, metric, model parameters, bootstrap or observed outcomes were changed or used to select the corrections. Nonetheless, post-collection scorer repairs make this a **protocol-deviation predictive study**, not fully preregistration-confirmatory evidence.

The pre-score integrity audit is `M-696_pre_score_integrity_audit.json`; the one-shot analysis is `M-696_cross_profile_analysis.json`; aggregate hashes and seed disposition are in `M-696_disposition.json`. Do not rerun, refit, pool profile rows, or replace these seeds.

## Consequences and next route

Reject general transfer of this fixed phase map to the equal-weight HASTY/SIMMING distribution. The opposite profile means indicate that opponent action models need explicit style uncertainty or profile conditioning; predictive accuracy alone still does not show that using such a model improves search decisions. Retire seeds 20296418-20296457. The next fresh Macondo seed is **20296458**. No default, champion, EX-182, benchmark threshold, or ladder setting changed.

The next substantive hypothesis must be selected through a documented three-family slate. Keep M696's trace-derived style contrast as an observation for hypothesis generation, not training or validation data for another confirmatory claim.
