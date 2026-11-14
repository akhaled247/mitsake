---
title: M-323 Macondo adaptive-stop deadline diagnostic
agent_load: optional
---

# M-323: Macondo adaptive-stop deadline diagnostic

## Hypothesis

The two seed/snapshot combinations that remained unstable under M322's single-thread mode were truncated near the helper's short context deadline before the `Stop99` adaptive convergence criterion settled. Increasing the helper timeout from 20 to 45 seconds, with all other settings fixed, will make the returned action repeat for each seed.

## Frozen procedure

- Use the exact M318 opening CGP and alternate helper.
- Use the same seed indices 10 and 14 from `SHA256("M320-distinct-seed-v1:<index>")`.
- Set `MACONDO_BOT_SIM_THREADS=1` and `MACONDO_BOT_TIMEOUT_SEC=45`; run 10 fresh subprocesses per seed, alternating seed order.
- No other environment or policy settings change. Record moves, elapsed times, CGP and binary hashes.
- Per-helper timeout 50 seconds; full experiment cap five minutes; stop after three consecutive errors.
- No new seed, baseline, strength match, or seed-ledger reservation.

## Decision

If both seeds produce one action across all 10 repeats, longer time is consistent with resolving deadline truncation. If either varies, reject the narrow deadline hypothesis; adaptive-stop sensitivity, global state, or another uncontrolled source remains. Do not infer full-game determinism from a pass on two fixtures.

## Safeguards

Alternate helper only; no change to the official opponent or panel. Longer compute changes policy strength opportunity and is not an equal-budget strength comparison. No use in a Macondo panel without a separate policy and compute preregistration.
