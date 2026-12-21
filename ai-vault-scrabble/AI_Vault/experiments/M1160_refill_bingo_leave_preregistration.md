# M1160 preregistration: public-refill bingo value of root leaves

**Route:** seedless frozen-position diagnostic; no games or champion decisions.

## Question

M1159 found that Mitsake selected 159/161 immediately available bingos, while loss games had fewer bingo-capable early and middle racks than wins. Test whether ranking a small legal root set by `move score + KLV2 leave + 50 × public-refill bingo probability` selects actions with better held-out value than Mitsake's recorded depth-2 action. This is a one-step rack-retention proxy, not a strength estimate.

## Frozen cohort

Select six early (`bag >= 45`) and six middle (`20 <= bag < 45`) public Mitsake play decisions from M1126 `game0` traces, scanning clusters 13–40 in ascending order and accepting at most one view per cluster. Require a legal recorded action, a seven-tile rack, at least six legal roots ranked by existing KLV2 equity, and conserved public inventory. Selection is outcome blind. Persist public view/action/root identities and hashes before sampling refill worlds.

## Arms and worlds

Control is the recorded depth-2 action. The challenger set is the six roots ranked by existing KLV2 equity plus the recorded action when absent. For each action, compute the frozen proxy value on each sampled refill world: immediate score + KLV2 leave + 50 points if the post-play board and refilled rack admit any legal seven-tile play. Draw replacement tiles uniformly without replacement from the public unseen multiset, using the action's refill count; all root actions share each world's shuffled tile order. Exact bingo legality uses the existing batched native predicate and is checked against full move generation on disjoint smoke cases.

Use 48 deterministic public worlds per position. The first 16 select the challenger action by mean proxy value. The remaining 32 estimate challenger-minus-control proxy value on common worlds. Do not change the 50-point bingo weight, candidate pool, positions, or gates after results.

## Advance screen

Advance only to a distinct implementation design if the challenger changes at least 3/12 actions, held-out mean proxy delta is at least +1.0 point, hierarchical view-then-world cluster bootstrap 95% CI lower bound is above zero, and neither early nor middle mean is below zero. This screen cannot authorize a production change, match, strength claim, or champion promotion. Report actual action changes, score/KLV components, bingo-rate deltas, and runtime even if a gate fails.

## Integrity

Validate recorded and candidate action legality, rack transition, public inventory, refill bounds, and bingo predicate parity before interpreting results. Discovery and held-out world IDs must be disjoint. No official or match seeds are involved. If preflight, parity, or integrity fails, close with no inference and preserve artifacts.
