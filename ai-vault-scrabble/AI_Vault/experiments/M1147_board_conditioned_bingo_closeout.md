# M1147 board-conditioned next-turn bingo diagnostic

**Verdict: KLV2 remains predictive under the intervening board response; no separate simple bingo feature is supported.** On 12 outcome-blind M1126 public views (four early, four middle, four late; 12 distinct clusters), six KLV-equity roots each were evaluated on 128 common sampled public worlds. Each world sampled the opponent rack from public unseen tiles, refilled Mitsake from the remaining bag, applied the opponent's legal maximum-score reply, and tested Mitsake's next-turn bingo availability on the resulting board.

Nine views had nonconstant root bingo rates; three were constant and retained as undefined. Mean within-view Spearman correlation between KLV2 retained-leave value and next-turn bingo availability was **0.578**; the preregistered cluster bootstrap 95% interval was **[0.405, 0.746]**. The strongest-leave root also had the highest estimated bingo rate in **6/12** views. Phase means among valid views were early **0.554 (2/4 valid)**, middle **0.505 (3/4)**, and late **0.644 (4/4)**. Runtime was **1,155.8 seconds** for 9,216 root-world evaluations.

The strong-association rule passed (mean >=0.50, lower bound >0.25). KLV2 therefore tracks this richer board-conditioned bingo proxy in this cohort, though it does not identify the best root reliably in every view. This is not evidence that changing the KLV coefficient or move policy improves wins. No source, default, or match seed changed.

All public inventory, sampled rack, legal reply, post-reply tile-conservation, and seven-tile rack checks passed. Per-world outcomes, fixtures, progress, script, and source/lexicon hashes are preserved in the M1147 artifacts.
