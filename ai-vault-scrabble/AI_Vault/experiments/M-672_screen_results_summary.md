# M672 screen result

The frozen screen completed all five seed pairs with integrity PASS. Both arm configs, seed coverage, terminal coverage, output hashes, zero helper/process errors, and run-manifest return codes passed. Combined wall time was 454.367s under the 7,200s cap. There were no decision deadline overruns in either arm.

Paired treatment-minus-control spreads by seed 20296153-20296157 were **[-112, +50, +169, +157, +25]**, mean **+57.8**. Four pairs were positive and one negative. This is the preregistered futility screen only: the all-five-loss/mean<=-40 stop did not trigger. It is not confirmatory strength evidence. Control mean spread was -40.2 (1-0-4), treatment +17.6 (2-0-3). Mean measured search decision time was 130.536ms control and 505.327ms treatment; both recorded zero deadline overruns.

The frozen analyzer created `M-672_screen_activation.json` with `confirmation_authorized=true`, bound to screen results SHA-256 `16e6048bb3d8e2d1f58bc83362959764d8c4336d547225548aaeb023779bf9b5`. No outcomes were used to tune or change the treatment. Confirmation seeds 20296158-20296177 are now authorized under the preregistered procedure. No default/champion/EX-182 change.

Integrity audit and raw panel/turn/console hashes are in `M-672_screen_integrity_audit.json` and `M-672_screen_results.json`.
