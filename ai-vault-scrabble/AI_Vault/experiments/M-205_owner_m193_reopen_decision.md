# M-205 — Owner decision: reopen narrow rust reply (M-193)

**Date:** 2026-10-25  
**Phase:** `S-SEARCH-CORE-REPLY-CAL`  
**Spec:** [`SPEC-search-core-reply-calibration.md`](../../../docs/spec/SPEC-search-core-reply-calibration.md)

## Decision

**GO** — reopen **M-192 / M-193** bounded narrow reply work for this phase only.

## Still in force

| Prior halt / NO-GO | Status |
| --- | --- |
| M-173 full stochastic / `level5_mix` rust port | **NO-GO** unchanged |
| M-157 / M-122 broad reply port | **NO-GO** unchanged |
| M-192 scope bounds (one mechanism, one knob, EX-204 only) | **Required** |

## Strength court

- **EX-204** on seeds `20263671`–`20263675` (confirm `20263671`–`20263680` if SC-RUN mean **> −40**).
- **EX-182** kwargs + **one** `search_depth2_macondo_reply_weight` (exact value from M-208 offline fit on held-out check).
- **`search_leave_weighted_rack_sample`:** **off** (not part of EX-204 package).

## Supersedes

[`M-193_rust_reply_halt.md`](M-193_rust_reply_halt.md) **for phase `S-SEARCH-CORE-REPLY-CAL` only**; if phase ends **HALT** on Track C, M-193 default halt rationale applies again until a new owner reopen.
