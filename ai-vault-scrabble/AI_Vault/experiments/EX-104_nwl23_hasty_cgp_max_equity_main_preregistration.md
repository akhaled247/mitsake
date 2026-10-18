# EX-104 — NWL23 formal rung 1: 20-game main `max_equity` vs `macondo-hasty-cgp`

Status: **preregistered** (before run)

## Rationale

EX-102 (+28.8) and EX-103 (+18.5) are both **ambiguous** on 10-game prefixes (wide CIs). S4 allows optional **main** panel after positive prefix signal to tighten CI toward **significant_win**.

## Protocol

- 20 games; kwargs = EX-102 (`reply_eval=max_equity`, depth-1 @ 2500 ms, trials=4, candidates=6)
- `SCRABBLE_ENGINE=rust`; opponent `macondo-hasty-cgp`

## Seeds

`20262461` … `20262480`

## Runtime

Expect ~600–700 s wall (EX-102/103 ~31 s/game); must stay ≤ 1200 s projected for 40-game rule — 20-game main is in scope.

## Disposition

**significant_win** → formal rung 1 **CLEARED** under ladder court kwargs `max_equity` (not champion default without adoption EX).
