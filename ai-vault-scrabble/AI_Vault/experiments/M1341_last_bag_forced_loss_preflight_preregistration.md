# M1341 preregistration — immediate opponent rack-out threat at the last bag

## Question and scope

How often can an already-supported root action expose an immediate opponent rack-out that wins the game, and can another existing top-six equity action materially reduce that event at a small equity cost? This is an outcome-blind public-state and fresh-world feasibility screen only. It does not estimate full-game value or strength.

## Public roots

Require the passing M1331 main-control outcome-excluding audit and exact turns-file hash. Read only public view, seed cluster, game index, turn index, event type, and bag count from its turn records. Exclude exact public root coordinates recorded in `M1332_source_roots.json`. Eligible roots are completed SearchAgent public decisions with 1–6 bag tiles and a valid public unseen-tile conservation check. Within each seed cluster, select the root with the smallest SHA-256 of `M1341-boundary:<seed>:<game_index>:<turn_index>`. Select the 20 selected roots with smallest independent cluster hashes. Abort before simulation if fewer than 20 clusters remain. No actual action, score outcome, hidden rack, or future draw is used for root selection.

## Frozen support and public-consistent worlds

At each root, freeze current Rust SearchAgent's selected action and the complete existing equity top-six legal play support (deduplicated; append the selected action only if needed for the production selector's exact support). Generate 32 fresh physical unseen-tile assignments per root using a fixed SHA-256 seed namespace `M1341-world:v1:<root_id>:<index>`. Each assignment partitions the public unseen multiset into the opponent rack and ordered bag at the public opponent-rack size. Reuse each same assignment across all supported root actions, then let each branch draw and transition normally. Persist no assignment, rack, bag order, board, word, or move identity.

For each forced root action, count a threat if, after legal transition and refill, there exists a legal opponent play using the opponent's entire rack that immediately ends the game with the root player losing under WESPA settlement. This is an immediate winning rack-out opportunity for the opponent, not proof of best play or a full-game forced loss.

## Fixed development gates

For the current selected action, report root-weighted sampled threat probability and cluster-bootstrap uncertainty. Define an admissible alternative as an action in the frozen support with equity at least current-action equity minus 5.0 points. Per root, define risk reduction as current-action threat rate minus the lowest admissible alternative threat rate. Do not fit thresholds or use hidden historical outcomes.

Proceed to a separately preregistered paired terminal-value screen only if all 20 roots and all 32×support world evaluations complete, current-action threat probability is at least 5%, and at least 4/20 roots have a risk reduction of 12.5 percentage points or more under the fixed equity constraint. Otherwise close. This gate only establishes mechanism activation; it is not a playing-strength claim.

## Integrity and execution

The M1331 source audit must report `integrity_pass`, `outcome_fields_excluded=true`, and a matching turns SHA-256. The runner must access only the named public fields. It must verify physical tile conservation before every action, legal transition, and complete legal opponent response set. Use no official match seeds, M1331 outcomes, hidden historical racks, or external opponent calls. Freeze the runner, preregistration, M1331 public turn file, M1331 audit, M1332 exclusion roots, engine, and local lexicon before world execution.
