# M837 disposition: tail-risk support did not change selected actions

**Outcome:** attempt 02 passed integrity and completed the registered local diagnostic; the directional gate failed. No playing-strength inference or production change.

## Attempts and integrity

Attempt 01 captured six roots but stopped before any depth-two value call because its checker compared JSON arrays with in-memory tuples. Seeds 8370101-8370200 are retired; see `M-837_attempt01_disposition.md`. Amendment 02 made a representation-only canonical-identity fix and moved the entire attempt to a new local frame.

Attempt 02 captured six first-eligible roots from seven local random-agent games (seeds 8370201-8370207), with 28-97 unique legal plays and bag sizes 5-20. Each root had 24 unique actions, and native/Python support order matched. It froze 16 risk worlds, 32 disjoint selection worlds, and 96 independent held-out worlds per root. No opponent rack was included in the public root inputs. All frozen world cohort hashes, action identities, value finiteness, view invariance, and per-root resource limits passed. The full run took 56.65 seconds; the slowest root took 18.52 seconds. Focused algorithm tests passed 4/4; the seed-free parity preflight passed on 24,874 legal opening moves.

## Registered result

The tail-risk treatment produced a different 16-action support on all six roots (control overlap 13-15/16), confirming that the descriptor operated. Nevertheless, control and treatment selected the **same action on all six roots**. Paired held-out value delta was **0.0 on every root**, with treatment wins **0/6**. Held-out regret versus the 24-action pool was also identical in every pair; its mean reduction was **0.0**. The registered +1 point and 4/6 directional gate failed.

## Interpretation

Under the frozen 16-world lower-tail estimate and 32-world move-selection budget, adding four defensive tail-ranked actions to the top-12 base did not change the chosen move on these low-branching, reachable RandomAgent states. On five roots the common selected action was index 0 in the equity-score union; on the sixth it was index 1. The 96-world held-out reference found no treatment gain. This closes this exact support overlay for the tested root regime and budget, not every risk-sensitive or opponent-aware search design. Do not retune on these roots/worlds.

No Macondo decision, match, official competitive seed, cloud processing, champion/default change, or promotion occurred. The current competitive baseline remains M794, which did not meet advancement; M796 host and M815 cloud-rights boundaries remain.

## Reproduction and continuation

The immutable source freeze is `M-837_source_freeze.json` (v03), the analyzed positions/worlds are `M-837_attempt02_positions.json`, the one-shot values are `M-837_attempt02_results.json`, and the integrity manifest is `M-837_attempt02_manifest.json`. Reproduce only the value-free focused tests and seed-free preflight; do not rerun the retired or completed seed frames. Select the next experiment from a different mechanism family and preregister it before data or value collection.
