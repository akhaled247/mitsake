# M1326 — shared super-rack max-score preflight closeout

**Closed / score-only adaptation not advanced.** Across 16 fresh post-root boards, 64 independently sampled opponent-rack pairs all fit the existing 15-tile super-rack bound and had exact legal-count parity between M679's shared traversal and the optimized native max-score batch. Median super-rack size was 11 tiles (p90 13).

The shared superset expansion was too large: median 2.28× and p90 5.20× the sum of the pair's independent legal move counts, failing the frozen ≤2.0/≤4.0 gates. The existing M679 shared-likelihood traversal, used as an upper-cost proxy for a score-only reduction, was 2.84× the optimized native batch at the median and 6.74× at p90, also failing its 1.5×/3.0× gates. No score-only reducer or engine source change was implemented. The result does not rule out a differently structured GADDAG compatibility-mask traversal; it rejects this simple reused-super-rack route under the measured ordinary-board workload.

Evidence: `M1326_shared_superrack_maxscore_preflight_preregistration.md`, aggregate `M1326_shared_superrack_maxscore_preflight.json`, and `mitsake/scripts/m1326_shared_superrack_maxscore_preflight.py`. Rack and board data remained local; no strength inference.
