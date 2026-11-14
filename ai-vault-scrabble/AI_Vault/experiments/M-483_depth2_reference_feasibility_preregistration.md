# M483 preregistration: full-depth-2 reference feasibility

## Question

M482 measured posterior leverage with a one-reply max-score proxy, while production Mitsake selects through Rust depth-2 rollouts. Can the native fixed-rack depth-2 diagnostic provide a practical, candidate-complete reference on one archived public state, so later research can test posterior sensitivity under the actual search model?

## Hypothesis and mechanism

H483-F: `native_diagnostic_depth2_trial_value` can evaluate all 12 frozen root candidates on 32 posterior and 32 public-uniform opponent rack worlds, with common refill RNG per world/root comparison, in at most 300 seconds. If so, a larger preregistered held-out-state experiment can measure candidate regret under the production depth-2 transition and test whether M482's one-reply proxy was misleading. This is a feasibility hypothesis only, not that posterior search improves play.

## Frozen state and procedure

- Use only the first posterior-updated state in M482 attempt 2 (seed 20268178, game 0, `state_index=2`, turn 14). It is development data and may not be treated as fresh confirmation.
- Verify against the M310 audit; regenerate the same top-12 `equity_score_union` candidate slate and require stable IDs to match the archived attempt-2 row.
- Rebuild its 64-particle tau-3 normalized posterior from public transitions; make 32 posterior-weighted and 32 public-uniform opponent rack worlds using existing domain-separated RNG streams.
- Evaluate every one of the 12 roots on each rack via the Rust native fixed-world depth-2 evaluator using `transition="legacy"`, matching the production transition. For each rack index, use the same refill RNG seed across every root and both belief arms (common random numbers). Do not use Macondo hidden racks.
- Hard wall cap 300 seconds. Stop at cap, preserve partial output, and classify infeasible. Do not substitute another state, rack count, evaluator, or cap.
- Correctness/feasibility gates: all 768 trial calls return finite values; both belief arms cover all 12 roots on all 32 worlds; legal candidate IDs match the frozen source; runtime <=300 seconds. No test suite or production code is changed.

## Falsifiers and interpretation

If any candidate/world is missing, any value is non-finite, candidate identity mismatches, or the cap is exceeded, H483-F fails. A pass permits only preregistration of a fresh-state full-depth-2 decision-value study. It does not establish posterior value, playing strength, generalization, or promotion eligibility. No defaults/champion/EX-182 changes.

## Reproduction

Run from repository root with `SCRABBLE_ENGINE=rust`:

```powershell
$env:SCRABBLE_ENGINE='rust'
.\mitsake\.venv\Scripts\python.exe .\mitsake\scripts\m483_depth2_reference_feasibility.py --output .\ai-vault-scrabble\AI_Vault\experiments\M-483_depth2_reference_feasibility.json
```
