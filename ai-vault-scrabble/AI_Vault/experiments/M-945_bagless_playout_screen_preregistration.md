# M945 preregistration: bagless root playout correction screen

## Question

Does the M936 exact terminal value for a root outplay with an empty bag change
Mitsake's results or total thinking time against the pinned Macondo SIMMING
opponent under the established 12-candidate, eight-trial depth-two budget?

This is a 20-pair exploratory screen. It cannot promote a champion or change
defaults. A passing screen permits only a separately preregistered confirmation
with fresh seeds.

## Frozen arms

- **Control (`pre_m936`)**: native extension from the M935 M934-corrected
  treatment build, which predates the M936 bagless root terminal branch;
  SHA-256 `51da85e6f92cd3ada77a3066caac47addfd4fe13a0e5ed5530512c4537177894`.
- **Treatment (`bagless_terminal_corrected`)**: release extension with the
  M936 terminal branch; SHA-256
  `c6cb0d391351a17ef9dd08969ee9c45cfd0b32d267bf4482fce6cfa9deb97895`.
- Same Python engine, panel, Macondo v0.13.9 SIMMING binary, NWL23 word list
  and KLV assets, WESPA settings, seed/state, and compute budget in each pair.
- Mitsake: 12 candidates, eight serial depth-two trials per candidate, 6,000
  ms depth-two decision cap, one native worker. Macondo: four workers and the
  same pinned helper in both arms.
- Alternate arm order by seed. Freeze and pass source/binary preflight before
  invoking any seed.

## Seeds and execution safeguards

Reserve **20298051–20298070**, exactly 20 paired one-game clusters. They are
fresh official game seeds after M935's retired block. No retries or
replacements. Stop at the first runtime, integrity, or matched-state failure;
retire all uninvoked seeds. Do not inspect any spread, winner, score, or per-arm
outcome until all 20 pairs pass integrity. Hard cap: 7,200 seconds per arm,
14,400 seconds total.

Integrity requires each panel, rack, seed, candidate list, rollout depth,
trial count, rules, lexicon, and helper call to match its frozen expectations;
both arms in each pair must begin with the same public state, acting rack, and
ordered root IDs; no truncation, decision-cap fallback, or timeout is allowed.

## Outcomes and uncertainty

Primary strength outcome: treatment minus control game spread, paired by seed.
Report the mean and two-sided 95% paired t interval. Primary efficiency outcome:
geometric mean of total Mitsake thinking-wall ratio, with the two-sided 95% log
t interval and one-sided 95% upper bound. Also report score rate, per-arm
absolute spread, decision latency, actual search work, and Macondo helper CPU
and wall time.

The registered screen gate passes only if all conditions hold: paired spread
point estimate ≥0, its 95% lower bound >−35 points/game, treatment mean spread
>−40, treatment score rate ≥0.20, and one-sided 95% upper thinking-time ratio
≤1.05. This is a screening gate only; failure means no confirmation or
promotion. Passing means consider an independent seat-swapped confirmation.

No tuning, interim outcome peeks, pooling with M935, or champion promotion.
The M937 prevalence audit informed this screen's scope but contributes no game
outcomes or candidate values.


## Resume and interruption handling

The runner records an integrity-only row and fsyncs it after each complete matched pair. After an executor disconnect, it may resume only from a clean prefix of complete `INTEGRITY_PASS` pairs and only if no partial cluster directory exists. Any partial cluster retires the entire block; no arm or seed is retried or replaced. The global 14,400 second wall cap is measured from the original UTC start across resumes. Outcome analysis remains forbidden until all twenty pairs pass.
