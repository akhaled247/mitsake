# M1305 protocol amendment 02 — deterministic-repeat template

The second smoke used disjoint development seeds 13050981–13050982. It completed 32 paired policy records (two root actions × eight worlds × two continuation policies), and the inline legal/tile replay checks passed for those records. The final deterministic-repeat check then raised `AttributeError` because it passed a `PublicView` where the legacy rollout helper requires a reconstructed `Game` template. No aggregate or advancement result was produced. Preserve the outputs and exclude all M1305_smoke02 records from analysis.

Recovery now passes `rollout.root_game(public_view)` to the repeat check, matching the already successful paired calls. No policy or gate changes. A third disjoint smoke uses seeds 13050971–13050972 and the prefix `M1305_smoke03_*`; neither earlier smoke seed pair may be reused.
