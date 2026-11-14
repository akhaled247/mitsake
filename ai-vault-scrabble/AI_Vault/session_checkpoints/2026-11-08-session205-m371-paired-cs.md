# Session 205 — M-369 cap disposition and M-371 paired-CS audit

## Verified route

- M-369 closed **incomplete before collection**. Its 40-game seed block `20266479-20266518` is retired unused; zero games/seeds were consumed. No strength/exact-regret inference. Next fresh strength seed `20266519`.
- M-370's independent Bernoulli repeated-look audit did not support false-prune inflation; its actual Scrabble correlation transfer remains untested.
- M-371 is a synthetic mechanism calibration of paired-action empirical-Bernstein confidence sequences. It does not use Scrabble seeds or make strength claims.
- M-301 seal, champion, production defaults/routing, and EX-182 promotion court remain unchanged.

## M-371 result and M-372 current run

Preregistration: [`M-371_paired_cs_preregistration.md`](../experiments/M-371_paired_cs_preregistration.md). Script: `mitsake/scripts/m371_paired_cs_audit.py`. Result target: `experiments/M-371_paired_cs_audit.json`.

- Mechanism: all unordered action-return differences on shared iid synthetic worlds; normalized bounded pairs; two-sided anytime empirical-Bernstein CS; Bonferroni alpha across 28 pairs; eliminate only when leader's paired lower bound exceeds zero.
- Source: Howard et al. 2021 Theorem 4 and polynomial stitched boundary, DOI `10.1214/20-AOS1991`, preprint https://arxiv.org/abs/1810.08240.
- Frozen grid: 8 arms, best-vs-alternative gaps `{0,.02,.06}`, shared-noise variance fractions `{0,.5,.9}`, 1,000 replicates/cell, up to 1,024 worlds and 8,192 arm-evaluations, RNG seed `3710001`.
- A pre-result smoke test caught a gap scaling bug; the script and preregistration were corrected from alternatives `0.5-gap/7` to `0.5-gap`. The smoke draw was not counted. Initial two batches were stopped before any artifact; first for vectorization, second after identifying the gap mismatch. No aggregate results were observed. Correction log is in the preregistration.
- Corrected smoke test for gap `.06`, shared fraction `.9`: best retained, stopped at 742 worlds. This is feasibility only.
- Corrected full audit completed in 549.922 seconds. All nine cells had 0/1,000 false best eliminations; every Wilson 95% upper endpoint was 0.383%. At gap .06, mean worlds fell 995.6 -> 871.3 -> 706.4 as common-noise fraction increased 0 -> .5 -> .9. At gap .02, every replicate used all 1,024 worlds. No direct independent-CS comparison; no Scrabble inference. Results: [`M-371_paired_cs_results.md`](../experiments/M-371_paired_cs_results.md).
- No false elimination is Monte Carlo calibration, not a proof. Script hash after corrected run: `b414ad9e30a085ec0f5188c5da03c9d0a59ba757cb90a5d26ff529c89ee7830d`.

## M-372 current run

Preregistration: [`M-372_paired_vs_independent_cs_preregistration.md`](../experiments/M-372_paired_vs_independent_cs_preregistration.md). Script: `mitsake/scripts/m372_paired_vs_independent_cs.py`; output `experiments/M-372_paired_vs_independent_cs.json`.

- Compares paired CS, independent-arm CS, and fixed uniform at the same maximum of 8,192 action evaluations; 8 arms, gaps .02/.06, common-noise fraction .5/.9, same-sign/mixed-sign loading structures, 500 replicates/cell, seeds 3720001 and bootstrap 3720002.
- Smoke checks for all three methods passed; script import was corrected after the initial invocation failed before simulation due module path. No result was produced in that failed invocation.
- Full corrected M-372 batch was launched 2026-11-08 09:09 UTC from `mitsake/`; process/session is active. No result artifact yet. If interrupted, verify artifact absence before rerunning.
- M-372 effort cap begins at preregistration creation (check timestamp); at most eight hours. No benchmark seeds.

## Next actions

1. Wait for M-372; validate all 8 cells and 500 replicates/method/cell.
2. Write the results memo, compute paired regret intervals and familywise error, and update vault/task routing.
3. Select the next study from M-372: if paired CS has clear same-sign savings without mixed-sign harm, develop a Scrabble world model and calibration audit; if not, diagnose or retire the mechanism.
4. Do not infer Scrabble strength or change champion/defaults/EX-182.

## Reproduction

From `mitsake/`: `python scripts/m371_paired_cs_audit.py`. The script requires NumPy. Syntax and a deterministic one-trial smoke check passed after the pre-result correction.
