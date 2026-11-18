# M705 preregistration amendment 01: exact phase-schedule comparator

**Date:** 2026-11-17. **Timing:** before implementation, Tier1, seed reservation or data collection.

The original M705 preregistration abbreviated the existing phase comparator as T6 for bag-before-action >=10 and T3 otherwise. The actual frozen Mitsake helper `phase_conditioned_action_temperature` uses T6 only when both the bag before the observed action and the current public bag are >=10; otherwise it uses T3. The M705 comparison is corrected to call that existing helper unchanged. M705 treatment and shared controls retain the M704 phase definition based only on bag-before-action (`>=10` versus `1-9`).

This corrects the baseline description to match the current implementation. It changes no M704 maps, treatment mechanism, data selector, primary endpoint, test threshold or compute budget. The amendment is recorded before M705 implementation and before any seed reservation or use.
