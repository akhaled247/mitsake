# SLATE admission census and wide-reference screen: preregistration

**Tree node:** SLATE (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H planning/diagnostic only; default-off; zero direct MP claim;
no official seeds, promotion, defaults, or strength claim. Frozen before the
SLATE census is run. Prior closed routes remain closed.

## Census design (frozen)

- Fresh local nonofficial game seeds `9120000001-9120000512` (512 games).
- **Natural policy:** frozen champion guarded Rust 6x4 depth-1 legacy-equity
  court in self-play, both seats: `SearchAgent(candidates=6, trials=4,
  rollout_depth=1, rollout_depth_ms_cap=2500, exact_endgame=True,
  exact_endgame_tile_threshold=6, candidate_pool="equity",
  reply_eval="max_score", rollout_utility="legacy",
  reject_score_sacrifice_override=True, total_decision_deadline_ms=5000,
  search_decision_deadline_reserve_ms=250, search_cooperative_movegen_deadline=
  True)`. Deterministic per-seat seeds `game_seed * 10 + seat`.
- **Preselected own turn:** independent deterministic preselection RNG seed
  `9120009001`. For each game, choose actor seat uniformly from `{0,1}` and
  choose own turn uniformly from the 1-based own-turn numbers
  `{2,3,4,5,6,7}` of that actor (i.e. second through seventh turn of the
  selected seat). Play the natural game only until that actor's selected own
  turn. If the game ends before it, record `unreached` zero opportunity. If
  reached but `bag_count < 20`, record `bag_lt20` zero opportunity. Otherwise
  record one eligible root row.
- At an eligible root:
  - `support = native_rank_search_candidates(view, 6, "equity")` (all play
    actions; if fewer than six, record actual count).
  - `floor = support[0].score` (rank-one static score floor).
  - `feasible_six = [m in support : m.score >= floor]`;
    `veto_count = len(support) - len(feasible_six)`;
    `collapsed = len(feasible_six) == 1`.
  - `legal_all = native_list_plays(view.board, view.rack, view.lexicon)`
    deduplicated by placement identity. `outside_feasible = [m in legal_all
    not in support : m.score >= floor]`; `outside_total` = legal not in
    support regardless of floor. `eligible_omission = len(outside_feasible)
    > 0`.
  - **Distinct physical successors** logs: unique resulting board placement
    signatures (row, col, physical letter, blank flag) among feasible six,
    outside feasible, and their union; distinct physical spend multisets
    (played letters with `?` for blanks) in the same groups; and unique
    placement signatures among all legal plays. No hidden rack, future bag,
    or future feature is logged.
- Log per eligible root only public/own-rack-derived counts and
  scores/hashes (no words, tile tokens, hidden racks/bags). Summary reports
  all 512 games including zero-opportunity denominators.

## Conditional wide-reference design (runs only if census trigger passes)

Census trigger (must pass before reference generation): at least **10% of all
512 natural games** (`>=52/512`) have a `collapsed` slate with an eligible
omission. Otherwise stop after census and close the route.

If triggered, targeted roots are:
1. **All** census games with collapsed slate and eligible omission (inclusion
   weight 1).
2. If fewer than 256 targeted roots, augment by a deterministic uniform
   sample without replacement from the remaining eligible census roots until
   256 targeted roots; each augmented root gets known inclusion weight
   `n_other / m_aug` (rare-enrichment known-weight correction). If more than
   256 collapsed roots exist, keep all of them. Report targeted vs natural
   counts and every weight.

For each targeted root, reconstruct the public root by replaying the same
natural policy from its game seed, seat, and own turn. Freeze a **finite wide
reference** (never called optimal; report truncation):
- all six actual support actions;
- up to six highest-static-equity floor-feasible omissions from
  `outside_feasible` (rank by existing static `equity`, tie by native list
  order);
- up to six floor-feasible omissions stratified by physical spend
  `len(move.placements)` in `1..7`: take the highest-equity unselected
  feasible omission in each distinct spend stratum first, then highest-equity
  remaining unselected feasible omissions across strata until six spend
  omissions are selected or exhausted;
- deduplicate by placement identity. The reference is finite/truncated; no
  optimality claim.

Menus under the fixed original floor (`m.score >= floor`):
- **incumbent**: the action actually chosen by the natural frozen champion at
  this root;
- **feasible-six menu**: `feasible_six` (reranking-only within six);
- **wide menu**: all floor-feasible actions in the frozen wide reference;
- **random-widening control**: `feasible_six` plus a deterministic uniform
  random sample of the same number of floor-feasible outside actions as the
  wide menu added, selected from `outside_feasible` by a fixed root RNG seed.

Worlds and continuations:
- **Selection worlds:** 32 common coherent public worlds per targeted root,
  seeds `9120100001 + game_index * 32 + w` (`w=0..31`), from public
  `make_public_world`. Each reference action is applied to the same worlds.
  Menu actions are chosen by highest mean terminal actor spread on these 32
  worlds under continuation C1 only (same ranking budget for every menu).
- **Evaluation worlds:** disjoint 16 worlds per continuation per targeted
  root, seeds `9120200001 + game_index * 32 + c * 16 + w` (`c=0,1`;
  `w=0..15`).
- **Continuation C1 (`static_equity`):** both seats use frozen deterministic
  static-equity rank-one policy (`static_equity_continuation`) to WESPA-double
  settlement (`finish_terminal_world`).
- **Continuation C2 (`reply_aware_guard1`):** after applying the fixed root
  action to the same coherent world, both seats continue with frozen guarded
  native depth-1 search `SearchAgent(candidates=6, trials=1, rollout_depth=1,
  exact_endgame=False, candidate_pool="equity", reply_eval="max_score",
  rollout_utility="legacy", reject_score_sacrifice_override=True,
  total_decision_deadline_ms=1000, search_decision_deadline_reserve_ms=50,
  search_cooperative_movegen_deadline=True)`, deterministic per-world seat
  seeds `world_seed * 10 + seat`, to settlement. This is a distinct
  reply-aware guarded continuation policy.
- Chosen actions from each menu are evaluated on the same 16 C1 and 16 C2
  disjoint worlds. Terminal spread is actor minus opponent; no static proxy
  is used for the outcome gate.

Components (signed, actor-relative spread):
- **reranking component** = `feasible_six_selection - incumbent`.
- **admission component** = `wide_selection - feasible_six_selection`.
- **wide total gain** = `wide_selection - incumbent`.
- **random-widening gain** = `random_widening_selection - feasible_six_selection`.
- Report components per root and on an all-root weighted basis over all 512
  natural games (zero for no-opportunity/unreached/bag<20 roots; targeted
  rows weighted as above). Report collapsed-only unweighted and natural
  noncollapsed separately; paired cluster bootstrap 95% CI over the 512
  natural game clusters (20,000 resamples, seed `9120999001`).

## Decision gate (frozen)

Advance admission only if **all** hold:
1. census collapsed-with-eligible-omission count is `>=52/512` (>=10% of
   natural games);
2. all-root weighted **admission component** (`wide - feasible_six`) is
   `>= +0.35` terminal spread points per natural game;
3. its paired game-cluster bootstrap 95% lower bound is `> 0` under **both**
   C1 and C2 evaluation worlds;
4. selection and evaluation worlds are disjoint, all targeted roots complete,
   no timeouts/fallbacks treated as zero, and an action chosen only because it
   wins on selection worlds without disjoint evaluation support fails.

Any failure closes SLATE with the observed result; no retuning, expansion, or
panel. Passing only authorizes the child admission design; it does not change
a default or establish strength. Fresh seed bands are exact-boundary scanned;
all bands: `9120000001-9120000512` census games, `9120009001` preselection,
`9120100001-9120116384` selection worlds, `9120200001-9120216384` evaluation
worlds, `9120999001` bootstrap.
