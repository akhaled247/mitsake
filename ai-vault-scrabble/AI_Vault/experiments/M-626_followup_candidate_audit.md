# M626 follow-up candidate audit

**Purpose:** correct the first M626 post-disposition slate selection before any M627 preregistration or implementation. This audit was triggered by checking the selected mechanism against older source audits and experiments.

## Candidate withdrawn: current-path strategy fusion

The first M626 slate proposed an exact legal information-set fixture to test whether the current depth-2 root evaluation fuses hidden-rack-specific future actions. That framing is not supported by the repository evidence:

- M618's source-level audit found that the standard depth-2 search holds each root move fixed across sampled opponent racks. The opponent reply can depend on its sampled rack, and the root can respond to the observed reply; those are legal information sets. The audited path does not select a different root action per hidden rack.
- M520, M521, and M522 tested reduced and diverse exact information-set root-action fixtures. M520 found no root-action reversal; M521/M522 failed their sensitivity gates with zero observed reversals. Do not repeat these tests unchanged.
- Cowling, Powley, and Whitehouse, [Information Set Monte Carlo Tree Search (2012)](https://doi.org/10.1109/TCIAIG.2012.2200894), explain strategy fusion as a determinization error in which distinct states in one information set are assigned distinct decisions. Their ISMCTS variants share statistics at information-set nodes. This is relevant to a *new deeper search architecture* only; it does not establish a defect in Mitsake's current fixed-root depth-2 path. No code is copied.

The original M627 framing is therefore withdrawn before preregistration. A future deeper information-set search may be explored as a new architecture, but it must define the new decision horizon and compare it with a valid information-set policy. It must not be presented as repairing a current depth-2 bug.

## Candidate withdrawn: generic common-random-number variance reduction

The first slate repair considered common random numbers (CRN) as a possible fresh compute mechanism. It is not fresh enough to route:

- Glasserman and Yao, [Some Guidelines and Guarantees for Common Random Numbers (1992)](https://doi.org/10.1287/mnsc.38.6.884), give the paired-difference variance identity `Var(X-Y)=Var(X)+Var(Y)-2Cov(X,Y)` and show that CRN is not automatically beneficial; the induced covariance matters.
- Existing Mitsake records already tested isolated CRN (EX-016), common posterior worlds (M479-M481), and shared complete worlds (EX-220). They found no supported positive strength result, a failed regret gate, or a crushed comparison. `pair_trial_samples` is also an existing opt-in mechanism. Do not relabel or repeat generic CRN as a new experiment.

## Routing consequence

The first slate remains archived as historical evidence, with this correction superseding its M627 selection. M627 is not yet preregistered. The next selection must use a new three-family slate after auditing remaining candidate lineages, and must avoid:

- current-path strategy-fusion claims already contradicted by M618;
- root-action reversal fixtures already insensitive in M520-M522;
- generic CRN/pairing already tested in EX-016, M479-M481, and EX-220;
- unchanged empirical W/D/L objective panels already evaluated in M616, M623, M626, and older EX-275/EX-276 work.

No held-out data were opened and no M626 outcomes were used to tune an algorithm in this audit.
