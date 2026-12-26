# M1427 loss census closeout

**Disposition: bagless-only and missed-bingo selection hypotheses not supported; investigate pre-endgame rack trajectory next.** This retrospective diagnostic uses the completed M1372 panel after its blind integrity audit (462 games, 0 audit errors). The panel explicitly forbids strength inference. No hidden rack assignment, fingerprint, or internal opponent state was read.

## Loss localization

There were 234 losses, including 41 by 1–20 points. All 41 close losses ended by normal playout. Search's mean game-total decision time was 990 ms in these close losses and 936 ms in wins, so this cohort does not point to a simple clock underuse pattern. Bag-empty exact solves occurred in 14/41 close-loss games and 112/228 wins; this does not support a bagless-only diagnosis. In 36/41 close losses, Search made at least one turn after the bag emptied; the final recorded bagless-turn margin was a median 11.5 points behind. These summaries do not establish causality.

The initial move-word proxy appeared to show fewer bingo moves in losses. M1428 tested the actual mechanism by replaying every Search turn with 1–14 tiles in the bag through the local native legal move generator and NWL23. All 924 logged choices matched a generated legal move. A seven-tile play was available on 3/84 close-loss turns (3.6%) and 66/458 win turns (14.4%); Search selected one on 3/3 and 65/66 such opportunities, respectively. Thus the apparent bingo-selection deficit was mostly opportunity frequency, not failure to choose an available bingo. The 1.0% difference in conditional selection rests on one missed opportunity and is not actionable.

## Next hypothesis

The remaining descriptive signal is that close-loss positions offered fewer legal bingo opportunities in the bag 1–14 phase. This may reflect earlier leave/rack trajectories, board state, or luck. Next, use outcome-blind development positions to test whether matched legal alternatives change next-turn bingo availability under common refill draws. Stop this line if the effect is small or unstable; do not add a bingo preference bonus based on these retrospective counts.

Artifacts: `M1427_results.json`, `M1428_results.json`, `M1428_smoke.json`; runners: `mitsake/scripts/m1427_loss_census.py`, `mitsake/scripts/m1428_bingo_opportunity_census.py`.
