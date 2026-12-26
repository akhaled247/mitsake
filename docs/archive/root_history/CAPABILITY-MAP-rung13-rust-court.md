# Capability Map: Rung 13 rust court

**Phase id:** `S-RUNG13-RUST-COURT`  
**Spec:** [`docs/spec/SPEC-rung13-rust-court.md`](docs/spec/SPEC-rung13-rust-court.md)  
**Approved:** 2026-10-23 (planning session)

## Objective (one line)

Ship **rust-native** depth-2 improvements (effort allocation + optional stochastic reply) and validate on **simming** with one knob per `EX-###`, without abandoning EX-182 kwargs as the lead court.

## Modules

| Module id | Responsibility | Depends on |
| --- | --- | --- |
| `measure` | Midgame + cap-hit profile vs M-110 opening-only bias | — |
| `rust-gate` | `depth2_equity_gap_max` on rust depth-2 path | `measure` (optional) |
| `rust-reply` | Spike + implement `level5_mix` in rust depth-2 trial reply | `rust-gate` (parallel after spike start) |
| `ladder` | Prereg + SC-RUN (+ optional 10g) EX-191 / EX-192 | `rust-gate` and/or `rust-reply` |
| `exit` | pytest, synthesis, checkpoint | `ladder` |

## Build order

```text
measure ─┬─► rust-gate ──► EX-191 ladder
         └─► rust-reply (spike) ──► [go] implement ──► EX-192 ladder
exit ◄── ladder
```

## Task index

| Session | Task | Module |
| --- | --- | --- |
| 1 | M-118 | measure |
| 2 | M-119 | measure |
| 3–4 | M-120–M-121 | rust-gate |
| 5 | M-122 | rust-reply |
| 6–7 | M-123–M-124 | rust-reply |
| 8 | M-125 | ladder |
| 9 | M-126 | ladder |
| 10 | M-127 | ladder |
| 11 | M-128 | ladder |
| 12 | M-129 | exit |

**Plan / todo:** [`tasks/plan.md`](tasks/plan.md) · [`tasks/todo.md`](tasks/todo.md)
