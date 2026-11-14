# M-328 results: streaming exact softmax

**Disposition: exact, but below the speed gate.** On all 20 frozen M315 states with 64 common rack worlds, the streaming accumulator matched every probability within 1e-12 and every legal-move count exactly. Median paired native-call speedup was 3.44%; p90 moved from 2,080.1 ms to 2,008.6 ms. The preregistered gate required 15% median gain, so the path is not integrated into posterior inference.

The result suggests that retaining a vector of scored moves and making a second softmax pass are not the main cost. Legal move traversal, scoring, and duplicate detection remain. The opt-in native function is preserved for the next controlled comparison.

- Preregistration: [`M-328_streaming-exact-softmax_preregistration.md`](M-328_streaming-exact-softmax_preregistration.md)
- Raw artifact: [`M-328_streaming_softmax.json`](M-328_streaming_softmax.json)
- Runner: `mitsake/scripts/m328_streaming_softmax_timing.py`
- Focused tests: 6 passed; release native build succeeded.
