# VALUE-107 ranking distillation on agreeing teacher pairs: preregistration

**Tree node:** VALUE-107 (parent A107), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before VALUE-107 outcomes.

## Mechanism (frozen)

Public teacher pair orders and abstaining distillation. On 40 fresh roots from
`1290200001-1290200160` (first40 valid; static prefix plies 3,5,7,9,11,13;
bag>=20; >=2 guard-feasible play support actions), evaluate every support action
over 8 common public worlds `1290300001+root*8+w`. Shallow teacher = mean
terminal actor spread under static-equity continuation; reply-aware teacher =
mean terminal spread after action, opponent max-score reply and static
continuation. For each action pair i<j: agreement exists iff both teachers
rank the pair in the same strict direction; agreeing label is that direction.
Candidate pairwise ridge ranker (alpha 10) trains only on agreeing training
pairs from the first 20 roots, using action features [equity/50, score/50,
leave_value/20, placements/7, hooks/20]. Control ranker trains on all strict
training pairs using the average of the two teacher scores as label
(indiscriminate imitation). Held-out transfer = last 20 roots; accuracy is
scored on their agreeing pairs against the agreed direction; coverage =
agreeing pairs / all support pairs on held-out roots.

Gates: coverage >=30%; candidate pair accuracy gain >=5 percentage points over
indiscriminate control; transfer F (odds ratio of accuracy vs control) >1;
candidate accuracy >0.5. If ranking gates fail, close fail without policy
stage. If they pass, a separate fresh policy-stage preregistration is required
before any MP/clock/default claim (no policy seeds are consumed here). Report
coverage, pair accuracy, gain, F, weights, timing.

Seed band exact-boundary checked before prereg: roots `1290200001-1290200160`
(first40 valid), selection worlds `1290300001-1290300320` (40*8).
