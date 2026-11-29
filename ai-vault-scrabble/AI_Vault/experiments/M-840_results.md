# M840 result: persistent exchange-policy type did not clear its Brier gate

**Status:** exact implementation gates passed; registered synthetic predictive gate failed. This is not a real-opponent or playing-strength result.

## Registered outcome

- All 144 preregistered episodes completed in **22.46s**, below the 60s cap. Seeds 8400001-8400144 are consumed; no NWL23 or Macondo data/process was used.
- The exact posterior matched the independent physical-instance oracle for all **194 unique pool/evidence/model cases**. Probability mass was exact, and persistent/reset rack posteriors were identical after one observed exchange.
- Persistent-type Brier was lower in two of three pools, satisfying that subgate. Pooled mean Brier was **0.9715831** for persistent type and **0.9720055** for reset type: a **0.0435%** relative reduction, far below the registered 5% gate. Therefore the full hypothesis gate failed.
- Mean posterior probability assigned to the true persistent policy type was **0.5176**, descriptive and close to the 0.5 prior.

| Pool | Persistent Brier | Reset-type Brier | Result |
| --- | ---: | ---: | --- |
| 0 | 0.968626 | 0.969139 | Persistent slightly lower |
| 1 | 0.959048 | 0.959803 | Persistent slightly lower |
| 2 | 0.987075 | 0.987075 | Equal |

## Diagnosis

The registered policy pair was weakly distinguishable in the frozen pools. A post-run exact model-structure audit found prior rack mass where the types preferred different actions of **2/15** in pool 0, **29/120** in pool 1, and **0** in pool 2. In pool 2, all racks contain unique faces, and both registered rules select the same preferred one-tile exchange. This explains why the latent-type signal was negligible in that stratum. This descriptor is explanatory only; do not alter or reweight M840 episodes.

The result rejects a ≥5% Brier benefit for this exact type pair, pools, and sample. It does not falsify persistent latent policy inference when policy types produce observably different behavior. Do not retune the policies or reuse M840 seeds/evidence as a new test set. M836's values remain protocol-quarantined and were not used.

## Integrity and boundaries

The corrected episode-count amendment preserves 144 episodes (24 in each of 3 pool × 2 type strata). The source freeze verified before the formal preflight and seed run. Source and result hashes are in `M-840_manifest.json`. No code is connected to production; champion/defaults and competitive criteria remain unchanged. M794 remains the latest valid competitive screen.

## Reproduction

From `mitsake/`, run `.venv/Scripts/python.exe scripts/m840_persistent_exchange_type.py` to reproduce the frozen synthetic episode analysis. This command is for reproduction only; do not use the consumed frame for tuning or a new gate. Focused correctness check: `.venv/Scripts/python.exe -m pytest tests/test_m840_persistent_exchange_type.py -q` (4 passed before source freeze).
