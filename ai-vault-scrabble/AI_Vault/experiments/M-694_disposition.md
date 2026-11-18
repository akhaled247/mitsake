# M694 disposition: public-observation MCTS heldout decision value

**Date:** 2026-11-16. **Primary family:** Search structure and endgame solving (family streak 1 after M693). **Disposition:** no source cohort; fixed valid fixture failed eligibility; MCTS mechanism remains unadjudicated.

## Implementation correction

The initial fixture attempt used M684's state-directed collector in place of the preregistered RandomAgent fixture. It found no eligible root and stopped before running either algorithm. This was an implementation/protocol error, not a MCTS result. Amendment 01 records the mistake and preserves the initial freeze/preflight artifacts. The focused Tier 1 retry then passed 14/14; corrected source freeze retry1 covers 42 inputs, including the amendment and failed-attempt evidence (file SHA-256 `a2b11e72b70c04107c92dcdb3f9fc4363ae7fa0671709fb0a303dbf8c9b9ff8`; embedded digest `c0e471f2b464072125fc186da87ef71af8d33afcc9642256c2d7ba9ff06d39a2`).

## Corrected fixture attempt

The one valid attempt followed the registered setup exactly: `Game.new(seed=6940001)` with RandomAgent RNG seeds 6940021 and 6940022, scanning only that game for a public root with bag 1-3, a seven-tile rack, a nonempty opponent rack, and 4-40 legal plays. The fixed game produced no eligible root. The worker exited before serializing a fixture, loading the MCTS evaluation path, or running any simulations. This is fixture infeasibility under the fixed seed, not evidence for or against MCTS.

Corrected preflight result SHA-256 `a47c45010b63099a45a4b986219d34a8604797cf5e5cbae058046de3cf4baa71`; worker log SHA-256 `15e16f4092dd55a754cf574a8a400e050e39d43ee0f7dfecbf13649fbade3892`; worker status SHA-256 `2e5aabe5c39cda9b68ab20ec8a339d1f80bc4c02aebf69b8a7a4780370c5bcc7`. Tier 1 retry result SHA-256 `0e4d27f07c040972e60c0ca483ad85bfb2477acf207ceefd4851f5034315cf7e`.

## Restrictions and interpretation

Do not rerun or replace fixture 6940001. Do not reserve or use source frames 6940201-6940450 or 6941001-6941250; no source cohort, actions, MCTS values, or heldout returns exist. M683/M686/M687 roots, source seeds, and outcomes remain excluded. The retry-1 source freeze captures the implementation used, but the fixed fixture gate failed, so it does not authorize cohort collection or value claims. Any future search test needs a new preregistration, a valid new fixture policy, and fresh source frames. No Macondo seeds, competitive strength inference, or production/default/champion/EX-182 changes.

## Next route

M694 was a substantive Search-family attempt and advances that family to streak 1. The required three-family slate is `M-694_post_disposition_three_family_slate.md`; it selects a fresh competitive validation of the frozen M673 minimax-regret reply selector in Opponent action/reply policy. M695 must audit the available match harness, implement an opt-in treatment, and pass parity/resource gates before reserving fresh Macondo seeds. Do not retry this fixture or source frames. Global champion remains guarded legacy Rust depth-1 6x4.
