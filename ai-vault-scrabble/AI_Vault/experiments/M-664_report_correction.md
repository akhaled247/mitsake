# M664 report rendering correction

**Date:** 2026-11-16.  
**Scope:** Text-rendering error only; no labels, metrics, checkpoint, threshold, or decision changed.

The frozen `M-664_test_analysis.json` records `memory_gate_below_1gib: true` and peak process memory of 852,164,608 bytes. The generated Markdown report incorrectly says the memory gate failed because its renderer reports the overall adequacy gate result in the memory sentence. The memory gate **passed**. M664's overall adequacy gate failed solely because the preregistered game-weighted NLL improvement was +0.014116, below the required +0.02; its paired game-cluster 95% interval was [+0.002503, +0.025346]. The prediction point threshold failure is not repaired by the positive lower bound. This correction does not alter or reinterpret the frozen JSON metrics.
