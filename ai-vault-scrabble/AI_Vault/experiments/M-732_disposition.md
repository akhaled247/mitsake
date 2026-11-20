# M732 disposition: opponent helper failure; strength hypothesis untested

**Date:** 2026-11-19. **Primary family:** Opponent action/reply (family streak remains 1). **Status:** INCOMPLETE / NO STRENGTH INFERENCE.

## Collection outcome

The one-shot collection stopped after five arms completed and the sixth arm, `macondo-simming/shared-t4`, failed. Its worker exited with code 1 after 75.61 seconds and wrote no panel JSON. The frozen Macondo v0.13.9 CGP helper exited with code 2 after reporting `context deadline exceeded`, then panicked in `github.com/domino14/macondo/ai/bot.endGameBest` with `index out of range [0] with length 0`. The collection stopped at 3,780.70 seconds of its 7,200-second cap. No Macondo process remains.

Four HASTY panels and SIMMING max-score completed. Their artifacts remain preserved and quarantined. The failed SIMMING shared-T4 panel has only a partial log and worker/supervisor diagnostics. SIMMING hasty-T2 and simming-T6 did not launch. Under the registered no-replacement rule, all M732 seeds are retired: HASTY 20296878-20296907 and SIMMING 20296908-20296937. No collection restart, replacement seed, paired analysis, or treatment outcome inspection is permitted.

## Interpretation

This is an opponent-helper/runtime integrity failure, not a test of the reply-policy hypothesis. The five completed panel artifacts are not a partial strength result; no game scores, spreads, or treatment contrasts were analyzed. M732 provides no evidence for or against the frozen M704 profile-conditioned reply policy. No champion, production default, benchmark ladder rung, or EX-182 status changed.

Macondo v0.13.9 source verifies the failure path: `endgame/negamax/solver.go` lines 2173-2179 clears `context.Canceled` and `context.DeadlineExceeded` before returning `bestSeq`, which can be empty; `ai/bot/elite.go` lines 158-165 checks only the returned error and then unconditionally indexes `seq[0]`. This matches the observed deadline followed by empty-sequence panic. It verifies the code path, not the exact trigger state; the quarantined M732 position and partial transcript were not inspected or reconstructed. M732 seeds are unavailable for debugging or retry.

The Macondo v0.13.9 binary is verified from build metadata as module v0.13.9 at release commit `8a2a24b89445e52162b37ff850e2c1f944fca797`, with `vcs.modified=false`. See the external audit for the primary release page and the applicable license boundary. Do not patch or copy Macondo code into Mitsake.

## Artifacts and continuation

- Collection manifest: `M-732_collection_manifest.json`; terminal status `INCOMPLETE`.
- Event journal: `M-732_collection_events.jsonl`; append-only events and failure record.
- Seed retirement: `M-732_seed_retirement.json`, SHA-256 `1f0ae1dae2e8eec46b29da35028d295e0b723d416a84433cdec4cbd1dc9c0da7`.
- Diagnostic worker/log hashes and the five completed-panel digests are retained in the seed-retirement record.
- Analysis remains forbidden; do not invoke either M732 analyzer.
- Next: record a three-family research slate. Prioritize a bounded, seed-free diagnosis of the pinned Macondo helper deadline/panic behavior before proposing another expensive reply-policy panel. A later competitive reproduction requires a new preregistration, a fully pinned opponent/helper budget, and entirely fresh seeds.
