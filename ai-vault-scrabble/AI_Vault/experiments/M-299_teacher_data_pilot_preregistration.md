# M-299 — Public-state teacher-action data pilot

**Status:** preregistered for collection pilot; not a strength panel  
**Date:** 2026-11-05  
**Seed block:** `20265916-20265920` (registered in `docs/plan/benchmark-seeds.md`)  
**Purpose:** validate a lawful, reproducible supervised-data pipeline before any model training.

## Question and hypothesis

Can the engine capture legal candidate slates and an independent higher-compute teacher action from fresh Mitsake-vs-Macondo games, with complete public-state provenance and no concealed-information leakage, within the approved 6-second decision deadline and a 2-hour five-game collection cap?

The frozen Rust depth-2 teacher at 5,750ms internal / 6,000ms total decision budget should produce a usable imitation label for most candidate decisions. This pilot measures collection integrity and cost only. It does not measure strength, train a model, clear a rung, or qualify the data for validation or promotion.

## Frozen teacher and court

- Engine: Rust `SearchAgent`; repository revision recorded in every output manifest (worktree is dirty; the revision alone does not identify uncommitted changes).
- Opponent and game generator: pinned Macondo CGP `macondo-simming`, NWL23, existing EX-043 harness rules.
- Search: depth 2; internal cap 5,750ms; total deadline 6,000ms; cooperative movegen deadline enabled; finalization reserve 250ms; 12 nominal candidates; 8 nominal trials; `equity_score_union`; uniform unseen-rack sampling; `max_score` reply; legacy spread utility; spread objective; exact endgame enabled at threshold 6; no optional experimental allocator, belief, reply, or rollout overlays.
- Game block: five fresh seeds `20265916-20265920`, one game per seed, search seat alternating by game index. Run serially, with a 2-hour total cap. Capture only Mitsake decisions.

The teacher label is the legal action selected by this frozen 5.75-second search. For each decision, record the same predeclared legal root candidate pool and identify the teacher-selected candidate by canonical placement identity. This supports pairwise chosen-over-unchosen imitation labels; it is not a numeric action-value label and must not be described as one.

## Data contract

Every decision row contains schema version, collection ID, seed, game index, turn index, search seat, frozen teacher configuration, decision elapsed time and search diagnostics, public board state, public scores, bag count, acting player's own rack, publicly inferable unseen-tile counts, and the legal candidate slate. The manifest contains the collector source hash and engine revision. Candidate records contain canonical placement identity, notation, immediate score, static equity, tiles used, leave tiles, placement coordinates/orientation, and the candidate's chosen-label bit. Store the selected teacher action even when it falls outside the recorded slate; mark that decision `teacher_action_in_pool=false` and exclude it from pairwise imitation labels.

Inputs are built only from the `PublicView` passed to the acting search player and legal moves generated from that view. Never serialize `Game.racks[opponent]`, Macondo's hidden rack, actual bag contents/order, or any private oracle field. `unseen_counts` represents the public combined unseen multiset only. The held-out split unit is the full `(seed, game_index)` game; all five pilot games are a collection cohort and are barred from validation, test, model selection, panel, and promotion use.

## Gates and disposition

**Pass the collection pilot** only if all five games finish without truncation under the 2-hour cap; every record validates against the frozen schema; candidate identities are unique and legal; all labels align to a recorded candidate or are explicitly marked out-of-pool; the hidden-field audit finds zero leaks; and no more than 1% of captured decisions exceed the 6,000ms deadline. Report actual game count, candidate-decision count, label coverage, per-decision latency distribution, cap hits/fallbacks, total wall time, and serialized bytes.

Any hidden-information leak, illegal/duplicate candidate, label misalignment, or non-reproducible manifest is a correctness failure: stop collection, preserve artifacts, and fix the pipeline before using any remaining reserved seed. A wall-cap stop is recorded as incomplete pilot data and cannot establish data sufficiency. Regardless of outcome, this five-seed cohort is not a grouped held-out evaluation set and is insufficient by itself to train or validate a model.

After this pilot, register separate whole-game cohorts before collection for training, validation, and untouched test. Do not begin model fitting until the grouped dataset contains enough independent game/seed groups for the frozen split plan. Any model panel and any future EX-182 promotion block require separate fresh seed registrations.

## Seed and provenance rules

Seeds `20265916-20265920` are collection-only. Do not reuse them for strength screens, model validation/test, or promotion. Record command, environment, `git rev-parse --short HEAD`, dirty-tree status, hashes of collector and inputs, Macondo version, lexicon hash/name, and output artifact hashes. Do not commit without owner request.
