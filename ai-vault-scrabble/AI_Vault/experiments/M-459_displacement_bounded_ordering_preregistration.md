# M459: Displacement-bounded two-ply root ordering

## Hypothesis

M458 found large average node savings but no bounded K passed the runtime gate because two-ply reordering caused severe position-specific regressions (up to 8.9x wall time for K=8 and 5.3x for K=16/32). M459 tests whether preserving most baseline rank while allowing a limited local displacement retains useful alpha-beta ordering gains and controls the regression tail.

Candidate mode 8 scores the same top 32 immediate-score-favorable root actions with two-ply minimax, then reorders only those actions with a maximum absolute root-rank displacement of two slots. Mode 9 uses a four-slot bound. All other actions retain baseline positions; the complete legal action set enters unchanged exact search. Compare baseline mode 0, full two-ply mode 4, unbounded K=32 mode 7, and modes 8/9.

## Data, procedure, and gates

- Use only the 36 already audited M458 development positions from 18 games. This is a development diagnostic; no held-out or promotion claim is possible from these data.
- Alternate arm order by row. Run every arm on every row with fresh exact solver state.
- Correctness: legal selected move and exact utility equal to baseline for every position.
- Report geometric mean wall and node ratios, per-game macro ratios, improving groups, worst group, and per-row tail regressions.
- Development screen: wall geometric mean <=0.90, at least 60% of the 18 groups improve, and no group macro wall ratio >2.0. A pass only authorizes a new, fresh held-out confirmation registration.
- Analysis cap: 1,200 seconds. No production default change.

## Falsification

If no displacement bound passes, reject this bounded-displacement ordering variant for practical runtime improvement. If it controls tail cost but does not meet overall runtime/group gates, retain only as a component hypothesis. Any legality or utility mismatch invalidates the implementation.

## Reproduction

Freeze this preregistration, M458 audit/results/traces/manifests, analyzer, Rust/Python source, compiled extension, runtime, and NWL23 lexicon. Verify all frozen hashes before analysis.
