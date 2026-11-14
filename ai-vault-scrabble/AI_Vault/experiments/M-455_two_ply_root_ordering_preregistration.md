# M455: Two-ply minimax-informed root ordering

## Motivation and hypothesis

M451's actor-score-first root order cut nodes on nine development states but failed M452's held-out gates. M453/M454 found that static internal score tie-breaks swung sharply by position and did not generalize. These results point to a missing interaction: a locally low- or high-scoring move may change the opponent's reply surface. M455 tests a different mechanism: estimate each root action by the best opponent reply at one additional ply, using actual Scrabble move generation and exact score-difference backup, then order the full exact root search by that estimate.

The two-ply estimate is ordering-only. The existing full exact minimax determines the returned action and utility. Compare unchanged baseline root/history order (mode 0) with the two-ply minimax ordering (mode 4). Do not combine with M451/M453 ordering modes.

## Frozen development data and gates

- Reserve ten fresh mobility-selfplay training games on seeds `20267625-20267634`, in two fixed five-game batches.
- Persist public states and candidate-slate widths only. Analyze every state with bag empty, combined rack size <=6, and slate>=16 after integrity/privacy audit; no game outcomes or private racks are used.
- For each state, run paired fresh baseline and two-ply ordering exact solves, alternating arm order by row. Check legal action and exact utility parity. Record end-to-end wall time around the native call (including the two-ply ordering prepass) and full-search nodes.
- This is development only. Report paired node and time ratios by state and game group. A useful next-stage signal requires exact parity, geometric mean end-to-end time ratio <=.90, lower game-macro log-time in at least 7/10 game groups, and no single game group's mean time ratio above 2.0. Node reduction alone does not pass if preprocessing costs more time.
- Total analysis cap: 1,200 seconds. No test split, M450/M454 validation rows, tuning, or promotion.

## Falsification

If exactness fails, reject the implementation. If node counts fall but end-to-end runtime misses the gate, classify the prepass as too expensive and investigate incremental reply scoring/native representation before another cohort. If runtime is neutral or worse, reject this two-ply ordering architecture. Preserve mode 0 as default regardless.

## Reproduction

Freeze public collector, auditor, supervisor, analyzer, this protocol, seed ledger, Rust/Python source/runtime, compiled extension, and NWL23 before collection. Collect and audit first, then run the frozen exact comparison.
