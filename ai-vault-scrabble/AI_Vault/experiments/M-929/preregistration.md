# M-929 public-world exchange simulation feasibility

Registered 2026-12-03 before real-position root continuation values.

## Model

Mitsake's existing static exchange override compares kept-tile leave with a selected play. This experimental successor includes an exchange as a root in complete-game Scrabble simulation, alongside the top static-equity play. Every pair uses the same initial physical hidden rack and ordered bag, uniform conditional on public tile counts. Actual Game rules refill racks, return exchanged tiles after drawing, shuffle the returned bag and apply terminal settlement. Both sides continue with native score-plus-KLV leave and the existing static exchange override. Policies receive only public views; no perfect-information opponent search is used. Simulation values measure performance under this fixed continuation policy, not optimal play or Macondo strength.

Source basis: the existing pinned Macondo/Quackle mechanism audit documents simulation over sampled hidden racks and static score-plus-leave continuation. Mitsake's `m690_rollout.public_two_decision_reward` and `m683_rollout.physical_assignment` provide local public-world sampling/transition references. `exchange_simulation.py` extends that local approach to terminal-only scoring and exchange root support. No external implementation was copied. The static KLV formulation M928 is closed; its missing seven-tile values are not used here.

## Fixed development selection and budgets

Select first four distinct public predecision views with bag_count in [7,14], nonempty racks, from sorted M-916 turn logs/event order. These are reused development positions; use all qualifying if fewer than four, and stop ineligible if zero. Freeze selected fixtures, diagnostic code, full engine Python sources, native binary, NWL23 lexicon/KLV2, and log hashes before scoring. Do not read M-925 outcomes or closed M-922 outcomes.

Use exactly two roots per fixture: top native static-equity play; best legal exchange by current partial-rack KLV leave, existing generated exchange order breaks ties. If either support is absent, record fixture ineligible. Evaluate eight shared worlds per root, with deterministic 64-bit scenario seeds SHA256('M929:'+canonical_view_sha256+':'+scenario_index)[:8], big endian. Alternate arm order by fixture+scenario parity. Each trajectory: cooperative one-second cap and 120-turn cap. Each fixture worker: hard process timeout 120 seconds. Never insert a score for incomplete trajectories. Preserve partial records. An incomplete root/world invalidates that fixture's complete ranking.

## Outputs and gate

Report all terminal spreads, paired scenario differences, completion/cap counts, turns, total wall/CPU and per-simulation timing. Report full-cohort fixture completion and complete-fixture rank changes. Require >=95% trajectories complete and median simulation <=50ms before considering a larger independent position-reference diagnostic. Timing is descriptive; do not claim a speedup without a matched baseline. No strength claim, promotion or match launch based on rank changes. The eight worlds per position provide no reliable tail-risk or win-rate estimate. Future tuning requires a new cohort, with a fresh matched higher-budget Scrabble-policy reference before competitive trials.
