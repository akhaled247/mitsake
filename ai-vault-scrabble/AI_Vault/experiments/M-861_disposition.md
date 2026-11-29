# M861 disposition: POMCP history-tree witness passed

**Outcome:** all seven registered Tier-1 mechanism gates passed under source freeze v03. This is a finite synthetic belief-planning result only; it does not establish Scrabble transfer or competitive strength.

## Verified findings

- Four focused tests passed; the v03 runner exited 0. Combined wall time was 18.712 s under the 30 s cap. The v03 source hashes matched before execution.
- Treatment selected the exact Bayesian action in 16/16 streams for every channel: SAFE in the noisy channel, SAMPLE in the perfect channel, SAFE in the null channel.
- The deliberately leaked-hidden-state determinization control selected SAMPLE in 16/16 noisy streams, despite exact Bayesian value favoring SAFE. This is the intended strategy-fusion witness.
- Independent rational enumeration produced noisy values SAFE 18/25 and SAMPLE 7/10; perfect values 18/25 and 9/10; null values 18/25 and 7/30. Treatment channel probabilities agreed within the preregistered floating representation tolerance. Treatment tree contained observation keys only and no hidden-state keys.
- v01 stopped before runner on a float/rational assertion. v02 tests passed but runner stopped before any trajectories on an unbound variable. Both were preserved. The registered seed label 8610001 and attempted block 8611001-8611016 were retired; the successful v03 block was fresh 8612001-8612016. No efficacy gate or budget was changed.

## Anomaly and interpretation

In the noisy condition the treatment chose the right root action in every stream, but its mean SAMPLE estimate was 0.65136 versus exact value 0.70000; root SAMPLE visits ranged 768-4,770 of 20,000. Null-channel SAMPLE visits were 48-95 as SAFE dominated. This is evidence of root allocation/value-estimation bias from changing child policies, not a failed registered action-selection gate. It warns that a correct action on this fixture does not validate value calibration or close-decision behavior.

POMCP's sampled observation tree is a plausible response to the infeasibility of exhaustive hidden-world recursion, but this witness omits the actual Scrabble transition model, rack legality, refill, opponent strategy, and long-horizon search. Keep `m861_pomcp.py` isolated. No port, product change, strength claim, promotion, or default change is authorized. The champion remains `champion-guarded-legacy-depth1`; M794 remains the latest valid competitive screen.

## Continuation

Next investigate the observed root under-exploration through a three-family slate. Compare (1) compute allocation with a protected root-evaluation budget and independent continuation-policy refresh, (2) belief-planning alternatives that maintain stratified posterior particles at each observation history, and (3) an evaluation-only cross-fitted value estimate. Any treatment must use fresh synthetic streams, a new exact oracle or proof of equivalence, matched trajectory cost, and a preregistered action/value calibration gate. Do not tune or replay M861 streams.

Artifacts: results `.md/.json`, source freezes v01/v02/v03, amendments 01/02, and all captured stdout/stderr and execution metadata under `children/M-861/`.
