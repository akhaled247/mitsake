# M-339 results: interleaved profiling overhead

**Disposition:** H339a passed. The opt-in timers did not show measurable runtime overhead in this paired screen; action and completed-work parity were exact.

## Results

- 20/20 local states completed with one warmup and two measured off/on pairs.
- Same-state on/off selected actions matched in every pair; aggregate completed-work counts matched; no cap hits.
- Paired median overhead for profiling-on vs profiling-off: **-0.02%** (treatment was marginally faster; interpret as timing noise, not a speed gain).
- Overall runtime: **225.4s**.

This same-process interleaved measurement is stronger than M-338's cross-run comparison. It shows diagnostic timers are cheap on this workload, but it does not retroactively pass M-338. M-338 remains recorded with its preregistered cross-run overhead gate failed. M-340 repeats the phase attribution with interleaved controls.

## Artifacts

- [M-339 preregistration](M-339_profile_overhead_preregistration.md)
- Per-state/pair JSON: `M-339_profile_overhead.json`
- Harness: `mitsake/scripts/m339_profile_overhead.py`
- No strength seeds; no production settings changed.
