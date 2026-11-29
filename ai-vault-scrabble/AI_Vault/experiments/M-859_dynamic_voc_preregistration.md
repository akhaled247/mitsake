# M859 preregistration: two-step dynamic value of computation

**Status:** preregistered, Tier 1 seed-free exact synthetic mechanism test. **Primary family:** Compute allocation, sampling, and metareasoning (first substantive family after the Search streak of two). No Scrabble games, lexicon, seeds, Macondo, NWL23 data, or production code paths are used.

**Pre-implementation prior-art amendment:** see `M-859_amendment01_prior_art_and_query_independence.md`. M412/M691/M843 distinctions and conditional independence of query randomness are frozen there; no outcomes or gates changed.

## Hypothesis

When computations are complementary, planning a fixed two-computation sequence by its terminal decision value can outperform both (i) selecting the computation with highest immediate VOI and (ii) choosing the best fixed, non-adaptive computation pair. A dynamic two-step VOI planner will select a lower immediate-VOI first computation when that computation reveals which second query is useful.

This extends the exact one-signal VOI primitive in M843 to sequential computation planning. It is not a confidence stopping rule (M790/M791), variance-directed stratification (M831/M832), or a Scrabble strength claim. M843's four exploratory cases and all prior synthetic result rows are excluded.

## Frozen finite problem

Hidden states are equiprobable `00, 01, 10, 11`, where a state is `(x,y)`. There are two terminal actions, `A` and `B`:

- `A` returns utility 1 when `x == y`, otherwise 0.
- `B` returns utility 1 when `x != y`, otherwise 0.
- With no signal, either action has Bayes value 0.5.

There are three unit-cost computational queries, each usable at most once:

| Query | Outcome likelihoods for outcomes 0 and 1 over states `00,01,10,11` | Meaning |
|---|---|---|
| `X` | `P(0)=[1,1,0,0]`; `P(1)=[0,0,1,1]` | Reveals `x`. |
| `Y0` | `P(0)=[1,0,1/2,1/2]`; `P(1)=[0,1,1/2,1/2]` | Reveals `y` when `x=0`; otherwise returns a fair coin. |
| `Y1` | `P(0)=[1/2,1/2,1,0]`; `P(1)=[1/2,1/2,0,1]` | Reveals `y` when `x=1`; otherwise returns a fair coin. |

After the first query, the planner may condition its second distinct query on the first outcome. The resource budget is exactly two queries. Each query has unit cost; all methods receive exactly two calls. No early stopping.

## Independent oracle and controls

The implementation uses a belief-state dynamic program: for each possible first query, enumerate its outcomes, update the posterior, and choose the remaining query with highest expected terminal Bayes action value. An independent oracle will explicitly enumerate all legal contingent two-query policies (first query plus a mapping from its outcomes to a distinct second query) and all terminal signal paths. It must not import the candidate DP or M843 helpers.

Compare:

1. **Dynamic treatment:** highest expected terminal utility over adaptive two-query policies.
2. **Myopic VOI:** choose the query with the greatest immediate expected Bayes action value; then choose the best remaining query after observing its output.
3. **Best static pair:** choose the best of the three fixed pairs before seeing any outcome.
4. **No-computation baseline:** choose the best action from the prior.

Expected exact values, calculated from the frozen likelihood table: dynamic treatment selects `X` first and then `Y0` for `X=0` or `Y1` for `X=1`, achieving utility 1.0. The best static pair and immediate-VOI-first policy each achieve 0.75. The no-computation baseline achieves 0.5. The intended dynamic advantage is +0.25 over both controls.

## Null and invariance controls

Run a second frozen problem with all three queries returning independent fair bits in every hidden state. Its posterior remains the prior; all methods must return utility 0.5, computed value of every query is zero, and tie resolution is deterministic. Add the same constant to both terminal-action utilities in all states; every expected value must shift by that constant while query ordering/policy and VOI differences remain unchanged.

## Procedure and resource bound

1. Implement a new M859-only pure function for the finite sequential planner; do not modify M843 or production code.
2. Implement the independent exhaustive policy oracle in a separate module with no imports from the candidate implementation.
3. Add focused exact tests for likelihood normalization, Bayes updates, each policy's value, null control, common utility shift, query uniqueness, and deterministic ties.
4. Freeze implementation, oracle, tests, preregistration, and exact command hashes before running the fixture batch.
5. Run the frozen tests and one result generator once under a 30-second parent wall cap. No parameter search, fixture mutation, or post-result threshold changes.

## Gates and falsifiers

- Exact candidate/oracle agreement on all policy values and selected query sequences.
- Dynamic treatment achieves exactly 1.0 and exceeds both myopic VOI and best static pair by exactly 0.25 on the frozen complementary-query case.
- Null control remains at 0.5 for all policies with zero query VOI.
- Common utility shift changes all final values equally and leaves policy and VOI unchanged.
- Any oracle mismatch, missing dynamic advantage, null-control information gain, repeated query, nondeterministic tie, timeout, or source-freeze mismatch falsifies the registered Tier-1 mechanism claim.

## Interpretation boundary

A pass demonstrates only that a two-step finite decision tree can value complementary computations better than one-step VOI/static pairs. It does not show that a practical computation predictor exists for Scrabble, that this procedure saves engine compute, or that any move improves. A Scrabble transfer requires a separate preregistration with a leakage-safe model of unobserved evaluation outcomes, equal total native calls, exact held-out action-value references, and simple-regret metrics. If the predictive model cannot be specified without using unsampled rewards, reject transfer before collecting game data.

## External research and provenance

- Sezener & Dayan, “Static and Dynamic Values of Computation in MCTS,” UAI/PMLR 2020, https://proceedings.mlr.press/v124/sezener20a.html. Their dynamic computation value accounts for non-immediate future computations and downstream actions. M859 tests a two-step exact toy; it does not reproduce their MCTS method or evaluation.
- Russell & Wefald, “Principles of Metareasoning,” *Artificial Intelligence* 49 (1991), https://doi.org/10.1016/0004-3702(91)90015-C. General theory motivates treating a computation as an action whose benefit is downstream decision quality; it does not prove the finite heuristic transfers.
- No external code, data, or additional model inference is used.

## Reproduction

Before execution, record the exact interpreter, command, source hashes, oracle/test outputs, and wall time in `M-859_source_freeze.json` and `M-859_results.json/.md`. No Git commit is authorized.
