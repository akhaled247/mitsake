# M630 preregistration amendment: activation telemetry gate

**Recorded before implementation or data collection.** This amendment clarifies the screen's tail-activation gate so its denominator is directly observable in the existing per-game diagnostic stream.

The screen proceeds only if all preregistered screen gates pass, including compute matching, and among all M630 treatment decisions classified as a clear lead or clear deficit by the frozen `z` rule, at least 50% actually rank candidates by the corresponding tail statistic. Clear-state decisions that fall back to mean spread because fewer than two candidates have 16 complete samples count as inactive in this denominator. Parity-band decisions are excluded. Report lead/deficit/parity counts separately, along with active-tail and fallback counts. A screen exceeding the 5% compute mismatch boundary is inconclusive and does not advance to confirmation.

This is a conservative mechanism-coverage rule: insufficient samples reduce measured activation instead of disappearing from the denominator. It does not alter the hypothesis, formula, samples, court, seeds, strength endpoint, or promotion criteria. Implementation must expose state-band and active/fallback counters in the frozen per-game diagnostics; if those counters cannot be verified, do not collect the screen.
