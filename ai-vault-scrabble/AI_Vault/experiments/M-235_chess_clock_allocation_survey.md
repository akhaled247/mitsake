# M-235: chess time-allocation transfer

## Survey result

EX-226 tested rack-capability bingo stratification and was crushed. Its simming screen had a **.5161** cap-hit fraction and **1,140 ms/decision** mean search time, with an unchanged 1,200 ms base cap. The next package changes the search resource policy, not the bingo event or its probability model.

Šolak and Vučković's *Time Management During a Chess Game* surveys six time-management models and reports experiments with Rybka and Shredder ([ICGA Journal / IOS Press](https://journals.sagepub.com/doi/10.3233/ICG-2009-32403)). A later chess time-allocation study identifies the number of legal moves and position stage among useful time-allocation features ([Guga et al. PDF](https://cis.temple.edu/~jiewu/research/publications/Publication_files/Paper_Guga.pdf)).

## Transfer to Scrabble

Use a deterministic per-decision budget multiplier from two root features: the full legal-move count and the static-equity gap between the top two legal moves. Many legal moves and a small top gap signal a less settled choice; few moves or a large gap signal a more settled choice. The EX-227 preregistration freezes the transform and bounds the multiplier. No source code, chess data, or game tables are copied.

This is a new clock-allocation hypothesis after EX-226's crushed bingo-sampling hypothesis. It retains the EX-182 default evaluator and uniform rack model to isolate clock allocation.
