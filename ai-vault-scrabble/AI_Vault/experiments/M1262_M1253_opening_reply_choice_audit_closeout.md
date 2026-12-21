# M1262 closeout: corrected paired opening/reply audit

## Result

Across the 40 frozen M1253 same-deal pairs, the corrected pool contained 6-12 distinct roots (six equity-ranked plus six score-ranked at most). Every one of the 80 played actions appeared in its candidate pool.

Held-out alternative-minus-played depth-2 reference value was -0.17 points for opening positions (paired cluster/world bootstrap 95% CI [-1.96, +1.55]) and -0.52 for reply positions ([-2.58, +1.49]). The reply-minus-opening contrast was -0.35 ([-2.70, +2.10]). All intervals cross zero; there is no evidence that the first reply loses more root-choice value than the opening move.

The M1253 win counts remain 22/40 when SearchAgent started and 13/40 when it replied. As a descriptive trajectory check, the paired start-minus-reply spread difference was +28.40 immediately after SearchAgent's first action and +28.525 at game end; final-minus-first-action change was +0.125 (paired bootstrap 95% CI [-47.875, +46.125]). The role spread difference was already present after the first move; uncertainty is wide and this does not identify a causal first-move effect.

## Limits

This is retrospective mechanism evidence on one 40-cluster panel. The same-deal pairing and held-out reference improve comparability, but legacy depth-2 value is not game outcome, the reference intervals are broad, and the role hypothesis was prompted by observed M1253 seat outcomes. No strength or adoption inference follows.

## Reproducibility

- Preregistration: `M1262_M1253_opening_reply_choice_audit_preregistration.md`
- Frozen positions and fingerprint evidence: `M1261_M1253_opening_reply_sample_freeze.json`
- Corrected result: `M1262_M1253_opening_reply_choice_audit.json`
- Runner: `../../../mitsake/scripts/m1261_m1253_opening_reply_choice_audit.py --corrected`
- Runtime: 424.40 s wall / 417.20 s process CPU
- No games or official seeds were used; reference and bootstrap seeds are fresh relative to invalid M1261.
