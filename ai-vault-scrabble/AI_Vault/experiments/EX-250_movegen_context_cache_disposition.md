# EX-250 disposition: corrected context-cache synthetic microbenchmark

## Outcome

**STOPPED AT THE REGISTERED FIXTURE-ELIGIBILITY GATE.** The runner and search executed correctly, with 0/96 paired-call mismatches or cap hits. However only 10/32 generated starting views had a legal root move and exercised any context reuse; 22/32 had no legal play under the 12-word test lexicon. The preregistered minimum was 24/32 positions with reuse. Therefore the registered speed summary is descriptive only and must not be interpreted as evidence for or against the cache speed hypothesis.

Among all 96 paired calls, the descriptive treatment/control geometric wall ratio was 0.9150 (position-cluster bootstrap interval [0.8633, 0.9666]); median wall was 1.605 ms control and 1.500 ms treatment. This aggregate is diluted by the 22 ineligible positions and does not pass the registered <=0.90 practical-speed criterion even descriptively. Do not subset to the ten eligible positions for a post hoc efficacy claim.

On exercised treatment calls, cache telemetry showed reuse (the raw JSON preserves each call); the pilot and EX-245 test already establish that the intended code path is wired. The failure here is fixture support, not an implementation correctness failure. No NWL23 asset, Macondo process, official game seed, retired cohort, or champion/default was used.

## Interpretation and next action

The registered fixture did not supply enough legal root positions to test repeated-reply caching at the planned sample size. This does not falsify the underlying board-context reuse mechanism. Do not repeat the same seed/fixture cohort or relabel the descriptive interval as confirmatory. Any follow-up needs a new preregistration and a deterministic synthetic position generator that establishes legal root support before timing, without selecting positions based on measured cache outcomes. Given the small apparent absolute savings and the owner's current asset-free restriction, prioritize other permitted correctness/source audits unless a materially stronger test fixture is available.

## Reproduction and artifacts

- Preregistration and pre-run amendment: `EX-250_movegen_context_cache_repair_preregistration.md`
- Freeze v01 is preserved as the pre-import-stop record; freeze v02 superseded it before any measured data.
- One-shot result: `EX-250_movegen_context_cache_results.json`
- Runner: `mitsake/scripts/ex250_movegen_context_microbench.py`
- Reproduce the stopped run with the command in the preregistration. It is a one-shot diagnostic; do not rerun as a new sample.
