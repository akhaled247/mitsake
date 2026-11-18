# M692 preregistration amendment 03: exact Brier scaling

**Date:** 2026-11-16. **Timing:** During interface audit, before M692 implementation, seed reservation, or data.

Fix the Brier formula to match the established M680 scoring definition exactly. For a 27-type predicted composition `p` and actual rack composition `q[t] = count[t]/rack_size`, compute `Brier = (1/27) * sum_{t=A..Z,blank}(p[t] - q[t])^2`. The primary/secondary paired contrasts and thresholds in M692 remain unchanged; this amendment removes scale ambiguity and prevents threshold reinterpretation after outcomes. No M692 data exist.
