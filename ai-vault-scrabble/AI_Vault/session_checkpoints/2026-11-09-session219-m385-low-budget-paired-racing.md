# Session 219 — M-385 low-budget paired racing (2026-11-09)

## Verified mission state

- Initiative `NWL23-MACONDO-ELITE`, phase `S-BELIEF-SEARCH-CORE`.
- Rung 13 remains blocked; lead court EX-182, champion and production defaults unchanged.
- M-381 conditional confirm seeds `20266799-20266818` remain retired. Next unreserved strength seed is `20266819`; register a fresh block before collection.
- No commit, push, publication, champion change, or EX-182 alteration.

## M-385 disposition

Preregistered before implementation/evaluation: four equal-96-call move-selection methods on up to 40 reused M-377 public roots, each compared against 256 new shared holdout worlds. The run completed with 39 roots and one registered timeout (root 19, seed `20266697`, game 18, turn 20; 240-second cap). No retry or replacement. The 39 complete root IDs are unique; every method had exactly 96 evaluations/root. The 30-root minimum was met.

Primary contrast: paired sequential minus independent uniform mean holdout regret `−3.249185`; root-bootstrap 95% interval `[−4.917465, −1.712743]`, 10,000 resamples, seed `3850001`. This meets the frozen `mean <= -2` and upper-CI `< 0` signal gate. Method mean regrets: independent uniform `5.026`, paired uniform `2.903`, independent sequential `2.186`, paired sequential `1.776`. Mean runtimes were 1.99–2.03 seconds/root. The paired-uniform arm's descriptive benefit indicates common-world pairing may explain some of the signal.

**Interpretation:** exploratory move-identification signal only. M-377/M-384 roots were reused; the 256-world, 12-candidate oracle is approximate and uses a fixed depth-2 evaluator. This is not fresh-position confirmation, general playing-strength evidence, or permission to promote/change defaults.

Artifacts:

- Preregistration: `experiments/M-385_low_budget_paired_racing_preregistration.md/.json`
- Freeze: `experiments/M-385_implementation_freeze.json`
- Runner/test: `mitsake/scripts/m385_low_budget_paired_racing.py`, `mitsake/tests/test_m385_paired_racing.py`
- Raw results: `experiments/M-385_low_budget_paired_racing_results.json`
- Durable progress including timeout: adjacent `.progress.jsonl`
- Analysis and SHA-256 provenance: `experiments/M-385_low_budget_paired_racing_analysis.json`
- Human report: `experiments/M-385_low_budget_paired_racing_results.md`

The schedule smoke test and `py_compile` passed before freeze. The M-310 audited source trace and audit hashes are in the analysis manifest. No game outcomes or opponent hidden racks were analyzed.

## Next action: M-386

Test the 96-call paired-sequential versus independent-uniform contrast on genuinely fresh public positions, with a new frozen seed block, M-310 audit before root extraction, and separate discovery/holdout random streams. Keep the M-385 point/upper-CI gate unchanged; preserve the other two allocation methods if the budget allows. Do not reuse M-377 positions. Register the seed block before game collection. A positive result remains move-identification evidence; a separate competitive panel and EX-182 promotion process are required for strength claims.

Do not change champion/default/EX-182; do not commit or push.
