# Capability Map: Engine core v2

**Initiative:** `NWL23-MACONDO-ELITE` (continued)  
**Phase id:** `S-ENGINE-CORE-V2`  
**Approved:** 2026-10-23 (owner pre-approval)  
**Spec:** [`docs/spec/SPEC-engine-core-v2.md`](docs/spec/SPEC-engine-core-v2.md)

## Objective (one line)

Improve **general** playing strength and search efficiency under existing wall-clock gates—measured on **multiple ladder rungs**, with simming as a **stress regression**, not the optimization target.

## Modules

| Module id | Responsibility | Depends on |
| --- | --- | --- |
| `measure` | Profile champion court (EX-182-class): ms/decision, cap-hit, gen vs rollout vs opponent wall; GADDAG go/no-go memo | — |
| `throughput` | Execute chosen speed path (Rust fixes and/or GADDAG spike behind enumerator parity) | `measure` |
| `search-core` | One preregistered **general** search/eval hypothesis (not simming reply cloning) | `measure` |
| `ladder-regression` | Frozen court panels vs ≥2 rungs (promotion rung + simming diagnostic) | `search-core` or `throughput` |

## Build order

```text
measure → throughput ∥ search-core (both after measure) → ladder-regression
```

## Out of scope (this map)

- M-99 full offline calibration implementation (separate initiative after traces exist)
- Root depth-N for N > 2 without new spec
- M-20 rung 14+ until general promotion path or owner reopens simming-first hypothesis
- Champion default change without `CONSTRAINTS.md` adoption bar

## Task index (8 sessions)

| Session | Task | Module |
| --- | --- | --- |
| 1 | M-110 | measure |
| 2 | M-111 | measure |
| 3 | M-112 | throughput |
| 4 | M-113 | throughput |
| 5 | M-114 | search-core |
| 6 | M-115 | ladder-regression |
| 7 | M-116 | ladder-regression |
| 8 | M-117 | (exit) |

**Plan / todo:** [`tasks/plan.md`](tasks/plan.md) § *S-ENGINE-CORE-V2* · [`tasks/todo.md`](tasks/todo.md)
