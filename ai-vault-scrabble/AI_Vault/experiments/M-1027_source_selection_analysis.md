# M-1027 source selection analysis (2026-12-13)

## Mandate

Audit **root-relevant** opponent rack / world inference from **observed opponent plays and exchanges**, distinct from closed sampling tricks and from M-1022–M-1026 inner-eval / clock families.

## Pattern from prior cycles

M-1022–M-1026 moved inner eval, spread proxies, or root trial scheduling; root argmax rarely moved (**0–1/12**). The remaining lever is **which opponent hidden racks** depth-2 trials explore at the root.

## Excluded (not M-1027 implement)

| Mechanism | Reason |
| --- | --- |
| M-1005 `search_native_partial_opponent_rack` + `pair_trial_samples` | retained opt-in; CRN / partial-draw procedure, not inference |
| M-1004 antithetic rack pairs | closed local screen |
| M-974 partial Python unseen-pool draw | exploratory draw-only; not inference |
| M-980 / M-976 fixed-world draw order | closed NO_SUPPORT |
| Rack-strata / world-order / bingo-stratified families | EX-276 class; closed or duplicate |
| `draw_conditioned_observed_play` | **existing**; EX-258–267 / EX-260 / M-783 Macondo & predictive cohorts **closed**; conditions on **opponent play tiles + known own refill draw** |
| `observed_play_posterior`, `counterfactual_choice_filter`, `resample_move_*`, `persistent_observed_play_smc`, `observed_play_softmax_*` | implemented; M-739 / M-922 / EX-261+ predictive or panel history; not a fresh root-action mechanism |
| M-1014 `leave_weighted_rack_sample` | duplicate EX-200 |

## Audit finding (code)

All production posteriors in `opponent_belief.py` gate on **observed opponent board plays** (`opponent_placements` nonempty). On opponent **pass/exchange** turns the code returns `no_observed_opponent_play` and inference **does not run** (see comment at line ~474). **Exchange count** is inferable from public bag/rack transitions but is **never** used to update trial racks.

`draw_conditioned_observed_play` is the closest root lever but is **not genuinely new** for a prospective M-1027 opt-in screen under this audit.

## M-1027 route

**Bounded seedless diagnostic** on fresh fixtures **102710007–102710117** (no new `SearchAgent` default, no Macondo):

1. Classify opponent turns in the greddy warm-up (play / exchange / pass).
2. Measure play-turn `draw_conditioned` eligibility and posterior concentration vs uniform sampling (descriptive; not a keep/revert arm).
3. Counterfactual root action: `opponent_rack_model=uniform` vs existing `draw_conditioned_observed_play` under the M-10xx **12×64 @ 6000 ms** court (matched work gates descriptive only).
4. Summarize how often rack inference **could** move root ranking vs actually does on this cohort.

## M-1028 nomination (if diagnostic supports)

**`exchange_count_observed_play_posterior`** (new opt-in `opponent_rack_model`):

- **Trigger:** last opponent public action is an **exchange** (board unchanged after our play; bag count increases by inferred **k**; opponent rack size unchanged).
- **Update:** particle filter over opponent racks; likelihood = static-equity softmax probability of **some** legal exchange of **k** tiles (plays + passes + exchange multisets in action space), temperature fixed prospectively.
- **Distinctness:** first model using **exchange observations**; not draw-conditioned hypergeom (play tiles), not partial CRN, not antithetic, not inner-eval.

Authorize **separate** M-1028 prereg + implementation only after M-1027 diagnostic gates on exchange-turn prevalence and root sensitivity.