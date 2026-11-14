# M547 preregistration: fresh histories with longer Macondo deadline

**Date:** 2026-11-13. **Class:** diagnostic data collection after M546 opponent timeout failure; not a strength comparison.

## Hypothesis

The M546 Macondo `endGameBest` panic was caused by the 3s decision deadline expiring before endgame move generation completed. Raising only Macondo's decision allowance to 6s should avoid deadline-induced empty-move panics often enough to collect a complete fresh history cohort.

## Frozen procedure

- Reserve ten new NWL23 seeds 20269718-20269727, one M530-configured EX-182 game per seed against the same Macondo v0.13.9 `SIMMING_BOT` and exact helper/runtime. M542/M546 blocks remain retired.
- Keep all M530 search settings, lexicon, helper, one thread, deterministic protocol, and Mitsake 3s deadline unchanged. Change only Macondo decision context from 3s to 6s; process timeout remains 15s.
- Collect ten games, full turn JSONL/search racks, panel, log, supervisor. 3600s hard cap, no retries/replacements/pooling. Freeze all inputs and verify hash equality before launching in the same fail-fast process.

## Gate

Require 10/10 terminal games, exact full-trace replay, zero truncations, helper failures and Mitsake deadline overruns. If this fails, retire the whole seed block and preserve partial outputs. This experiment only supplies inference-history data; no strength comparison or opponent ranking. Next seed 20269728.
