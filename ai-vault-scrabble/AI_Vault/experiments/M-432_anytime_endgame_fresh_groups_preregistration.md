# M-432 preregistration: fresh-group replication of anytime endgame selection

## Question

Does preserving a fully completed exact root action reduce move regret on independent game groups, beyond the three reused M417 states that produced the M431 signal?

## Frozen cohort and collection

Reserve seeds `20267255-20267259` for five training games and `20267260-20267264` for five validation games. Clone the frozen M417 project-owned teacher collector into an M432-specific collector; retain its Macondo v0.13.8, NWL23, search configuration, row schema, Python/Rust candidate parity checks, and public-information-only validation. Change only collection ID, fixed two-batch seed table, artifact paths, and bounded caps. There is no test split and no strength panel. Collection cap: 3,600 seconds per five-game batch and 7,200 seconds total; stop on first failure, retire the full block, and do not retry or replace seeds. Register and hash the clone/runtime before collecting.

## Candidate comparison

Use each frozen bag-empty trace row with total known rack tiles at or below six. On the identical public state, run bounded exact endgame with the feature disabled (current default fallback) and enabled (M431 incumbent treatment), each with the same 5,750ms solver budget and 6,000ms full-decision deadline. Re-solve returned continuations exactly from the actual side to move. Do not tune or filter positions based on observed action values. Exclude only terminal rows with no decision and report all other failures/timeouts.

Primary metric: per-position paired change in exact continuation regret, summarized by game-group means separately for training and validation. The single validation analysis is the replication check. Prediction: validation game-macro mean regret change is below zero, with at least three of five validation game groups improving and no legality or 6,250ms ceiling failure. Report all group-level values; no inferential claim if fewer than five validation games yield an eligible state. No repeated look at validation, strength claim, champion/default change, or promotion.

## Falsification and limits

The proposed generalization fails this cohort if validation mean change is nonnegative, fewer than three eligible validation groups improve, any action is illegal, or a decision exceeds 6,250ms. Too few eligible states is a feasibility failure, not evidence for or against the mechanism. Even a pass establishes only fresh-position regret transfer; competitive strength remains untested and EX-182 remains the promotion court.

## Provenance

M431 result: three reused states, mean regret 9.67 to 1.67; see `M-431_anytime_exact_endgame_results.md`. Macondo pre-endgame manual: https://domino14.github.io/macondo/manual/preendgame.html (read 2026-11-11); M432 tests only Mitsake's bag-empty exact solver and copies no external code.
