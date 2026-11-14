# M-340 results: interleaved trial-phase attribution

**Disposition:** H340b passed. In this local fixed-work sample, post-reply transition/value work dominates the non-reply trial body. The phase includes our response generation and still needs finer attribution.

## Results

- 20/20 positions completed, no cap hits, exact action and aggregate work parity in every profiling-on/off pair.
- Profiling-on median paired overhead: **-0.31%**; treat as no measurable overhead, not a speed benefit.
- Stage timing sanity passed on all 20.
- Median setup share of non-reply trial time: **0.085%**; setup >=60% on 0/20.
- Median post-reply remainder share: **99.915%**; post-reply >=60% on 20/20.

M-340 is a valid diagnostic result for these 20 local states. It does not identify which operation inside the post-reply interval dominates. That region includes refill draws, own response move generation/evaluation, transitions, mask maintenance, and value updates. No search or production defaults changed.

## Artifacts

- [M-340 preregistration](M-340_interleaved_trial_phase_preregistration.md)
- Raw per-state and paired samples: `M-340_interleaved_trial_phase.json`
- Harness: `mitsake/scripts/m340_interleaved_trial_phase.py`
- No strength seeds used; EX-182/champion unchanged.
