---
title: M-318 Macondo identical-snapshot reproducibility diagnostic
agent_load: optional
---

# M-318: Macondo identical-snapshot reproducibility diagnostic

## Question and hypothesis

Do repeated calls to the pinned Macondo `SIMMING_BOT` helper on one byte-identical public CGP snapshot produce the same chosen move? Source inspection suggests they may not: the helper reconstructs a game with `cgp.ParseCGP` / `game.NewFromSnapshot` without calling `SeedBag`, while Macondo bot code consumes process-global `frand.Float64` values.

## Procedure (frozen before calls)

- Construct one opening NWL23 game with fixed Mitsake game seed `3182026`; export a single CGP for player 0 with opponent rack hidden.
- Invoke the repository's pinned `.tools/macondo-cgp-bot.exe` as `SIMMING_BOT` 20 times, sequentially in fresh subprocesses, passing the exact same CGP bytes each time and no random seed.
- Record the CGP SHA-256, helper and Macondo source revision, each returned move, and wall time.
- Do not replay games, modify either engine, change RNG state, or inspect alternative snapshots during this experiment.

## Metrics and decision rule

Primary: number of distinct returned move strings among 20 calls. Any count above one confirms that repeated identical snapshots are not action-deterministic under this helper setup. Secondary: empirical action frequencies and call-time range, descriptive only. A single repeated action does not prove determinism; it leaves this bounded test inconclusive.

## Falsification and limits

The source hypothesis is not confirmed by source references alone. It is falsified for this fixture if repeated results differ only due to an invalid CGP or helper failure; the test is inconclusive if fewer than 20 calls complete. One opening fixture cannot establish the rate of replay divergence or whether such randomness materially affects strength panels. No opponent-policy or benchmark changes follow from this diagnostic alone.

## Safeguards and next step

This is a diagnostic, not a strength experiment. It consumes no registered strength seeds and does not alter the frozen panel or Macondo opponent configuration. If calls vary, document the exact random consumers and investigate whether a deterministic seed can be injected without changing Macondo's policy distribution; preregister and run that as a separate harness experiment before modifying evaluation behavior.
