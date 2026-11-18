# M727 seed-free feasibility and exact-prior verification

**Date:** 2026-11-17. **Primary family:** Belief state, rack inference, hidden-information modeling. **Target cohort:** not reserved or collected.

## Correctness discovery and repair

The first cold-start probe (fixture 7270001, 64 proposals) completed in 4.354s, but it used the preexisting posterior path without correction for the physical multiplicity of complete pre-play racks containing the observed played tiles. It is latency-only and retired; no action values or rack labels were inspected. M680's documented correction exposed the inherited prior omission before M727 value evaluation.

M727 amendment 02 registered the corrected proposal measure: sample residual old racks from the post-play pool, then reweight by complete pre-play rack multiplicity divided by residual proposal multiplicity; use that correction alone for the physical-prior control and multiply by frozen action-policy likelihood for treatment. The code adds this behavior behind the opt-in `physical_prior_correction` flag and exposes the matched prior distribution only through explicit diagnostics. Default behavior remains unchanged.

An independent exhaustive physical-subset fixture includes duplicate letters, a blank, played tiles, action likelihoods, and refill. The normalized corrected proposal distribution exactly matches the enumerated current-rack distribution. A second integration fixture verifies the updater emits normalized prior and posterior distributions from the same 64 proposals. Focused tests also preserve legacy opt-in and deadline behavior.

## Warmed high-bag feasibility

Fresh seed-free fixture 7270201 used GreedyAgent for the first two plays in local NWL23 Game; current bag count was 76. The Rust bridge and lexicon trie were warmed before timing. One 64-proposal corrected update used the frozen M704 equal HASTY/SIMMING mixture (temperatures 2 and 6), returned `updated=true`, 64 proposals, 64 posterior support states, 64 prior support states, ESS 64.0, and a normalized prior diagnostic. Cold native initialization was 1.326s; warmed update was 0.069s, below the registered 500ms threshold. This is a single feasibility measurement, not a p95 estimate or strength result.

## Verification and disposition

Command from `mitsake/`:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_m727_physical_rack_prior.py tests/test_m642_leave_likelihood.py tests/test_m629_action_conditioned_rack_posterior.py tests/test_m676_exact_rack_belief.py -q
```

Result: **21 passed**. The M727 correction tests include independent exact physical-subset equality, duplicate/blank multiplicity, impossible support, and matched updater output. The command also covers established M642/M629/M676 behavior. The earlier test-run defects (test expectation arithmetic and a temporary misplaced `return` during editing) were corrected before the final passing run; no target data were read or used.

**Gate:** seed-free correctness and single-root feasibility pass. **Not established:** posterior calibration, decision-value improvement, ordinary competitive strength, or Macondo strength. The exact low-bag fixture is a small exhaustive mathematical oracle, not an external-game confirmation. All fixture IDs 7270001 and 7270201 are retired. No target seed reservation, promotion, or default/champion/EX-182 change.

**Next:** build the sealed public-root/actual-rack collector and fixed-budget action-value scorer; verify root reconstruction and label isolation on new seed-free fixtures; freeze implementation and reserve fresh Macondo seeds only after those gates pass.
