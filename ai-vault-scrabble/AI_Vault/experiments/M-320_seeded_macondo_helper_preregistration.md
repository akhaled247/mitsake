---
title: M-320 seeded Macondo helper prototype preregistration
agent_load: optional
---

# M-320: Seeded Macondo helper prototype

## Hypothesis

The pinned Macondo helper's identical-snapshot move variability can be made reproducible by seeding both (a) the global `frand` source before any Macondo parsing or package use and (b) the reconstructed game's bag / Simmer stream, while leaving the default unseeded helper path byte-for-byte behaviorally unchanged. For independently derived uniform seeds, action frequencies on fixed positions will remain compatible with the unseeded helper's stochastic policy within broad finite-sample uncertainty.

## Treatment

Create an alternate helper binary only. Add an opt-in `MACONDO_BOT_SEED` (64 hex characters) path. Before `cgp.ParseCGP`, initialize a local MIT-licensed `frand` v1.5.1 fork's global stream from the supplied seed. After parsing, call `SeedBag` using SHA-256 of the seed plus a fixed domain label. With no environment seed, retain current behavior. The existing `.tools/macondo-cgp-bot.exe` and panel path are not replaced.

## Frozen procedure

1. Correctness: build the alternate binary; check missing/invalid seed falls through or errors as specified (invalid nonempty seeds must error); with seeded mode, issue 20 calls on the exact M-318 CGP, reusing the same seed. Primary repeatability criterion: all 20 returned actions identical.
2. Distinct-seed check: use 100 independently derived 32-byte seeds (`SHA256("M320-action-seed-v1:" + decimal index)` for indices 0-99) on the same M-318 CGP. Require at least two distinct actions; descriptive only.
3. Distribution screen: freeze five opening/midgame public CGPs before collecting treatment outputs. For each, run 200 unseeded baseline calls and 200 seeded treatment calls using seed indices 100-299. Preserve snapshots across arms and alternate arm order by position. Record action counts, entropy, total variation distance, and a paired position-stratified multinomial bootstrap 95% interval. This is a screen for gross distribution shifts, not an equivalence proof.
4. Compare baseline helper binary hash and outputs to the current pinned setup with no seed environment variable; no default path or file is overwritten.

## Gates and falsification

- Reject deterministic seeding if same seed does not yield one repeated action on the fixed snapshot.
- Reject the seam if any fixed seed causes a helper error, illegal move, or deterministic result depends on invocation order.
- Flag a gross policy-distribution shift if treatment vs baseline total variation exceeds 0.15 on at least two of five snapshots or pooled bootstrap interval excludes a practically small band [-0.05,+0.05] around zero for the entropy difference. These are diagnostics, not evidence of equivalence.
- If frequency evidence is too sparse, conclude underpowered and do not use the alternate helper in strength evaluation.
- No full-game panel or strength seed is run in M-320. Do not change the Macondo opponent configuration or EX-182 court.

## Resource bound and artifacts

Cap at 1,000 calls per arm, 30 minutes per arm, and stop on 3 consecutive helper failures. Record binary hashes, source patch/license provenance, frozen CGPs and hashes, all calls, wall times, and commands. Source modification must stay in the alternate helper/fork; preserve the original helper binary and code path.
