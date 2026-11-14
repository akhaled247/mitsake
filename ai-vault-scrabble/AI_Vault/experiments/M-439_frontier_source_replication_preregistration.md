# M439: Fresh replication of frontier-shaped endgame generation

## Question and hypothesis

Does the M438 frontier-seeking self-play controller produce more reachable public endgame groups meeting the fixed high-branching descriptor than greedy-score and static-equity self-play on independent seeds?

M438 is discovery only: frontier qualified 4/5 paired seeds, versus 2/5 for each control. M439 is an independent source-feasibility confirmation. It does not test move quality, M431, or playing strength.

## Frozen design

- Use 30 fresh common seeds, `20267500-20267529`, with the same three deterministic self-play controllers and exact policies from the M438 implementation freeze. Each controller plays both seats. Pair all policies on the same initial bag seed.
- Primary outcome: per-game indicator that at least one state has empty bag, combined racks at most six, and candidate slate at least 16. Candidate slates use the frozen equity/score-union procedure with a 12-candidate cap per component.
- Primary comparisons: paired frontier versus greedy, and paired frontier versus static equity. Apply one-sided exact McNemar tests to both comparisons and Holm correction across the two tests at familywise alpha 0.05.
- Minimum practical yield: frontier must qualify at least 12 of 30 game groups. This is a source feasibility threshold, not a strength margin.
- A source-confirmation pass requires the minimum yield and a Holm-adjusted significant win against both controls. Anything else is inconclusive/no-go for using this policy to generate a downstream M431 cohort.
- Record only per-game public eligibility counts and slate summaries. Do not record or inspect selected moves, candidate values, score outcomes, hidden racks, or future draws.
- Hard-cap each 30-game policy batch at 900 seconds and the whole run at 2,700 seconds with the external process-tree watchdog. Any failure retires all 30 seeds without retry.

## Data separation and decision

M438 discovery seeds 20267495-20267499 are excluded from M439. M437's invalid-launch artifacts remain unopened and are excluded. No validation/test data are used. A passing M439 would license a separate preregistered position-corpus design; it does not license opening M431 values or changing any production default/champion.
