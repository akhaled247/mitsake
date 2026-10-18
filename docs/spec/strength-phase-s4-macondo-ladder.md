# Spec: Strength phase S4 — Macondo difficulty ladder + improvement loop

**Status:** **Approved v2** (2026-10-18, **D-S4-1**)  
**Parent:** [`strength-phase-s3.md`](strength-phase-s3.md), [`bench-external-protocol.md`](../plan/bench-external-protocol.md)  
**Capability map:** [`CAPABILITY-MAP-strength-s4.md`](CAPABILITY-MAP-strength-s4.md)  
**Quality contract:** [`CONSTRAINTS.md`](../../CONSTRAINTS.md)

## What “simming bots” meant (clarification)

Macondo’s **strongest autoplay bots** (`SIMMING_BOT`, `SIMMING_INFER_BOT`, etc.) run **Monte Carlo simulations** inside Macondo — they are slow and may not expose a simple “one move per CGP” lua hook like HASTY’s `gen` + `commit("#1")`. The old open question was whether S4 **must** include those heavy bots or can stop at fast **static / level** bots. **Your direction:** climb the **default ladder** (CGP-feasible opponents in difficulty order); treat simming as **later rungs** only after the harness can drive them and runtime gates pass — not a separate “optional report only” track.

## Owner objective (2026-10-18, reaffirmed engine-supremacy)

**mitsake = strongest open-source Scrabble engine** (Stockfish-class ambition). **Climb until dominant on the hardest default opponent**, not a one-shot survey:

1. Play opponents in **fixed difficulty order** (inventory defines order; HASTY already cleared via EX-049).
2. For each next opponent: **prefix probe** (dip toes) → if crushed, **improvement loop** → re-probe with **new seeds** until **significant win** → advance.
3. When a rung shows **significant loss**, stop advancing; stay on that rung until the improvement loop produces a **significant win**, then continue up the ladder.
4. **Elite** (`elite_play` / strongest lua) **only after** all **default-level** CGP ladder rungs are beaten with significant margin.
5. End state: **significant win vs hardest default-level opponent** on held-out panels (artifact-backed).

**Improvement loop** (out of panel banditry): preregistered **internal strength `EX-###`** (search depth, budget, reply, etc.) per vault rules; champion defaults change only via `CHAMPION_REGISTRY` / adoption. Ladder panels **measure**; improvement EX **intervenes**. Same opponent re-test always uses a **new seed block**.

## Assumptions

1. **HASTY cleared:** EX-049 satisfies **significant win** vs current HASTY mapping (`macondo-hasty-gen1`); next rung is inventory #2.
2. **ENABLE1** fair CGP protocol (EX-043) for all CGP opponents.
3. **`SCRABBLE_ENGINE=rust`**, champion kwargs unless an adoption EX changes them.
4. **One Macondo opponent per panel EX**; one search intervention per improvement EX.
5. **Elite deferred** until default ladder complete (owner #3).

## Ladder state machine

```text
FOR each opponent O in LADDER_ORDER (skip cleared rungs):
  PROBE: prefix N games (default N=10), new seeds
  IF crushed → IMPROVEMENT_LOOP (no main panel) → PROBE again (new seeds)
  ELIF significant_loss → IMPROVEMENT_LOOP → PROBE / MAIN until significant_win
  ELIF significant_win → optional MAIN (e.g. 20–40 games) for registry → mark O CLEARED → next O
  ELSE ambiguous → preregistered rule: treat as loss for loop purposes (do not advance on noise)

IF all default rungs CLEARED → optional ELITE rung (same machine)
```

### Operational thresholds (preregister per opponent; defaults)

| Gate | Default rule | Intent |
| --- | --- | --- |
| **Crushed** (prefix only) | mean spread **≤ −40** on 10 games **or** score_rate **≤ 0.15** | “Lose extremely easily” → no main panel; go straight to improvement |
| **Significant loss** | mean spread **≤ −8** and 95% CI upper **< 0** | Stuck on this rung; improvement loop |
| **Significant win** (advance) | mean spread **≥ +8** and 95% CI lower **> 0** | Aligns with vault win-bar language (EX-022 family); advance ladder |
| **Prefix continue to main** | significant_win on prefix | Main panel optional for tighter CI (20–40 games), new seeds |

Tune thresholds in each `EX-05x` prereg; do not change after seeing results.

## Macondo opponent catalog (reference)

Pinned **Macondo v0.13.8** `BotCode` (full list in S4-1 inventory). **LADDER_ORDER** = CGP-feasible subset sorted by strength (inventory + smoke), not alphabetical.

| Class | Examples | When in climb |
| --- | --- | --- |
| Static / fast | `HASTY_BOT`, `NO_LEAVE_BOT`, `HASTY_PLUS_ENDGAME_BOT` | Early rungs |
| Level | `LEVEL1_COMMON_WORD_BOT` … `LEVEL5_PROBABILISTIC` | Mid rungs |
| Simming | `SIMMING_*` | After static+level cleared **and** CGP/runtime feasible |
| Elite lua | `elite_play` | **After** all default ladder rungs cleared |

**Today:** only HASTY CGP path is wired (`cgp_hasty_move.lua`).

## Commands

From `ai-vault-scrabble/`:

```text
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q
.\.venv\Scripts\python.exe scripts/validate_macondo_cgp_compat.py --seed 20261701
$env:SCRABBLE_ENGINE='rust'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --base-seed <SEED> --games 10 ^
  --experiment-id <EX-ID> --macondo-opponent <ID> --json-out ... --overwrite
```

## Success criteria

| ID | Criterion | Measurement |
| --- | --- | --- |
| **S4-INV** | Ordered ladder | `benchmark-opponents.md` + `LADDER_ORDER`, CGP status per rung |
| **S4-HARNESS** | Parameterized opponent | `--macondo-opponent`; JSON metadata |
| **S4-CLIMB** | Ladder progress | Each rung **CLEARED** or **BLOCKED** with artifact; improvement EX ids cited when looping |
| **S4-TOP** | Hardest default rung | **Significant win** on prefix+main vs hardest CGP default opponent |
| **S4-ELITE** | Elite | **Deferred** until S4-TOP; then same state machine |
| **S4-GATE** | Engineering | `pytest` exit 0 |

## Boundaries

### Always

- New seeds per panel attempt; forbidden seeds unchanged.
- Improvement via new `EX-###`, not post-hoc threshold edits.

### Never

- Advance ladder on prefix mean barely > 0 without **significant win** rule.
- Cherry-pick seeds after a loss.

## Resolved open questions (owner 2026-10-18)

1. **Scope:** Climb default ladder with improvement loop until significant win on hardest default rung; simming when reachable.
2. **Probes:** Prefix-first; crushed → improvement, no main.
3. **Elite:** After all default rungs cleared.

## Approval

- [x] Owner direction captured in-thread (2026-10-18); **D-S4-1** records approval for S4 execution.
