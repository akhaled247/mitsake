# M1316 constrained-score rollout selector closeout

**Disposition: REJECT / NO STRENGTH PANEL.** The candidate kept static rank one's score floor and the current six-root, four-trial work. When the raw rollout winner violated that floor, it selected the highest rollout estimate among the already-sampled roots meeting the floor. The policy was opt-in only.

## Activation and held-out decision value

The activation screen replayed the 217 exact public states shared by audited M1315 arms. Ten exact-endgame states (bag count at most six) were excluded because that route bypasses the depth-one rollout selector. On the remaining 207 states, the constrained policy changed 17 actions (**8.21%**); all 207 selected actions met or exceeded static rank one's immediate score.

For the 17 changed actions, an independent 256-rack common-sample holdout evaluated candidate and current actions with the same public one-ply utility (score minus sampled maximum opponent reply plus leave value). Candidate-minus-current mean was **-1.824** on changed states. Averaged across all 207 eligible states, including unchanged decisions as zero, the delta was **-0.150**; the 32-cluster bootstrap 95% CI was **[-0.419,-0.017]** (20,000 resamples, seed 13161001). Of the 17 changed states, 13 favored the current action, two tied, and two favored the candidate. This falsifies the proposed selector under the held-out one-ply value measure. It does not estimate terminal W/D or establish external strength.

Focused Python tests passed **9/9** and Rust selector tests **5/5**. The candidate release extension built successfully. No default changed and no official seeds were reserved or invoked. The Rust build needed the local Python 3.15 directory on `PATH` for the Windows test executable to locate `python315.dll`; no source change was needed for that environment issue.

## Evidence and provenance

- `M1316_constrained_score_guard_activation_diagnostic.json` — action activation and score-floor checks.
- `M1316_constrained_score_guard_value_diagnostic.json` — independent common-rack held-out values and per-state rows.
- `M1316_constrained_score_guard_activation.py` — deterministic analysis script; input is the audited M1315 public turn records, using only `public_view_before` in the diagnostic.
- `M1316_constrained_score_guard_choice_test.py` — focused Python tests.
- `M1316_constrained_score_guard_candidate.patch` — candidate native/Python implementation diff.
- Candidate base commit `dadd72f4`; built extension SHA-256 `e577817b0ad18efecdbAAF9dc566b032c71497a98f9b7d5ca8d7b020ccc1debc` (hex case-insensitive).

No fresh Macondo panel is justified by this negative development result. The rollout remains opt-in research behavior only and the candidate source is rejected.
