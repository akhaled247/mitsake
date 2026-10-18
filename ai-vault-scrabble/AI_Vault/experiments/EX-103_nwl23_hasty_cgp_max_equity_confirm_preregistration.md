# EX-103 — NWL23 formal rung 1: confirm `max_equity` vs `macondo-hasty-cgp`

Status: **preregistered** (before run)

## Hypothesis

EX-102 first `max_equity` prefix: mean **+28.8**, 5–5, **ambiguous** (CI crosses 0). Independent 10-game prefix on new seeds tests whether positive mean persists toward **significant_win** (mean ≥ +8, CI lower > 0).

**Kwargs:** identical to EX-102 (`reply_eval=max_equity`, depth-1 @ 2500 ms, trials=4, candidates=6).

## Seeds

`20262451` … `20262460`

## Disposition rules

- **significant_win** → mark formal rung 1 **CLEARED** for ladder (optional 40-game main later); document kwargs as ladder court config (not champion default without adoption).
- Else stay **BLOCKED** on rung 1; no further max_equity replicates without new hypothesis.
