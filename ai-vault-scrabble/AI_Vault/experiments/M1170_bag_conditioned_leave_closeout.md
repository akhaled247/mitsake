# M1170 closeout: bag-conditioned post-refill KLV2

**NO ADVANCE.** Choosing a root by expected KLV2 after a public-pool refill changed 4/16 roots (2 early, 2 middle). On held-out common worlds, mean realized `score + KLV2(completed rack)` gain was **+0.8125 points/view**; the registered hierarchical 95% interval was **[0.00, +2.25]**. The +1.0 mean and strictly positive lower-bound gates failed. Early and middle means were +0.75 and +0.875. Do not integrate or retune on these views.

The cohort used 16 public views across both seat-swapped M1126 control games for clusters 37–40. Each root set had six legal plays. The candidate action was selected from 32 discovery worlds and compared with the static `score + KLV2(current leave)` root on 64 held-out worlds/view. Every world shared its sampled hidden opponent rack and remaining bag order across roots. All 9,216 root-world transitions preserved tile inventory and yielded a seven-tile rack. Runtime was 17.53 s.

This is development evidence on archived positions and a six-root, one-refill KLV proxy. It omits the opponent response and does not estimate win rate, match strength, or game-total clock effects. A positive point estimate is not enough to advance; fresh positions would be required for any future confirmation. No source, champion default, match seed, or production behavior changed.

Artifacts: `M1170_bag_conditioned_leave_preregistration.md`, `M1170_bag_conditioned_leave_screen.py`, `M1170_frozen_fixtures.json`, and `M1170_bag_conditioned_leave_results.json`.
