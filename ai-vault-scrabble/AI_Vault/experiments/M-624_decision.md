# M624 decision

- **Disposition:** preregistered usefulness gate failed (one of three gap regimes passed; two required).
- **Findings:** at Δ=.25, early stop 4.885%, mean 62.945 samples/arm, conditional wrong-stop 7.185% [6.494%,7.944%]; at Δ=.50, early stop 53.576%, mean 52.373 samples, conditional error 0.110%; at Δ=1, early stop 100%, mean 16.616 samples, zero wrong stops in 100k replicates.
- **Interpretation:** current rule is useful for very large gaps in these synthetic bounded IID laws, but misses the registered savings target at the medium gap and flags conditional error at the small gap. No real-game or strength inference.
- **Integrity:** source schedule and last-on-tie fixtures passed; frozen seeds/source matched; no M623 game data or M620 result rows used.
- **Production:** no stop rule, default, champion, or benchmark change.
- **Next:** compare a time-uniform confidence-sequence candidate against the same fixed-budget baseline on fresh preregistered simulation seeds before any native implementation.
