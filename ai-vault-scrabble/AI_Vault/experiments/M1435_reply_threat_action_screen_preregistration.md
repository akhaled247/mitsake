# M1435 preregistration — reply-threat action screen

## Hypothesis

The M1433/M1434 validated estimate of a >=50-point opponent reply can rank legal, non-static-equity-regressing plays and lower threat on independent public rack samples.

## Procedure

- Development source: M1372 Search public turns only; no final spread, W/D/L, opponent rack, game outcome, or actor fingerprint is read.
- Phase: bag count 1–14. Select every eighth eligible Search play in file order.
- Candidate set: native legal plays in the static-equity top eight plus the logged production play if absent; retain only actions with static equity >= production action, including production itself.
- For each root, sample 32 opponent racks without replacement from public unseen tiles; use the same deterministic rack assignments for all candidates. Native NWL23 maximum reply score >=50 is the target.
- Choose the nonregressing candidate with the lowest estimated threat probability on the first 16 worlds; ties preserve static-equity ranking. If it does not strictly beat production on training worlds, retain production.
- Evaluate the frozen choice on the remaining 16 worlds. Primary: paired heldout threat-probability delta (candidate minus production); secondary: mean maximum reply-score delta and static-equity delta. Bootstrap by pairing key, 20,000 draws, seed 14350001.

## Advancement gate

Advance to a fresh serious-opponent test only if at least 6/116 actions change, mean heldout threat delta is <=−0.03, and its 95% pairing-cluster bootstrap upper bound is below zero. No criterion may change after results. Passing is proxy evidence only; no strength inference or champion change.
