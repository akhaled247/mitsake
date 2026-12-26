# M1405 closeout — larger-rack proofs are feasible, with alpha-beta ahead

**Registered feasibility gate passed.** Across 300 fresh games, all reached an unfinished bag-empty state; 253 had 11–14 combined rack tiles and 47 had 1–10. At the same 100 ms cap, alpha-beta completed 62/253 high-rack proofs (24.5%), versus DFPN 52/253 (20.6%); paired completion-rate difference DFPN minus alpha-beta was −0.0395. All 51 shared completions agreed on category. There were no cap violations. Low-rack completions were 17/47 and 16/47, respectively.

The high-rack feasibility gate is met (at least 20 roots and 20 proofs across solvers, no category disagreement). This authorizes only the separately preregistered M1406 label-quality screen. It is not evidence that any training label was wrong or that play strength improves. No solver source or production default changed.

Evidence: `M1405_results.json`, independent timing/progress audit `M1405_analysis.json`, `M1405_progress.jsonl`, `M1405_smoke.json`, and source freeze.
