# M612 preregistration amendment: selector runtime gate

**Date:** 2026-11-14, before the M612 input freeze and execution. The original preregistration listed selector runtime as a measured diagnostic but did not specify a pass threshold. Add this fixed mechanism gate: mean descriptor-cell selector runtime over all eligible positions must be no more than 2.0 times the mean E4+S8 selector runtime measured on the same pre-generated legal move lists. Use `time.perf_counter` around only candidate selection, not move generation/equity computation. No post-result changes. This gate is additional to the registered action-coverage, equity-regret, legality, and fixed-12-root gates.

