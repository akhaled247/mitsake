# EX-231 preregistration: bingo quiescence extension

## Hypothesis

Depth-2 rollouts stop after the root move and one sampled opponent reply. When that reply is a seven-tile bingo, the line is tactically volatile and a fixed horizon can select a root move without observing the opponent's next answer. A single four-ply extension only on this event may improve move choice while avoiding the cost and evaluator changes of a full depth-4 rollout (EX-213).

## Single primary intervention

Add opt-in `search_bingo_quiescence_extension=true` to the Rust EX-182 court. Start every trial at depth 2. If the sampled opponent's first reply places all seven tiles from a seven-tile rack, extend that same trial through one more opponent/our move pair (effective depth 4). Do not extend on root bingos, non-bingo replies, exchanges, or passes. Do not recurse beyond this one extension. Preserve the same sampled public-information rack and draw world through the extended line.

All other EX-182 settings remain fixed: Rust depth 2, 1200 ms cap, 12 candidates, 8 trials, `equity_score_union`, max-score reply, legacy spread objective and transition, uniform rack model and allocator, exact endgame threshold 6, and score-sacrifice guard. No PUCT, posterior, static-equity evaluator, win-probability objective, or clock-policy overlay.

Record extension trials and decisions, cap-hit and fallback counts, time spent, opponent bingo frequency, and legality of each extended rack/draw transition. If the cap is reached during the extension, use the existing fallback semantics and record that trial as incomplete.

## Seeds and gates

- Registered before preregistration and implementation: screen `20264156`–`20264160`; eligible 20-game confirm `20264156`–`20264175`; hasty-cgp guardrail `20264176`–`20264180`.
- Full pre-change and post-change pytest; Rust release build and focused native transition/search tests before the panel. Never run pytest concurrently with a Macondo panel.
- Crushed screen: mean spread `<= -40` or score rate `<= .15`; no confirm if crushed. Otherwise run the full 20-game confirm on the registered start seed.
- Clear requires mean spread `>= +8` and 95% CI lower `>0`; significant loss requires mean `<= -8` and CI upper `<0`; otherwise ambiguous and no promotion.
- Run the guardrail and same-seed timeline for every completed panel. Record exact CLI, revision/dirty-tree status, CI, score rate, cap-hit, extension counts, timeline legality and loss patterns. Timeout consumes the block.

## Provenance

Transfer from Don F. Beal, [*A Generalised Quiescence Search Algorithm*](https://doi.org/10.1016/0004-3702(90)90072-8), which motivates selective search extension while a tactical sequence remains unsettled. The Scrabble trigger (an observed seven-tile opponent bingo) and one-cycle extension are original. No code or game data is copied.
