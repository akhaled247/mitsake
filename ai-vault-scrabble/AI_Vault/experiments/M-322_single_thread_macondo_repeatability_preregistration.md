---
title: M-322 single-thread Macondo helper repeatability
agent_load: optional
---

# M-322: Single-thread Macondo helper repeatability

## Hypothesis

M321's seven unstable seed-to-action mappings are caused by scheduling variation in Macondo's multithreaded, time-limited `Stop99` Monte Carlo. Forcing the alternate helper's existing `BotConfig.SimThreads` to 1 will improve same-seed repeatability on the fixed opening CGP. This does not establish policy parity or strength.

## Frozen procedure

- Use the M318 opening CGP, alternate seeded helper, and the same 20 seed values from M321 (`SHA256("M320-distinct-seed-v1:<index>")`, indices 0-19).
- Add opt-in `MACONDO_BOT_SIM_THREADS=1`; absent variable preserves current behavior. Keep `MACONDO_BOT_SEED` unchanged.
- Invoke each seed five times in fresh processes, fixed order. Record moves, elapsed times, CGP and binary hashes.
- Cap each call at 20 seconds and full run at five minutes; stop after three consecutive errors.
- No strength games, baseline calls, or seed-ledger reservations.

## Primary metric and decision

Per-seed action agreement over five repeats. If all 20 seeds are stable, conclude the one-thread mode passes this bounded repeatability diagnostic and parallel scheduling is implicated. If any seed varies, reject thread count alone as the explanation; clock-based stopping or another source remains.

## Safeguards

Keep this option on the alternate helper only. One thread changes throughput and may change the policy under a fixed timeout. Even a repeatability pass does not qualify it for a strength panel without a separate matched-compute and policy-distribution preregistration.
