# M-333 results: ESS-triggered sequential posterior

**Disposition:** mechanism screen passes its preregistered amended gates. The ESS threshold improves cost/stability tradeoff relative to fixed128 on this controlled state set, but does not eliminate root-action errors and provides no strength evidence.

## Implementation and correctness

Added opt-in `observed_play_softmax_adaptive_gaddag_posterior`: start with 64 public-consistent rack proposals, process batches of 16 using the exact normalized tau=3 wide-GADDAG likelihood, stop at merged-posterior ESS >=45 or cap at128. Fixed existing models/defaults are unchanged. The sampler keeps one seeded proposal stream and accumulates raw likelihood mass. A focused test verifies that the adaptive hard-cap posterior exactly matches fixed128 for the same RNG seed.

Focused posterior/GADDAG tests passed (8 tests), Python compilation passed, and `maturin develop --release` passed with only existing dead-code warnings. The 40-state held-out run also completed without update exceptions or adaptive-only fallbacks; every state reaching 128 matched fixed128 posterior weights within the preregistered `1e-12` tolerance.

## Development and held-out measurements

Threshold 45 was selected on 20 reused M-315/M-332 development states. It matched fixed128 root choices on 20/20 development states, but this is calibration only. The EX-281 turn trace was not usable for posterior reconstruction because it does not record Mitsake's rack; a first attempted audit failed on all 51 rows with `KeyError: acting_rack_before`. No algorithm result was produced from those rows. The failure and output are preserved in `M-333_adaptive_ess_heldout_EX281.json`.

The amended holdout used 20 deterministic local NWL23 games (seeds 333000-333019) between temperature-3 softmax-over-static-equity agents. It retained the first two eligible midgame opponent plays per game, yielding 40 states across 20 game seeds. This is a model-matched mechanism set, not competitive evidence.

| Measure | Fixed64 | Adaptive | Fixed128 |
|---|---:|---:|---:|
| Mean particles | 64 | 103.2 | 128 |
| Mean posterior update (ms) | 238.4 | 244.3 | 296.1 |
| Adaptive savings vs fixed128 | — | **17.5%** | reference |
| Root choices matching fixed128 | — | **37/40 (92.5%)** | 40/40 |
| Adaptive root choices matching fixed64 | — | 33/40 | — |

Adaptive stopped at64 in 12 states, 80 in2, 96 in3, and112 in2; it reached128 in21. Three adaptive roots differed from fixed128; all stopped early (ESS 46.9 at96, 52.8 at112, 47.2 at112). Thus ESS is a useful cost/stability proxy on this set, not a correctness certificate or confidence bound. It met the preregistered >=36/40 agreement and >=15% update-savings gates, with zero fallback/parity failures.

The first M-333 runner output incorrectly retained a stale `selected==51` check after amendment to a 40-state dataset. Raw per-state rows are unchanged. [Independent gate recheck](M-333_adaptive_ess_gate_recheck.json) applies the amended criteria and confirms a pass; the runner predicate is corrected for future runs.

## EX-282 competitive screen

All three five-game arms completed on fresh seeds `20266254-20266258`, with no truncations or helper timeouts. Macondo's helper RNG is not seed-controlled; same initial seeds/seat schedule do not provide common opponent randomness. Per-seed differences are therefore exploratory paired diagnostics only.

| Arm | W-D-L | Mean spread (approx. 95% interval) | Score rate | Mean search ms/decision | Mean native search-call ms/decision | Wall time |
|---|---:|---:|---:|---:|---:|---:|
| Adaptive treatment | 1-0-4 | -43.4 [-107.3, 20.5] | .20 | 4,750.9 | 4,448.7 | 948 s |
| Fixed64 diagnostic | 3-0-2 | +1.0 [-88.9, 90.9] | .60 | 4,352.1 | 4,158.9 | 738 s |
| Uniform control | 1-0-4 | -73.4 [-147.7, 0.9] | .20 | 4,847.1 | 4,718.4 | 1,096 s |

Per-seed search-seat spreads (adaptive/fixed64/uniform): `20266254 -36/+61/-54`; `20266255 -123/-57/-178`; `20266256 +51/+131/+55`; `20266257 -1/+4/-97`; `20266258 -108/-134/-93`. Descriptive paired deltas: adaptive-uniform +30.0 (approx. t interval [-26.6,+86.6]); adaptive-fixed64 -44.4 ([-109.5,+20.7]). The five-game estimates are highly uncertain and Macondo randomness is unpaired.

Adaptive mean search compute was 1.98% below uniform, within the +/-5% band. However, adaptive mean spread (-43.4) missed the non-crushed gate (> -40) by 3.4 points; only 1/5 wins and score rate .20. Fixed64 was not crushed and scored +1.0, but averaged 9.16% less compute than adaptive. The EX-282 treatment is therefore **ineligible for confirmation**. Retire the whole seed block. Do not promote or change defaults.

Instrumentation correction: `root_gen_seconds` encloses the entire `scrabble_native.search_choose_depth2` FFI call, not just legal root enumeration. The 4,448.7ms field is broad native search-call time and cannot identify its hot stage. Posterior inference totaled 15.36 seconds across 51 updates (about 301 ms/update); the end-to-end decision mean remains 4,750.9ms. Search decisions overran 6,000ms 20 times. M-334 separately measured direct root move-list enumeration in tens of milliseconds, so the earlier root-generation attribution is withdrawn.

## Archive and next experiment

- [Preregistration](M-333_adaptive_ess_posterior_preregistration.md), [development calibration JSON](M-333_adaptive_ess_development.json), [held-out rows](M-333_adaptive_ess_heldout_local.json), and [gate recheck](M-333_adaptive_ess_gate_recheck.json).
- [EX-282 preregistration](EX-282_adaptive_posterior_preregistration.md); panel JSON/JSONL under `bench-external/EX-282_*_20266254_5games.*`.
- Local state generator: `mitsake/scripts/m333_generate_local_states.py`; calibration and evaluation scripts: `m333_adaptive_posterior_calibration.py`, `m333_adaptive_posterior.py`.
- Seeds `20266254-20266258` are consumed/retired. No conditional confirm or guardrail was reserved. Next fresh strength seed: `20266259`.

Next research direction: profile and accelerate **root legal-move generation**, which currently dominates live decision cost. Evaluate whether the M-331 wide GADDAG can serve the root move generator with exact action parity and lower tail latency. Adaptive posterior remains opt-in; EX-182 and champion defaults are unchanged; rung13 remains blocked.
