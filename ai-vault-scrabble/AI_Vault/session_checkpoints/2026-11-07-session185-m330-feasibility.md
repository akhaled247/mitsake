# Session 185 — M-330 GADDAG feasibility

M-330 added an opt-in lexicon-derived GADDAG builder and exact small-fixture test. The focused release-native test passes, including empty-board, blank/repeated-letter, and one-tile cross-word cases. The latter exposed and fixed a single-tile orientation guard bug.

Full filtered NWL23 construction (196,601 words) produces 4,663,380 minimized nodes, exceeding the existing KWG's 22-bit pointer capacity (4,194,304). Build failed cleanly in 2.05 seconds; no truncation or pointer wrap occurred. Frozen M-315 parity, timing, p90 and RSS gates were therefore not run. The transformed-symbol estimate was corrected from 18,840,630 to 18,644,029. Result and reproduction details: [M-330 result](../experiments/M-330_gaddag-likelihood-movegen_results.md).

No strength seeds were allocated; next fresh strength seed remains `20266249`. No champion, production default, or promotion court changed. Preserve all pre-existing dirty/untracked work; no commits.

**Continuation:** M-331 should implement a GADDAG-only wider-pointer representation, separate from Macondo KWG serialization. Measure full NWL23 construction time and peak RSS under M-330's 30-minute/2-GiB limits. If it fits, run M-330's unchanged exact parity and paired timing gates. If it fails, archive measured cause and continue structural search.

**Verification:** Release maturin build completed; `pytest mitsake/tests/test_m330_gaddag.py -q` passed (1 test). Full-list build returned the documented node-capacity error.
