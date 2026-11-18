# M658 staged feasibility preregistration

**Date:** 2026-11-15  
**Status:** preregistered before pilot code freeze and seed use.  
**Primary family:** Evaluation/value models (candidate mechanism selected by `M-658_post_M657_three_family_slate.md`).  
**Stage 0 classification:** Runtime/data-generation infrastructure only; no family-streak change and no model hypothesis is tested by this pilot.

## Rationale and scope

M657's collection attempt failed before autoplay and its entire 2,000-seed block is retired. Its scale was also too small for a competitive-strength claim. External source evidence reports spatial auxiliary heads improving the author's learned evaluator on millions of positions, while the local synthetic T4 rate is 658.65 examples/s. A 20M-example, six-pass, three-initialization, two-arm run projects to about 304 T4-hours before data I/O. The workspace has no training corpus, no local GPU, 27.7 GiB system RAM and 177.6 GiB free local disk; a dense 20M-row feature matrix cannot be materialized locally. M658 therefore first tests whether the pinned Macondo autoplay tool can supply compact, reproducible game logs at a rate that makes a larger study plausible.

This pilot tests only collection throughput, output size, and seed/log integrity. It must not inspect game scores, winners, move quality, or any M657/M658 model outcome. Passing does not support a playing-strength or learning claim.

## Pilot protocol

- Generate exactly **10,000** deterministic NWL23 `HASTY_BOT` vs `HASTY_BOT` Macondo v0.13.8 games, using eight autoplay threads and a seed file.
- Seed IDs: **20273228-20283227**. For ID `i`, seed bytes are `SHA256(UTF8("mitsake:M658:game-seed:<i>"))`, encoded as unpadded base64url for Macondo. This is a dataset-only block, separate from match seeds.
- Use the Macondo one-shot argv command `autoplay "<config-path>"`; never pipe commands into the readline shell. Hard wall cap: **3,600 seconds**, one attempt, no retries, replacements, or outcome-based filtering.
- Capture stdout, one per-game summary CSV, and one per-turn CSV. The collector may parse only the game ID field in the summary and the game ID/header fields in the turn log. It must not access score, bingo, winner, rack, or move fields except as opaque bytes in the raw log.
- Freeze the runner, seed file, autoplay config, Macondo executable/data hashes, and validation script before launching.

## Frozen pass/fail gates

All gates must pass to justify a separate preregistration/amendment for the full model-data cohort:

1. Macondo exits zero and stdout explicitly acknowledges `Starting 10000 games`.
2. The per-game log contains exactly 10,000 unique IDs, and its ID set exactly equals the 10,000 derived seed UIDs. The turn log is nonempty, has the expected header, and contains only those IDs.
3. Measured throughput is **at least 100 complete games/second** over total pilot wall time. This supports collecting one million games in about 2.8 hours within a four-hour bound, leaving roughly 1.2 hours for variance and finalization; it does not guarantee the full run.
4. Combined raw game/turn log size is **at most 10,000 bytes per completed game**, supporting a transfer/streaming plan within the current disk budget.
5. No timeout, panic, partial game, data-integrity error, or unregistered file substitution occurs.

If any gate fails, preserve all outputs, retire seeds **20273228-20283227**, do not fit a model, and return to the diversity slate. If all pass, the pilot games remain training-only candidate data; do not reuse them in validation or test. Before any additional seed reservation, preregister the full cohort, packed/streaming feature layout, T4 job/resume procedure, data-loader throughput and host-memory gates, test-label seal, and direct opt-in strength-integration path. The conditional main-cohort seed block is **not reserved by this pilot**.

## Decision rule and reporting

The pilot has no strength metric and no model-quality metric. Publish only integrity status, total wall time, games/second, raw bytes/game, exit diagnostics, and hashes. A pass authorizes a new preregistration decision; it does not automatically authorize collection of the full cohort. The current EX-182 court and promotion requirements remain unchanged.

## Reproduction

After implementation freeze, run the pilot collector once from the repository root. The exact command and resulting hash-verified artifact paths will be added to this record's result companion. Do not run the old M657 collector or reuse its seeds.
