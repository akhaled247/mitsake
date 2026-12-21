# M1154 preregistration: immediate post-play rack bingo opportunity in root choice

Registered before M1154 fixture selection and outcome evaluation. Development proxy only.

## Motivation and distinct question

M1153 found a -3.91pp expected post-play bingo-opportunity gap conditional on recorded actions, while Mitsake's overall realized-minus-expected refill residual was compatible with zero. This points toward action/state opportunity rather than general refill luck, but does not isolate move choice. M1152 tested bingo availability only after an opponent reply and failed; M1154 tests the immediate post-root board before opponent response, a distinct, cheaper signal. A batched native detector was first parity checked on 384 sampled rack-board pairs (zero mismatches; 3.87x versus full Python move generation), see `M1154_batched_bingo_predicate_smoke.md`.

## Cohort and information boundary

Use 12 legal M1126 depth-2 Mitsake decision views from the **seat-swapped game1 traces**, distinct clusters (six early bag>=45, six middle bag20-44). This is a fresh position cohort; M1152 used game0 traces. Select earliest qualifying public view per cluster/phase in ascending cluster order, then enforce distinct clusters. Require a seven-tile rack, bag>=20, six legal KLV-equity roots, public inventory conservation, and legal recorded action. Freeze view/action/root hashes before sampling. Game outcomes and private opponent racks are excluded from selection and root choice.

## Matched-world comparison

Per view, use 16 discovery and 32 held-out worlds. Each world samples opponent rack uniformly from public unseen tiles and then the refill from the remaining shuffled bag. The control selects the root with highest mean corrected two-ply utility (root score - opponent max-score reply + own best counter-score + retained KLV2 leave). The candidate restricts to roots within 2.0 points of the control's discovery utility, then chooses highest immediate post-root board bingo availability after refill, before opponent reply (ties favor control, then utility, then static-equity order). Native batch computation shares exact bingo-pattern generation per root board. Held-out worlds compare selected root utility and immediate bingo availability on common worlds.

## Advance gates

All must pass to justify an opt-in implementation screen: >=3/12 changed actions; held-out utility >=+1.0 with two-level bootstrap 95% lower bound >0; immediate bingo availability delta >=+0.05 with lower bound >0; neither phase's mean utility below -1.0; p90 candidate/control discovery work ratio <=1.50. Bootstrap resamples views then worlds, 10,000 replicates, seed 1154. Failed gates mean no production policy change and no retuning this cohort. Proxy pass is not a strength claim.

## Integrity

Complete legal action/root/tile-inventory preflight before generating evaluation worlds. Check common world partitions, seven-tile refills, legal opponent/counter replies, and tile conservation. Record elapsed selection work, all per-world utility/bingo outcomes, and local source/lexicon hashes. No games, official seeds, external services, or champion changes.
