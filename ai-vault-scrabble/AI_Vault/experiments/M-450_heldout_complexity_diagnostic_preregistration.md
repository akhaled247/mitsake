# M450: Held-out exact-complexity descriptor diagnostic

## Purpose and hypothesis

M449 found a development-only descriptor lead: the sum of exact native opponent legal-reply counts over every legal root play had Spearman rho=.650 with exact nodes, versus .353 for the ranked candidate slate, on nine rows from five games. Rack size was similarly associated with nodes, and the branching sum missed one slow root. M450 tests whether the descriptor ordering generalizes to fresh game groups. It does not test or change move choice.

Primary prediction: on the new cohort, `reply_count_sum` has positive Spearman correlation with native exact node count and exceeds `candidate_slate_size` by at least 0.10 absolute rho. If either condition fails, the M449 descriptor lead does not replicate under this source. This remains a descriptive diagnostic with no strength inference.

## Frozen cohort and procedure

- Reserve 15 fresh mobility-selfplay validation games on seeds `20267585-20267599`, split into three fixed five-game batches.
- Record public decision states and recomputed ranked candidate-slate width only. No selected actions, move values, game scores/outcomes, or private fields are persisted or opened.
- After integrity/privacy audit, analyze every state satisfying the existing M447 eligibility rule: bag empty, combined rack size <=6, and slate width >=16. Require at least eight eligible game groups before calculating descriptor correlations; otherwise classify source feasibility as insufficient and do not inspect solver outcomes.
- For each eligible state, calculate the exact same M449 descriptors: slate width, full legal root move count, sum/max/median of native opponent reply counts after each legal root play (terminal rack-outs have zero replies), combined rack tiles, duplicate excess, blanks, occupied board tiles, and score spread. Solve the root with the same native exact solver and record nodes and elapsed time.
- Primary statistic: Spearman rho of `reply_count_sum` and exact nodes minus Spearman rho of slate width and exact nodes. Report both correlations, their difference, all per-game rows, and leave-one-game-out sensitivity. No feature fitting, threshold tuning, seed replacement, repeated analysis, or opening of M447 validation/test data.
- Cap each source batch at 3,600 seconds, collection at 10,800 seconds, and exact-complexity analysis at 1,800 seconds. A cap or integrity failure retires the affected frozen cohort and yields no strength inference.

## Interpretation

Passing the descriptive prediction only licenses the descriptor for later preregistered position discovery. It does not validate a timeout classifier or justify enabling M431. Failure means the reply-sum feature is not sufficiently general on this source distribution; next investigate exact search's move-ordering/cutoff behavior or generate legal adversarial endgames. M431 stays opt-in/default-off and the champion/promotion court is unchanged.

## Reproduction

Freeze collector, privacy auditor, supervisor, complexity analyzer, this preregistration, seed reservation, current Python/Rust runtime, native extension, and NWL23 lexicon before collection. Run the supervisor preflight, collection, then public audit. Only if the eight-game public gate passes, run the frozen held-out analysis.
