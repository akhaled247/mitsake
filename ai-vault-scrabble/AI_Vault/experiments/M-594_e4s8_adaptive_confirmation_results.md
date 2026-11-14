# M594 results: adaptive E4+S8 20-pair exploration confirmation

**Disposition:** Integrity passed. The preregistered paired-improvement criteria were not met. The adaptive arm shows a promising absolute result on this equal-clock setup, but not a confirmed advantage over control. No rung clear or default change.

## Integrity

All three arms completed 20/20 terminal games on seeds 20270213?20270232. All 19 frozen hashes matched. Zero truncations, helper/error log events, illegal actions, or >1200ms decisions. Total panel wall time was 2709.0s, below the four-hour cap. See `M-594_integrity_audit.json`.

## Preregistered paired results

Adaptive minus current `equity_score_union` control: mean **+16.45**, game-pair bootstrap 95% CI **[-17.75, +49.50]**, 13 positive pairs. The primary CI crosses zero, so it did not confirm a paired improvement.

Adaptive minus fixed E4+S8: mean **+29.80**, CI **[-45.35, +91.25]**, 12 positive, 6 negative, with two ties. This secondary interval also crosses zero.

## Absolute results and compute

Control finished 10?0?10, mean spread +34.45 (panel 95% CI [-17.80,+86.70]). Fixed E4+S8 finished 9?1?10, mean +21.10 ([-37.50,+79.70]). Adaptive E4+S8 finished 13?0?7, mean **+50.90** ([+4.29,+97.51]). The adaptive arm?s absolute interval is above zero in this altered equal-clock setup, but it is not the official EX-182 court and the paired difference against control is inconclusive.

Adaptive completed 18,467 full depth-2 trials across 234 decisions (78.92/decision), versus 15,310 across 242 (63.26/decision) for fixed E4+S8 and 22,428 across 250 (89.71/decision) for control. Mean search time was 603.1ms, 509.1ms, and 675.4ms per decision respectively. The adaptive work increase over fixed persisted, while the primary strategic comparison remained noisy.

## Decision

Do not claim general superiority from the paired test and do not change defaults. Because the adaptive arm?s absolute spread met the mean-and-positive-CI numeric screen under a nonofficial timing setup, run a separately preregistered confirmation using exact frozen EX-182 court settings on fresh seeds. The official gate remains mean spread >=+8 and 95% CI lower >0; the equal-clock exploration panels cannot clear it.

## Reproduction

Preregistration: `M-594_e4s8_adaptive_confirmation_preregistration.md`; freeze: `M-594_implementation_freeze.json`; frozen analyzer: `mitsake/scripts/m594_e4s8_adaptive_confirmation.py`; integrity/results: `M-594_integrity_audit.json`, `M-594_results.json`; panel logs, JSON, and turn streams for all arms.
