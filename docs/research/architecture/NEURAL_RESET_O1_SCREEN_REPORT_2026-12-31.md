# Neural Reset O1 Screen Report — Allocation Screen (2026-12-31)

**Decision: inconclusive_stop (no promotion, no panel).** Sequential
halving (B) vs uniform allocation (A) at matched trials/clock:
paired spread +0.640, 95% CI [−1.597, +2.898] — CI lower < +2.0 MEME,
so promotion fails; CI upper ≥ +2.0 and mean > 0, so the preregistered
prune rule also does not trigger. Per preregistration: stop, report,
no panel, no retry/reuse.

## Execution audit

- Preregistration: `NEURAL_RESET_O1_ALLOCATION_PREREG_2026-12-31.md`
  including Amendment 1 (Critic PASS 09d5c4e8); runner
  `tools/o1_screen.py` sha256
  `aacae8bf6926f7a7f828c64c8e2ea41197c5ae07e23366d30fc5cb4b58fa2b76`
  (Critic implementation PASS at d245bf18/3796ddd6).
- Attempt 1 halted pre-run on the original 300-seed band (154 valid
  roots; see `NEURAL_RESET_O1_SCREEN_ATTEMPT1_REPORT_2026-12-31.md`);
  Amendment 1 extended the band before any outcomes existed.
- Frozen invocation executed exactly once under Amendment 1:
  `$env:SCRABBLE_ENGINE='rust'; mitsake\.venv\Scripts\python.exe docs\research\architecture\tools\o1_screen.py --roots 240 --workers 8 --out docs\research\architecture\O1_SCREEN_RESULTS.json`
  (exit 0). Consumed valid roots: 240, root_index 0–239 contiguous,
  game seeds span 1880000003–1880000463 (first 240 valid in
  1880000001–1880000600, plies cycling by valid-root index).
- Metering: worker CPU sum **1,387.2 s = 0.385 core-hours** plus
  parent prefilter 22.4 s (cap 1 core-hour); wall **223.5 s**;
  `stopped_reason: null`; stop checks per wave of 40 roots.
- Clock gate PASS: max overrun **0.0 ms** (exact-0 rule;
  `clock_gate_pass: true`).

## Results (240/240 roots valid)

| Endpoint (paired per root) | Mean | 95% CI (cluster bootstrap, 20,000, seed 1880200001) | Gate |
|---|---:|---|---|
| Spread B−A (primary) | +0.640 | [−1.597, +2.898] | FAIL promote (lower < +2.0); prune not triggered |
| Spread B−C (descriptive) | +1.601 | [−0.704, +3.849] | reported |
| MP B−A (secondary) | +0.0049 | [−0.0070, +0.0173] | reported |

Arm mean spreads (terminal, actor perspective): A −18.68, B −18.04,
C −19.64. Switch rates: B vs A 44.6% (107/240 roots choose a different
move), B vs C 46.7%. Realized B−A paired SD 17.73 (SE 1.14) makes the
preregistered CI-lower ≥ MEME promotion rule very conservative
(clearing it at this SE requires an observed mean ≥ +4.24, so a true
+2.0 effect would clear with only ~2.5% power). The observed CI
upper bound +2.90 excludes effects above ~+2.9 at 95% confidence;
per preregistration the decision is therefore inconclusive (not
prune), no panel; no strength claim.

## Interpretation

Sequential halving changes the chosen move on ~45% of roots but buys
no measurable terminal-spread gain at matched 12×8 trials and a 1 s
clock (+0.64 ± 2.25). Combined with O0's failure (deeper classical
search does not confirm at powered size) and the prior allocation
negatives (M-749/M-758/M-759/M-1481), simulation-budget reallocation
within the current depth-2 court is not a supported strength lever.
No panel is preregistered or run; no default change; no strength
claim. Results file: `O1_SCREEN_RESULTS.json` (per-root rows with
choice keys and choose times included).
