# M-1057 closeout — bounded win-first bag-empty proof

**Status: PROTOTYPE CORRECTNESS PASSED / NO COMPETITIVE CATEGORY ADVANCE / NO MATCH.** A separate native API runs a full root legal-action set through two null-window alpha-beta passes using the existing TT bound semantics: first prove spread ≥1; only if that fails, prove spread ≥0. It returns a legal immediate-score fallback and `category=None` on timeout. It exits on a proven W/D result and does not continue an exact-spread search. SearchAgent routing and champion defaults are unchanged.

Six disjoint M951 public views were frozen: three competitive leads (+51, +21, −20) and three losing controls (−169, −179, −99), all empty-bag with 7–10 rack tiles. Proof completed 5/6. Competitive proof categories were win in all three, at 38 ms, 1.5 ms, and 2.4 ms (190, 0, and 0 nodes); controls proved loss in 2/3 at 3,609 ms / 27,966 nodes and 625 ms / 4,282 nodes. The remaining 10-tile control hit its 5 s cap at 5,029 ms / 50,405 nodes and returned a legal fallback.

Bounded exact root spread completed 3/6. All three completed oracle categories matched the proof. On the two competitive positions where both action continuations and root oracle completed, win-first regrets were 0 and 5 points; threshold-6 regrets were 9 and 0. The third competitive proof selected a +61 winning continuation while threshold-6 continuation timed out; thus its relative category is unknown. No strict W/D upgrade was observed among comparable competitive actions; gates were frozen before measurement. No local game panel or seeds were invoked.

Checks: focused Rust tests passed for W/D/L/pass, immediate rack-out, zero-budget legal fallback, and recursive exact-oracle category parity; focused pytest bridge test passed; native release build passed. No source-backed solver bottleneck fix is justified. M1038 remains held.

Artifacts: `M-1057_profile.json`, progress log, frozen positions, preregistration, and runner. The API is an opt-in prototype only; do not route production decisions or infer strength from this screen.
