# M1388 protocol amendment 02 - lock-file serialization fix (pre-outcome)

The corrected-clock run reached lock-file construction without opening outcomes, but `json.dumps` rejected the `Move` object inside the smoke-action summary. This is a serialization-only defect. The runner now omits the raw `Move` from smoke diagnostics and records its existing public move ID instead. No roots, actions, timing, gates, seeds, worlds, or engine behavior change. Lock file was not written and no outcome existed. Source freeze refreshed before rerun.

Corrected runner SHA256: 59a627d8504fa1a96784b08e67b34c92c7f9081e5d1c90ce04b741cca0468272
