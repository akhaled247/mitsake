# M733 disposition: disagreement-directed diagnostic position discovery

**Date:** 2026-11-19. **Primary family:** Other: adversarial diagnostic position generation (family streak 1 after M732 Opponent action/reply). **Status:** preregistered diagnostic advancement; no strength evidence.

## Outcome

The one-shot local NWL23 collection produced 60 eligible public roots from 60 source games, using source seeds 7330201-7330260. The frozen pilot evaluated 12 candidates on 8 common worlds per root (96 calls/root). Twenty roots were mined by pilot disagreement; 20 disjoint controls were sampled uniformly from the remaining 40. Holdout evaluated 12 candidates on 256 disjoint common worlds per selected root (3,072 calls/root). All 40 holdout roots and all expected worker records completed. The recursive integrity audit found only public state, exact call counts, unique/disjoint pilot and holdout streams, matching frozen input digests, and deterministic analyzer replay.

Candidate 0 is the static-equity top action in the frozen native top-12 support, not the current SearchAgent-selected action. As preregistered, its mean holdout simple regret was 1.9113625 points/root in the mined set and 0.1149482 in the random set. The difference was +1.7964143, with the frozen 20,000-resample root-bootstrap 95% interval [+0.7888469,+3.0048992]. This passes the registered +0.50 minimum and lower-bound-above-zero criterion. The result demonstrates diagnostic enrichment only for this candidate support and evaluator; it is not evidence of improved decisions or competitive strength.

The frozen analyzer replay reproduced the primary interval exactly. An independent bootstrap using sorted root-key order yielded [+0.7775098,+2.9939741]; it gives the same gate decision and is recorded as order sensitivity, not a replacement analysis.

Exploratory post hoc descriptors show that all 40 evaluated roots had bag counts 11-20; mined roots averaged 449.85 legal plays versus 281.40 for random controls. This is a meaningful cohort/branching confound. The descriptor record is not confirmatory and does not change M733 thresholds. A fresh study should match or stratify legal-move count and phase to test whether disagreement contributes beyond branching.

## Artifacts

- Preregistration: `M-733_disagreement_directed_position_discovery_preregistration.md`
- Interpretation amendment: `M-733_interpretation_amendment01.md`
- Source cohort / pilot / holdout / analysis: `M-733_public_cohort.json`, `M-733_pilot_scores.json`, `M-733_holdout_results.json`, `M-733_analysis.json`
- Integrity audit and exploratory descriptors: `M-733_postrun_integrity_audit.json`, `M-733_exploratory_descriptors.json`
- Freeze SHA-256: `4f38e8222b3ac30b242a0ce36c52444411d72391fdcadf6597b8757c1e272caf`
- Freeze artifact SHA-256: `58a559aba15f5e319d2ef2cf57807229939e272f2f7f4d657f1fec8bb8395d24`
- Analysis SHA-256: `c51d636da6a3141ea759314f534cffe31d7b87b6acbd2d1cec361f9f2bc58d33`

## Seeds and operational status

Retire the entire reserved local source frame 7330201-7330600 after its one-shot invocation, including unused IDs. Actual source generation used 7330201-7330260. Retire fixture seeds 7330001 and 7330002 as separately recorded. The next fresh Macondo target seed remains 20296938; M733 used no Macondo data. No production wiring, default, champion, EX-182, or ladder setting changes.

## Decision and next family

M733 advances disagreement-based discovery as a stepping stone. The family streak is Other: adversarial diagnostic position generation = 1. Do not claim M733 found champion mistakes. The next slate must compare at least three distinct primary families. Candidate routes and selection are recorded in `M-733_post_disposition_three_family_slate.md`.
