# VALUE-102 post-reply conversion probability: preregistration

**Tree node:** VALUE-102 (parent A102), exclusive experiment-tree queue.
**Stage:** H development screen under protocol P / ROOT. Fresh local
nonofficial seeds; default-off public-only; no official blocks, promotion,
default change, or transfer claim. Frozen before VALUE-102 training or
holdout labels are generated. Prior closed routes unchanged.

## Mechanism (frozen)

Opt-in `SearchAgent(value_conversion_probability=True)` (default `False`);
CLI `--search-value-conversion-probability`; panel runner
`docs/research/tools/early_rack_board_panel_dev.py --value-conversion`.

Strict champion depth-1 court; exclusive of other value/late-game overrides;
active only at `bag_count >= 20` and `opponent_rack_size > 0`, after the native
guarded base choice. Hold the frozen top-six `equity` support fixed.

At a root:

1. Take the native top-six legal plays `moves[0..k]` in frozen static-equity
   order. Reapply the original score-sacrifice guard after selection: if the
   selected play has raw score below `moves[0].score`, select `moves[0]`.
2. Sample **12 common coherent public worlds** without replacement from the
   pre-choice public `view.unseen` via `make_public_world(view, seed)` (fresh
   world-seed band below). Common worlds are shared across all candidates.
3. For each candidate play and each common world: apply the candidate to the
   public world (the engine draws the unknown refill from that world's bag),
   then apply a max-score opponent reply from the world's simulated opponent
   rack (`native_best_play`; deterministic exchange/pass fallback only when no
   legal play). Never use the actual next rack, real opponent rack, or real
   ordered bag.
4. From the resulting **public post-reply state** (actor's simulated refilled
   rack, public board, public scores, unseen tiles, public move history),
   compute the frozen feature vector and predict a joint 3-class probability
   `(p_loss, p_tie, p_win)` from the frozen multinomial-logistic conversion
   model. Candidate action value is the mean over the 12 replies of
   `p_win + 0.5 * p_tie`. Select the maximum value (ties keep earlier support
   order), then apply the original score guard. Fallback on deadline,
   exception, or non-play is the native guarded base move.

## Joint outcome model and features (frozen)

A single 3-class multinomial-logistic model is fitted by L2-regularized
maximum likelihood on public post-reply states labelled by the actor's final
public game outcome (`loss=0`, `tie=1`, `win=2`). The same parameters are not
re-tuned after holdout. Both seats of each game contribute actor-perspective
rows.

- **Baseline subset (`margin+bag alone`):**
  `margin/50`, `sqrt(tiles_unseen)/10`, `(margin/50)*(sqrt(tiles_unseen)/10)`,
  where `margin = actor_score - opponent_score`, and
  `tiles_unseen = bag_count + opponent_rack_size`.
- **Candidate additive public-state signal (13 features):** all baseline
  features plus `leave_value(actor_rack)/20` (KLV2 full-rack leave value),
  `max_play_score(actor_rack, public board)/50` (actor's immediate best legal
  play), `board_tile_count/100`, `blank_count`, `s_count`, `vowels/7`,
  `duplicates/2`, `last_reply_score/50`, `last_own_score/50`,
  `rack_points/50`.
- All inputs are public board/scores/history plus the acting seat's own rack;
  no true opponent rack, future bag, future feature, or privileged label.
- L2 penalty `0.5 * (1/N) * sum(nonbias_weights^2)`; 3x(feature+1) weights;
  fixed L-BFGS-B from zero, no hyperparameter search. Boundary `tiles_unseen`
  is floored at 1 only for the sqrt feature if a terminal state has zero
  unseen tiles.
- **Named signal / primary ablation:** the conversion probability model using
  the candidate features, versus the same 3-class model fitted on the
  margin+bag subset. Secondary policy ablation: same 12 common worlds and
  same candidate feature extraction, but rank actions by mean post-reply
  margin without the conversion probability.

## Training development data (randomized guarded alternatives)

Fresh local game seeds `9110000001-9110000400`; use the first 320 completed
training games (skip only invalid/over-before-prefix seeds, never reuse).
At each actor turn with `bag_count >= 20`, take frozen `native_rank_search_candidates
(view, 6, "equity")`; legal guarded alternatives are those plays with raw
`score >= moves[0].score`. When at least two exist, choose uniformly among
them; otherwise take `moves[0]`. Every randomized decision logs its chosen
action, guarded alternative count, eligible support count, and propensity
`1/k` in the training evidence. Below bag 20 or when fewer than two guarded
alternatives exist, play `static_equity_continuation` (frozen deterministic
static-equity policy). Record every start-of-turn post-reply state with
`history >= 2` plies and `bag_count >= 8` from both actor perspectives, then
label with final public game outcome. Training rows are clustered by game seed.
No timeouts are dropped; any failed/invalid game is reported.

## Held-out Brier test (fresh disjoint states)

Generate **120 fresh deterministic static-equity games** from seeds
`9110100001-9110100120` (frozen control policy). Record every start-of-turn
post-reply state with `history >= 2` and `bag_count >= 8` from each actor
perspective; label with final public outcome. Score candidate and margin+bag
baseline identically on these untouched states. Metrics: per-game 3-class
Brier `sum_c (p_c - y_c)^2` averaged over states in each game, equal cluster
weighting across game seeds; report overall means, relative reduction,
paired game-cluster bootstrap 95% CI (20,000 resamples, seed `9110600001`),
log loss, and margin-strata Brier (`|margin| <= 50`, `50 < |margin| <= 100`,
`|margin| > 100`). Predeclared Brier gate: **candidate reduces 3-class Brier
by at least 2% relative to margin+bag baseline**, with lower 95% CI of the
paired relative-reduction bootstrap > 0.

## Held-out within-root ranking screen (disjoint selection/evaluation worlds)

Fresh roots from game seeds `9110200001-9110200160` (first 80 valid roots,
static-equity prefixes cycling plies `(3,5,7,9,11,13)`, require `bag_count >= 20`, opponent
rack > 0, at least two top-six guard-compliant plays). Native frozen control
is the champion `SearchAgent` (`candidates=6, trials=4, depth=1,
exact_endgame=True, max_score reply, legacy utility, reject score sacrifice,
5 s deadline + 250 ms reserve, cooperative movegen`), agent seeds
`9110500001-9110500080`.

Selection worlds use seeds `9110300001-9110300960` (12 per root, disjoint from
evaluation worlds); evaluation worlds use `9110400001-9110401280` (16 per
root) and are used only for terminal labels. For every root evaluate all six
support actions on the 16 common evaluation worlds by applying the action to
each coherent public world and playing to settlement with the frozen
static-equity continuation policy; no selection world is reused for labels.
Compute per-root terminal MP (`win=1, tie=0.5, loss=0`) and spread for each
policy: candidate conversion, margin+bag baseline conversion on the same
selection worlds, secondary mean-post-reply-margin ablation, and native
champion. Predeclared within-root gate: (a) candidate evaluation MP exceeds
both margin+bag baseline and native control in mean, and (b) paired
root-cluster bootstrap 95% CI lower bound for candidate minus margin+bag
baseline evaluation MP is > 0. Report paired deltas vs native and ablation,
top-choice regret (best supported action mean MP minus selected action mean
MP), ranking accuracy over action pairs, switches, guard overrides, and
timing.

## Matched-clock local development panel (only if both held-out gates pass)

Fresh collision-checked local nonofficial panel seeds
`9110700001-9110700080` (80 swapped-seat clusters; 160 games per arm, 320
total) vs pinned `macondo-zig-auto` v1.0.8 + NWL23 (`macondo-tf` SIU, 5,000 ms
movetime; `macondo-zig-v1.0.8+NWL23`). Matched hard 5,000 ms decision cap and
SIU movetime both arms, identical 250 ms preventive reserve (`--reserve-ms
250`), cooperative movegen, warmup, preserved racks, 2 panel worker tasks,
SIU threads 4, ONNX threads 1. Fixed batches; all clusters retained. Panel
gates: all clusters valid; paired delta MP >= +0.02; paired 95% cluster
bootstrap CI lower > 0; mean spread delta >= 0; candidate differs from native
on >= 5% of eligible bag>=20 decisions and >= 10% of candidate games; clean
clocks (max decision overrun <= 1 ms); parity/tests. Any failure closes
VALUE-102 without retuning. No official blocks, promotion, strength claim, or
default change. Transfer F is a separate fresh local block only after a
passed H and frozen primary contrast; not authorized here automatically.

## Fresh seed bands and collision check

`9110000001-9110000400` training games; `9110100001-9110100120` holdout
Brier games; `9110200001-9110200160` ranking roots; `9110300001-9110300960`
selection worlds; `9110400001-9110401280` evaluation worlds;
`9110500001-9110500080` native agent seeds; `9110600001` bootstrap seed;
`9110700001-9110700080` panel seeds. Exact numeric-boundary scan of
`9110[0-7][0-9]{5}` across `docs`, `mitsake`, `ai-vault-scrabble`,
`observability` is required to be zero before execution.
