# Leave-one close-alternative continuation diagnostic (2026-12-27)

**Status: preregistered before measurement; retrospective local diagnostic; no
official seeds or engine changes.**

## Question and cohort

The Astra plateau analysis found a repeatable pattern: Macondo leaves one tile
more often at bag 2-6, while only 18 unchosen alternatives in M1476 are close
on both immediate score (within 5 of chosen) and static equity (within 5 of the
static leader), and 15 are admitted/guard-eligible. It also found no evidence
supporting an automatic leave-one bonus but left open whether full continuation
utility ranks those specific affordable alternatives differently.

Use the fixed 18 close unchosen roots from `boundary_kernel.archive()` /
`plateau_references.boundary_roots()` (M1476 control public views only). For
each root choose the highest-static-equity eligible leave-one placement as the
alternative (`alt`) against the recorded action (`chosen`); no new selection
or tuning. Reconstruct the public board and actions without hidden data before
sampling worlds.

## Paired world evaluation

For each root sample four deterministic public-world deals from the view's
unseen multiset (world seeds `148800000 + root_index*4 + wi`, using the
existing `m1378.make_world` semantics) and apply either the recorded action or
`alt` to the same world. For each arm and world evaluate two continuations to
terminal (cap 180 plies):

1. **Static continuation:** the frozen `m1378` static-equity rank-one policy
   (`m1381.terminal.finish`).
2. **Greedy continuation:** deterministic `native_best_play` maximum-score
   play, falling back to the frozen static picker only when no play exists.

Compute actor-relative terminal MP (win=1, draw=0.5, loss=0) and spread for
each paired world; aggregate per root (4 worlds), then report paired mean
`alt - chosen` MP and spread with 20,000 root-cluster bootstrap replicates for
each continuation (seeds `148800123` and `148801123`). Report missing/illegal
branches and action differences.

## Gate and disposition

This is a local terminal-proxy falsification, not a match or strength claim.
If either continuation shows non-positive mean MP delta (or a CI lower bound
not above zero for a positive rule), reject an automatic leave-one alternative
on this cohort and close the lead without retuning, official seeds, engine
edits, or default change. A positive result would still require a separate
preregistered fresh-cohort/continuation test before any deployment design.
