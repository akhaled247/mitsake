---
title: M-321 seeded Macondo helper multi-seed repeatability
agent_load: optional
---

# M-321: Seeded Macondo helper multi-seed repeatability

## Motivation

M-320's fixed anchor seed repeated exactly 20 times, but replaying distinct-seed index 1 later produced `8H QI` instead of its archived `8G QI`. A single seed's stable result did not establish robust seed-to-action reproducibility. The distribution screen has not shown a gross shift, but its entropy interval did not establish equivalence.

## Frozen procedure

- Use only the exact M318 opening CGP and the alternate seeded helper binary recorded in M320.
- Use seed indices 0-19 from `SHA256("M320-distinct-seed-v1:" + decimal index)`; no new action seeds or positions.
- Invoke each seed five times in a fixed order, each in a fresh helper process. Record every action, wall time, binary hash, and CGP hash.
- This is a 100-call reproducibility diagnostic only. No unseeded baseline calls, strength games, or panel seed reservations.
- Bound each helper invocation at 20 seconds and the full run at five minutes; stop after three consecutive helper failures.

## Primary metric and decision

Primary: within-seed action agreement across the five repetitions. Robust repeatability passes only if all 20 seeds return exactly one action in all five repetitions (100% agreement). Any mismatch rejects this helper mode as deterministic for replay/common-random-number use. Report agreement rate, per-seed action counts, and whether mismatch recurs at seed index 1.

## Interpretation

A pass establishes repeatability only for this opening snapshot, Macondo binary, and time budget. It does not establish deterministic full-game behavior or policy-distribution equivalence. A failure implies that the next research should inspect time-limited parallel simulation/work allocation; do not try new seeds until results look favorable and do not use the alternate helper for strength panels.
