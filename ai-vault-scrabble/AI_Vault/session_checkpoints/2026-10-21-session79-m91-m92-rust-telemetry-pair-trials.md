# Session 79 — M-91 / M-92 rust depth-2 telemetry + paired trials

**git:** verify at commit (`maturin develop --release` required after pull)

## M-91

- Rust `Depth2DecisionStats` → Python `SearchStats` / bench `search_diagnostics`
- Profile: self-play cap-hit fraction **0.35** on EX-166 court fixture (`profile_union_court_cap_hits.py`)

## M-92

- `pair_trial_samples` on rust depth-2; depth-1 paired still Python-only
- Parity test vs Python on toy fixture

## Gate

`pytest` **360 passed**, 1 skipped.

```text
DONE|session79|M-91+M-92|pytest=360,0,1|cap_hit_fixture=0.35|rung13=BLOCKED|next=M-93
```
