# EX-030 — Reduced trial and candidate budgets on the same positions

Status: **preregistered** before any EX-030 measurement.

Option A from the session-28 ranking. This is not EX-027 and not HY-028. No match. No new seed. Changing the trial count or the candidate count is a new comparison, so those restrictions are named here and are not described as the champion.

## Hypothesis

**HY-031.** The EX-026 sampling signal still appears when each candidate is scored on only the first two of its four recorded trials, with the root list still six candidates wide.

## Primary budget

Trials **0 and 1** only. Candidates **6**.

- Independent mean: arithmetic mean of that candidate's recorded utilities on trials 0 and 1.
- Shared mean: all six candidates scored on the equity-best candidate's racks for trials 0 and 1. No other racks.

Winner: `champion_selected_index` (strict `>`, earlier index wins).

## Primary gates

Same bars EX-026 used for a sampling mechanism. Let notation-change rate be the fraction of rollout decisions whose shared winner notation differs from the independent winner notation. Let the override gap be the absolute difference of the two override rates (winner index ≠ 0).

- **SIGNAL** if notation-change rate ≥ 0.20 or override gap ≥ 0.10.
- **NO_SIGNAL** if both miss.

The experiment label follows this primary budget.

## Secondary budget

First **3** candidates in equity order. All **4** trials. Same two gates, reported separately. A secondary SIGNAL does not flip a primary NO_SIGNAL. Cutting the list can remove moves the six-candidate search would have played. That is why it is not primary.

## Validity

- Same EX-021 exactness, 109 rollout rows, 6×4 traces, equity rescore check, floor check, lexicon 168551, champion defaults, and 1200 s wall as EX-029.
- Two-trial shared mean of the equity candidate matches the mean of its recorded trial-0 and trial-1 utilities within 1e-6.
- The four-trial winner-notation checksum of 60 is EX-029's validity check. If that fails, this file's label is **INVALID** too.
- No overwrite. No 40-pair match. Seed 20261310 is not used.

## Non-goals

Promoting trials=2 or candidates=3. A strength claim. Refitting 0.20 or 0.10 after seeing the rates.
