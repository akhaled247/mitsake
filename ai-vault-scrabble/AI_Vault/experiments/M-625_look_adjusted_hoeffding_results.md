# M625 result: simultaneous look-adjusted Hoeffding certification

**Date:** 2026-11-14. **Primary family:** Compute allocation / metareasoning. **Disposition:** analytic safety mechanism passed its preflight; registered usefulness gate failed. Synthetic diagnostic only.

## Frozen experiment

The candidate used a simultaneous two-sided Hoeffding radius for all 12 arms and all 13 eligible looks: `sqrt(2 ln(2*12*13/.025)/n)`. A leader could stop only when its lower endpoint strictly exceeded every rival's upper endpoint. The union-bound derivation limits any interval miss to alpha=.025 under the stated independent bounded-return model. Preflight fixtures checked last-on-tie behavior, no stopping before round four, no certification among tied zero-variance arms, and certification after strict separation. The simulator matched fresh M624 comparator source and Rust search source hashes.

Three new seeds each generated 100,000 two-point bounded replicates per gap. No M624/M620 result rows, M623 outcomes, or Scrabble game seeds were inputs.

## Results

| Gap | Hoeffding early-stop rate | Mean samples/arm | Wrong certificates | Current rule early-stop rate | Current-rule mean samples |
|---:|---:|---:|---:|---:|---:|
| 0.25 | 0/100,000 | 64.000 | 0 | 4.91% | 62.93 |
| 0.50 | 0/100,000 | 64.000 | 0 | 53.70% | 52.30 |
| 1.00 | 0/100,000 | 64.000 | 0 | 100.00% | 16.61 |

The candidate produced no early certificates in any gap and therefore met zero of the three registered usefulness regimes (two required). The maximum-gap result confirms that the chosen universal radius is too wide for this 64-sample budget on the tested distributions. The zero observed error is not empirical proof of the analytic bound; the finite-horizon union-bound argument supplies that guarantee under its model assumptions.

The current rule's small-gap conditional wrong-stop rate again exceeded 5% on this fresh random block (7.034%; its stop rate was 4.91%). At gap .50 it stopped on 53.70% of runs with mean 52.30 samples and conditional wrong-stop rate 0.143%; at gap 1.00 it stopped on all runs after mean 16.61 samples. These are source-matched synthetic observations, not game error estimates.

## Interpretation and disposition

The proposed bound is a verified conservative stepping stone but is not useful for allocating Mitsake's fixed rollout budget as preregistered. Do not integrate it or tune alpha/radius on these seeds. M624/M625 together show the tradeoff: the existing pointwise rule can stop at meaningful rates but has a small-gap conditional-error concern in this model; the union-bound rule avoids observed erroneous stops but never saves work. A next confidence method would need variance adaptation or a sharper martingale boundary, then a fresh safety/power test before native integration.

No production allocator, default, champion, official benchmark, or strength claim changes.

## Reproduction

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe scripts\m625_look_adjusted_hoeffding.py freeze
.\.venv\Scripts\python.exe scripts\m625_look_adjusted_hoeffding.py run
```

Freeze and full method-by-gap rows are in the adjacent JSON artifacts.
