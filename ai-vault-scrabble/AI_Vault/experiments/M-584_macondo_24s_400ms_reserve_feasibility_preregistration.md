# M584 preregistration: 400 ms reserve feasibility under pinned Macondo

**Class:** fresh-cohort runtime feasibility only. No game outcome, action-policy, or strength analysis.

## Question

Does increasing Mitsake's decision reserve from 300 ms to 400 ms keep all decisions within the frozen 1,200 ms ceiling while preserving full-game completion against the pinned Macondo v0.13.9 helper at a 24-second cap? M574 passed 10 games at 300 ms; M575 later exceeded the limit in 2/478 decisions. M584 measures whether the larger reserve clears the strict timing gate before another reply-support cohort is considered.

## Frozen procedure

- Ten fresh NWL23 seeds: 20270038-20270047. Retire the entire block on any integrity failure; no retries or replacements.
- Use the same pinned Macondo v0.13.9 `SIMMING_BOT`, cgo-1p2 helper, 24-second helper/process cap, one simulation thread, deterministic master seed, native warmup, and EX-182 search configuration used by M574/M575.
- Change the decision reserve to 400 ms; total decision deadline and rollout cap remain 1,200 ms. Cooperative movegen stays disabled. The M583 root-completeness fallback is inactive when cooperative movegen is disabled.
- Require ten terminal legal games, zero truncations, zero helper failures/panics, zero Mitsake decisions over 1,200 ms, valid telemetry/hash/seed coverage, and total wall time <=3,600 seconds.
- Inspect only timing and integrity fields. Do not compute spreads, action-support statistics, or playing-strength metrics.

The source tree includes the M583 root-specific diagnostic, but its associated behavior is behind the disabled cooperative flag; this cohort tests the 400 ms reserve configuration as built and frozen here. No production default, champion, or promotion gate changes.

## Reproduction

Use the M574 command with experiment ID M584, base seed 20270038, output paths `M-584_panel.json`/`.jsonl`, and `--search-decision-deadline-reserve-ms 400`. Freeze the exact command, helper and source hashes, seed ledger entry, and environment before launch.

