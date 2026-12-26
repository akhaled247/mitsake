# Learned Move Evaluation and RL Exploration Plan

**Status:** Planning only; no implementation or model training has started.  
**Created:** 2026-11-04  
**Scope:** Isolated learned-evaluator research for Mitsake, after the active EX-265 task has been disposed.  
**Task breakdown:** [`TASKS.md`](TASKS.md)

## Objective

Determine whether a learned move evaluator can improve Mitsake's move choices or use its search budget more effectively, while preserving legal play, public-information boundaries, reproducible evaluation, and the current official ladder court.

The plan treats two related methods as separate milestones:

1. **Supervised move evaluation:** train a small model to estimate candidate move value or imitate a stronger search teacher. This is the lowest-risk first model because the engine already generates legal moves and computes score and leave equity.
2. **Reinforcement learning:** train a compact action-value model through Mitsake self-play, beginning with a linear fitted-Q baseline and proceeding to a small neural Q model only if the self-play and reward pipeline is sound.

The first deliverable is evidence about feasibility and data quality, not a new champion default. A positive offline metric is not a strength result. Any model that reaches a game panel must be default-off, frozen before fresh seeds are used, tested against a matched-compute control, and evaluated under the repository's existing exploration and promotion rules.

## Project context and constraints

- As of 2026-11-04, `tasks/todo.md` shows **M-282 / EX-265 active**. Do not interrupt, retune, or consume its registered seeds. Begin model-specific experiments after its disposition unless work is strictly offline and does not contend for CPU, disk, builds, tests, or panels.
- M-280 added panel-time move/reply telemetry. M-281 / EX-264 audited 516 live events and 251 following actual opponent replies. That is valuable schema and feature context, but EX-264 is observational data and must not become a tuned training/validation/confirm set.
- The only specifically named historical training artifact found is [`M-207-train.jsonl`](../ai-vault-scrabble/AI_Vault/experiments/traces/M-207-train.jsonl), summarized in [`M-207_train_harvest_results.md`](../ai-vault-scrabble/AI_Vault/experiments/M-207_train_harvest_results.md): 46 rows, of which 44 have a recorded Macondo reply. It is a pipeline fixture or exploratory seed only, not a sufficient independent dataset or strength benchmark.
- Current exploration policy allows up to 6,000 ms per Mitsake decision, up to 8 hours of effort per hypothesis, up to 2 hours for a five-game screen, and up to 4 hours for a justified 20-game exploration confirm. Match treatment/control compute, report actual compute, and keep the formal promotion court frozen on EX-182.
- Never include an opponent's concealed rack or future bag order in deployed model inputs. Own rack, board, scores, public move history, and publicly inferable unseen-tile counts may be considered. Maintain the invariant at data-generation, training, and inference boundaries.
- Do not copy code, model weights, or proprietary game data from Quackle, Macondo, or other engines. Mechanism transfer and independent implementations are allowed under project policy.
- Model training must not overlap timed pytest suites, release builds, or Macondo panels. Low-priority idle-gap work may be used for data/schema inspection or bounded CPU training only when it cannot distort another run's timing or resource use. Record hardware, wall time, and compute for every training run.
- Keep code in `mitsake/`, research artifacts and experiment records in `ai-vault-scrabble/AI_Vault/`, and this planning bundle in `rl_tasks/`. Do not change `tasks/todo.md` or open an EX until an owner/active-task routing decision makes this the next initiative.

## Research questions

1. Can available, legally usable move/reply logs support a trustworthy training dataset, and what additional collection is required?
2. Does a model trained to predict teacher value or final outcome rank moves better than the current score-plus-leave/search baselines on held-out games?
3. Can a small learned value model reduce search work or improve candidate selection at the same per-decision budget?
4. Does self-play fitted Q-learning add value beyond supervised imitation or direct outcome prediction?
5. Can inference run cheaply and deterministically enough on the Rust search path to be useful at the official 1,200 ms court?

## Recommended experimental sequence

### Gate 0 — Wait for a clean research handoff

Close EX-265 and record its disposition. Review the current `tasks/todo.md`, latest experiment artifacts, telemetry schema, and `AI_Vault/RESEARCH_INDEX.md` before selecting the first model hypothesis. Preserve all active seed reservations. If EX-265 remains active, limit any parallel preparation to read-only schema review and paper review that does not consume benchmark resources.

### Gate 1 — Establish data provenance and targets

Inventory EX-263/EX-264 telemetry and `M-207-train.jsonl`; document row counts, feature availability, missingness, game/seed/player identifiers, and target definitions. Explicitly classify each source as usable for schema development, training, validation, or prohibited from tuning/confirmation. Keep all rows from a game and seed in one split to prevent leakage. Do not tune on EX-264 outcomes or use any existing promotion seeds as a confirm set.

Choose and freeze one primary target for the first supervised prototype:

- **Preferred target:** high-compute teacher action value or pairwise ordering among legal candidates, with a teacher run independent of the target's evaluation games.
- **Secondary target:** final spread or win probability from a state/action, provided enough actual game outcomes are collected and the target is calibrated by game phase and score state.
- Do not train directly against one-step score alone and call it strategic value. Keep immediate score, leave, exposure, and endgame context available as features and report their ablations.

### Gate 2 — Offline baselines and neural prototype

Build a standalone feature export and training/evaluation harness that does not change live move selection. First evaluate a simple frozen baseline (current static equity and search teacher), then a regularized linear model, then a small MLP. Use grouped train/validation/test splits by complete game/seed, fixed random seeds, and saved model/data manifests.

Report ranking metrics (top-action agreement, pairwise accuracy, regret against teacher), calibration/error for value or win-probability targets, feature ablations, inference latency, model size, and performance by game phase. Offline performance is a screening signal only; it cannot authorize adoption by itself.

### Gate 3 — RL baseline and self-play feasibility

Only if the self-play runner can produce correct full games reproducibly, add fitted Q-learning over legal move candidates. Start with a linear Q-function over the same public-state/action features; compare against the supervised model and the existing search agent. Use terminal spread as the initial reward, with an explicitly documented discount/reward convention. Include pass/exchange actions and terminal/endgame handling, or state why they are out of scope for a first bounded prototype.

Use an opponent pool (current champion, frozen prior checkpoints, and a weak baseline) rather than training only against the latest policy. Keep a fixed held-out opponent/seed evaluation set, do not self-play on evaluation seeds, and save checkpoints and replay metadata. If the linear baseline fails to learn a stable signal, stop before adding a neural Q model. If it is stable, test a small MLP Q-function as a separate preregistered model variant.

This is a feasibility track, not a commitment to AlphaZero. Scrabble has hidden racks and a very large variable legal-action set; direct perfect-information PUCT/self-play recipes do not transfer unchanged. All model inputs must remain valid under the actual partially observed game.

### Gate 4 — Integrate behind an opt-in switch

Only an offline-promising, reproducible checkpoint may be integrated. Begin with one narrow role: rank a bounded legal candidate pool or provide a leaf/value estimate inside the existing Rust search. Preserve legal move generation, exact endgame behavior, opponent rack sampling, and champion defaults. Add Python/Rust parity where both paths exist; verify model version, feature schema, deterministic inference, fallback behavior, and no hidden-information access. Profile per-decision latency on representative opening, midgame, and endgame states.

### Gate 5 — Fresh-seed panel and disposition

After focused correctness/parity checks and a release build, preregister a matched-compute five-game screen on fresh seeds. State treatment, control, feature/model checkpoint hashes, candidate/search budgets, stop criteria, and analyses before launching. If the screen is not clearly harmful and the result or diagnostic value justifies it, run the policy-approved 20-game exploration confirm within its wall cap. Replay completed games and report actual Mitsake and opponent compute, cap hits, model inference time, outcomes, uncertainty, and live/replay divergence.

Exploration results do not clear a rung. A promotion attempt requires a separately locked model/package and a separately preregistered significant-win confirm against the unchanged EX-182 court: mean spread at least +8 with a 95% CI lower bound above 0. Adoption also requires the documented review; a model that only wins with more compute must be reported as a compute-for-strength tradeoff.

## Success criteria

The research is useful if it produces one of these decisions with reproducible evidence:

- **Proceed:** data and targets are sufficient; a model beats its offline baselines without leakage and has feasible inference cost, so a fresh-seed screen is justified.
- **Revise:** data are usable but teacher noise, calibration, compute, or feature gaps point to a bounded collection or labeling improvement.
- **Stop:** available labels are too sparse/noisy, offline gains do not persist on grouped held-out games, self-play is unstable, or inference cost erases the value.

Do not define success as training loss reduction, a single favorable seed, or agreement with a potentially weak teacher alone.

## References

The project research index already records the relevant sources and their limits in [`ai-vault-scrabble/AI_Vault/RESEARCH_INDEX.md`](../ai-vault-scrabble/AI_Vault/RESEARCH_INDEX.md):

- Agarwal, [*Evaluation Function Approximation for Scrabble*](https://arxiv.org/abs/1901.08728): neural imitation of Quackle rankings and learned evaluation; direct Scrabble precedent, not a current strength guarantee.
- Jiang, Du, and Masling, [*Learning a Reward Function for Scrabble Using Q-Learning*](https://web.stanford.edu/class/aa228/reports/2019/final41.pdf): Scrabble-specific Q-learning report using score, leave, and board features; student report, not a tournament-strength comparison.
- Richards and Amir, [*Opponent Modeling in Scrabble*](https://www.ijcai.org/Proceedings/07/Papers/239.pdf): hidden-rack inference from observed play; informs the public-information boundary and the distinction between belief state and concealed truth.
- Silver et al., [*A General Reinforcement Learning Algorithm That Masters Chess, Shogi, and Go Through Self-Play*](https://discovery.ucl.ac.uk/id/eprint/10069050/): policy/value learning and search; transfer is limited because Scrabble has hidden information and variable action sets.

