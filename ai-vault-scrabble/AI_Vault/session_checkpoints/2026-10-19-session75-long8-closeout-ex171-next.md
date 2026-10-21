# Session 75 — long-8 closeout + EX-171 path

**rev:** `60a68cb` (dirty)  
**LOOP:** `S-RUNG13-LEAD-CONFIRM` — **M-50** done; **M-52** EX-171 SC-RUN next

## Long-8 gates (mean spread, 95% CI)

| V | EX | Mean spread (95% CI) | Gate |
| --- | --- | --- | --- |
| V1 | 163 | **−78.3** (−221 to +65) SC-RUN | crushed |
| V2 | 164 | **−71.8** SC-RUN | crushed |
| V3 | 165 | **−35.8** (−101 to +30) | ambiguous |
| V4 | 166 | **−11.9** (−63 to +39) | ambiguous — **lead** |
| V5 | 167 | **−23.6** (−93 to +46) | ambiguous |
| V6 | 168 | **−65.0** SC-RUN | crushed |
| V7 | 169 | **−70.5** SC-RUN | crushed |
| V8 | 170 | **−66.3** (−154 to +21) SC-RUN | crushed |

**Lead court:** EX-166 → formal confirm **EX-171** on `20263301+`. Prereg **EX-171–173** + seeds registered.

## Ops note

Simming panels: use `ai-vault-scrabble/.venv` after `python -m maturin develop --release`; stale user-site `scrabble_native` lacks `solve_exact_endgame`.

## EX-171 confirm (fresh seeds)

| Stage | Mean spread (95% CI) | Gate |
| --- | --- | --- |
| SC-RUN 4g | **−15.0** (−67.7 to +37.7) | PASS |
| Confirm 10g | **−20.2** (−82.9 to +42.5) | **ambiguous** |

## Next

- **M-54:** EX-172 main 20g — first attempt **STOP** game 5/20 CGP timeout @ 900 s; retry @ **1200 s** same seeds
- Rung 13 remains **BLOCKED** until **M-60**
