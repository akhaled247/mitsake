# EX-139–142 — Rung 12 `macondo-level5-prob` disposition

| EX | Knob | Mean spread (95% CI) | Gate |
| --- | --- | --- | --- |
| EX-139 | equity-static confirm | +40.5 (−21.4 to +102.4) | ambiguous |
| EX-140 | dual pool + floor | +41.4 (−5.1 to +87.9) | ambiguous |
| EX-141 | champion rollout (no floor) | **−47.7** (−98.8 to +3.4) | **crushed** |
| EX-142 | equity-static main 20g | +6.9 (−22.1 to +35.9) | ambiguous |

**Formal rung 12 not cleared.** Equity-static court remains best known package vs level-5 prob (rollout hurts).

## EX-143–146 (session 70)

| EX | Knob | Mean spread (95% CI) | Gate |
| --- | --- | --- | --- |
| EX-143 | `equity_score_union` 20g | +23.9 (−11.8 to +59.6) | ambiguous |
| EX-144 | `candidates=8` 10g | +48.9 (−12.1 to +109.9) | ambiguous |
| EX-145 | `candidates=8` 20g | +31.2 (−21.2 to +83.5) | ambiguous |
| EX-146 | level-5 court amend (union+k=8) 20g | +3.2 (−43.5 to +49.8) | ambiguous |

**Mechanism note:** `equity_lead_floor=1e9` collapses search to static equity over the candidate set; depth/trials knobs ineffective under this court.

**Next:** move-gen / equity audit vs Macondo level-5, or preregister **reduced floor** panel (risk: EX-141-class rollout) — new `EX-###` only.
