# Per-candidate bag-empty exact WDL certification: local development probe

**Stage:** exploration / mechanism development. Fresh local diagnostic roots
only; no official seeds; no default change; no strength claim.

## Mechanism

A stronger bag-empty exact/WDL-oriented candidate evaluator, distinct from
terminal-rollout planning:

- At fresh close-margin bag-empty states (`bag_count=0`, total rack tiles
  7–10, `|margin|<=30`), generate the top-6 equity candidates.
- For each candidate, apply it to the public state and call the compact native
  bounded W/D/L outcome prover (`native_prove_endgame_outcome_bounded`) with a
  180 ms per-candidate slice, 10-tile cap.
- Select a candidate only if it has a proven WDL category better than the
  champion candidate's proven category; otherwise keep the champion action.
- Evaluate selected vs champion actions on a fresh paired exact reference:
  900 ms bounded W/D/L proof per action (terminal states scored directly), plus
  the deterministic static-equity terminal spread proxy for context.

## Fresh local result (`seed_start=953000000`, 64 roots)

- `64` eligible close-margin bag-empty roots (root collection `241 s` scanned
  fresh local seeds; no outcome selection).
- Reference WDL resolved on `63/64` roots; candidate proofs completed
  `301/384` attempts.
- Changed `10/64` actions.
- **Reference WDL delta vs champion:** `+0.01587`, 95% CI
  `[-0.14286, +0.17460]`; 4 positive, 3 negative, 3 zero/equal on the resolved
  roots.
- **Static terminal spread delta:** `-0.7969`, CI `[-2.7969, +1.125]` (slightly
  negative point estimate; CI crosses zero).
- Selection wall mean `355.9 ms`, p95 `957.1 ms`, max `1,084.2 ms`; **0/64 over
  2,000 ms**.

## High-time-budget follow-up (owner time-budget update)

After the owner removed the fixed 2,000 ms development ceiling, the same
per-candidate exact WDL certification was retested with a 900 ms per-candidate
slice (nominal 5.4 s selection budget) on `32` fresh close-margin bag-empty
roots (`seed_start=958000000`, 900 ms reference):

- Reference WDL resolved on `28/32` roots; candidate proofs completed `171/192`
  attempts; changed `3/32` actions.
- Reference WDL delta `+0.14286`, CI `[0.0, +0.35714]` (2 positive, 0 negative;
  one change unresolved in the reference).
- Static spread delta `+0.875`, CI `[0.0, +2.125]`.
- Selection wall mean `1,241.7 ms`, p95 `4,353.3 ms`, max `5,420.5 ms`;
  `7/32` decisions exceeded the historical 2,000 ms threshold (allowed under
  the updated development policy, but recorded).
- Root collection took `133 s` for 32 eligible close-margin roots.

The point estimate is positive but action activation is very low (`3/32`) and
both intervals touch zero; this remains insufficient for external panel work.
Evidence: `BAG0_EXACT_WDL_HIGHBUDGET_32_2026-12-27.json`.

## Disposition

The original 180 ms local paired proxy did not show a positive WDL interval or
spread gain; the high-budget follow-up is directionally positive on only three
changed actions with intervals touching zero and multi-second tail cost. Do not
advance this per-candidate exact WDL certification variant to a Macondo panel;
keep the existing compact exact solver and anytime options opt-in and
unchanged.

## Artifacts

- `BAG0_EXACT_WDL_CANDIDATES_64_2026-12-27.json`
- `docs/research/tools/bag0_exact_wdl_candidates_probe.py`
- `TERMINAL_ROLLOUT_FAMILY_CLOSURE_2026-12-27.md`
- `ADVERSARIAL_RESPONSE_PLANNING_REPLICATION_60_2026-12-27.md`
