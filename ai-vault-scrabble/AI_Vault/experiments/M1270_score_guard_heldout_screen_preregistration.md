# M1270: held-out value of the depth-one score-sacrifice guard

Date: 2026-12-21

## Question

On separate public M1126 game-0 views, does the production score-sacrifice
guard retain moves with greater independent depth-2 reference value than the
raw 6x4 rollout choice? M1255 found a +1.32-point/view estimate on 12 contexts,
but its cluster bootstrap interval [-0.63,+3.77] was inconclusive. This screen
uses the disjoint 40-view M1269 cohort and fresh choices/reference worlds.

## Frozen design

- Reuse only the public views in `M1269_common_rack_pairing_freeze.json`; do
  not read any game outcomes. The M1269 arm results are not inputs.
- Control: native Rust depth-one, six equity roots, four independent samples
  per root, guard disabled. Treatment uses identical settings and paired seed,
  with the score-sacrifice guard enabled. Since the guard is applied after
  identical rollout evaluation, each pair must have identical trial work.
- Run 16 paired choice seeds/view, alternate arm order. Both arms have a
  2,000 ms total-decision deadline and 20 ms reserve.
- Compare selected roots on 32 newly generated common opponent racks/view,
  evaluated by native depth-2 legacy value. Reference seed 127003121 is
  independent of M1269 choice/reference seeds.
- Primary: guard-selected minus raw-selected mean reference value. Bootstrap
  the 40 source clusters with 20,000 resamples (seed 127003221), using each
  position's mean over paired choices and common reference worlds.

## Advance gate and limits

Advance only to a separate prospective external strength comparison if the
two-sided 95% source-cluster bootstrap lower bound exceeds zero, all actions
are legal, both arms complete exactly 24 trials on every decision, and no
decision exceeds 2,000 ms. Report guard override rate and wall time. No
threshold may change after results.

This is a development reference screen only. It cannot support a game-strength
claim or change the production default. No official match seeds are used.

Choice seed: 127003021. Reference seed: 127003121. Bootstrap seed: 127003221.
