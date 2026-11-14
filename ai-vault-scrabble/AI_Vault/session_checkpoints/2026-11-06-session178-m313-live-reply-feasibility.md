# Session 178 — M-313 live reply-choice feasibility (2026-11-06)

## Disposition

The M-313 feasibility audit passed its registered thresholds: 218 validated live replies across 20 games, eight legal public-consistent rack hypotheses per reply, and 77.81% actual-move inclusion in Mitsake's top-12 set across sampled worlds. This is model-data feasibility only. No opponent policy was fitted and no strength panel ran.

## Findings

- 238 actual replies followed Mitsake moves; 218 were evaluated, four non-play actions were excluded, and 16 terminal replies lacked a subsequent Mitsake rack observation.
- 1,744/1,744 public rack hypotheses supported the observed play as a legal move with matching raw score.
- Actual move top-12 coverage: 1,357/1,744 worlds (77.81%). Bag-stratum coverage: 61+ .791; 31-60 .813; 15-30 .797; 0-14 .717.
- Average actual rank among top-12 hits, averaged within game: 3.16. This is not a Macondo policy match rate; racks were conditioned on the played tiles and Mitsake's ranker is not Macondo's.

## Artifacts and continuation

- Frozen design: `experiments/M-313_live_reply_choice_feasibility_preregistration.md`.
- Results: `experiments/M-313_live_reply_choice_audit_results.md`.
- Output: `experiments/M-313_live_reply_choice_audit_20266169.json`.
- Reproduction: `mitsake/scripts/m313_live_reply_choice_audit.py`.
- Next: M-314 leave-one-game-out calibration of a softmax static-equity reply-choice likelihood under latent public rack uncertainty. Correct the conditional rack proposal by its exact hypergeometric mass. No strength claim; any strength intervention requires separate preregistration and fresh seeds.
