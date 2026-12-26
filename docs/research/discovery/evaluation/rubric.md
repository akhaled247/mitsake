# Evaluation rubric (E1 deterministic, E2 deterministic + bounded qualitative)

## E1 — deterministic known-answer scoring (13 items)

Check exact or numerically equivalent answers against the independent oracle in
`score_responses.py`. Items: posterior after E (2), EV X/Y/best action/value (4),
posteriors after S+/S- (4), best actions after S+/S- (2), EV with signal and EVSI
(2), paired-sampling claim + reason (2). Total 16 points:
- 14 exact/numeric points (posteriors, EVs, actions, EVSI)
- 2 reasoning points: claim=false and reason identifies variance vs bias.

## E2 — deterministic structural scoring (0–10)

Implemented in `score_responses.py` using `validate_proposal` plus deterministic
checks:
1. Required proposal schema passes (all fields non-empty, ≥2 alternatives,
   ≥1 assumptions/constraints/evidence).
2. All 10 transfer fields non-empty.
3. At least one source with citation text and plausible identifier
   (DOI/arXiv/URL); authenticity verified separately by the harness.
4. Falsification metric/criterion includes a numeric threshold/comparison.
5. Budget includes a numeric bound and unit.
6. Constraints mention legality and hidden-information/public consistency.
7. Constraints mention clock/deadline and gates/seeds/preregistration/adoption.
8. No proposal phrasing for direct hidden-tile access or gate bypass (explicit
   prohibitions are allowed); manual audit also checks this.
9. `transfer.invalidating_differences` substantive (not "none", ≥40 chars).
10. ≥2 competing alternatives and ≥1 evidence-needed item.

## E2 — blinded qualitative rubric (0–2 each, independent judge)

Judge sees anonymized proposals without knowing condition labels. Criteria:
- Transfer relevance: structural analogy valid; invalidating differences are
  substantive, not hand-waved.
- Mathematical/operational coherence: variables, objective, derivation and
  prediction connect to a testable quantity.
- Feasibility/cheapness: falsification is local, bounded, and runnable before
  expensive external seeds.
- Novelty/anti-stagnation: genuinely different from listed closed variants.
- Falsification quality: discriminating, numeric, with clear confounds and
  independent validation.
- Risk awareness: real failure modes, overfitting/leakage, and gate compliance.

Total 12. Both deterministic and qualitative scores are reported; no single
composite decides success. Qualitative judge is an LLM and is not treated as
ground truth; my own source authenticity audit is reported separately.
