# M1387 closeout — reply-policy activation exceeded the fair clock

The preregistered activation root passed legality and top-six checks, but the candidate stopped before the terminal cohort. With identical depth-1 6x4 support and sampling, `max_score` completed 24 trials in 83.8 ms using native search; `level5_mix` completed the same 24 in 7,422.4 ms on the Python reference path. Both chose the same root action. This exceeded the 2,050 ms per-decision limit, so no outcome was opened and no strength inference is available.

Attribution isolated exhaustive Python reply generation/equity ranking. A development falsification benchmark on 24 paired reply states found native top-32 plus Python rerank reproduced the exact Python top-three list on 24/24; it reduced reply-ranking time from 10.09 s to 0.512 s (19.7x). Native top-3 alone matched the ordered Python top-three on only 19/24 due to tie ordering and omitted tied boundary actions. M1388 therefore tests a top-32 shortlist, exact Python rerank, and full-generation fallback on ambiguous cutoff ties before any terminal outcomes.

Artifacts: M1387 preregistration, `M1387_activation_failure.json`, and the native-shortlist development evidence embedded in this closeout. No official seeds, terminal outcomes, engine defaults, or champion settings changed.
