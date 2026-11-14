# M574 preregistration: 300 ms reserve with current Macondo helper

**Date:** 2026-11-13. **Class:** bounded runtime-feasibility replication; no strength or action-policy claim.

## Question and causal hypothesis

Can a 300 ms SearchAgent decision reserve eliminate the Mitsake wall-time overruns observed in M573 while retaining the 24-second Macondo v0.13.9 helper cap that completed that cohort?

M573 observed 59/121 Mitsake decisions beyond the 1,200 ms ceiling with no reserve. M470's warmed multi-trajectory fixed-state timing study observed zero overruns in 64 treatment calls with a 300 ms reserve; M471 reported zero overrun in its warmed live panels with the same reserve, but used a different Macondo version/helper provenance. The proposed mechanism reserves time for chooser/finalization work and limits uninterruptible native search to roughly 900 ms. Prediction: no search-seat decision exceeds 1,200 ms across ten fresh full games.

## Frozen procedure

- Ten fresh NWL23 games, seeds 20269988-20269997; no reuse of M573 or earlier seeds.
- Use M573's v0.13.9 `SIMMING_BOT`, pinned cgo-1p2 helper, 24-second helper/process cap, one thread, deterministic master seed, warmup, telemetry, and EX-182 configuration.
- Change only Mitsake's `--search-decision-deadline-reserve-ms` from 0 to 300. Keep depth-2 rollout cap and total deadline at 1,200 ms, 12 candidates, eight trials, equity-score union, max-score reply, legacy utility, and exact-endgame settings fixed.
- No retries/replacements. Stop at the first helper or harness failure, any truncated game, or 3,600 seconds. Preserve the full stream, panel, log, and integrity record.

## Gates

Pass requires ten terminal legal games, zero truncated games, zero Macondo helper failures/panics, zero Mitsake decisions over 1,200 ms, valid telemetry and seed coverage, and total elapsed time <=3,600 seconds. Any failed gate retires the entire seed block. Compute and report only these feasibility/integrity measures; do not inspect game spread, compare outcomes, or compute action-policy metrics.

Passing establishes a ten-game feasibility signal only. It is not a proof of a low rare-overrun rate or a playing-strength result. A later action-support cohort needs its own preregistration and unchanged frozen clocks. No production defaults, champion, or EX-182 promotion thresholds change.

## Reproduction

Use the exact M573 frozen command/environment on fresh seeds 20269988-20269997, changing the experiment ID and output paths to M574 and adding `--search-decision-deadline-reserve-ms 300`. Freeze the exact command, pinned helper/data/code hashes, preregistration, and seed ledger before launch.
