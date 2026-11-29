# 2026-11-23 checkpoint: strength evaluation waiting on host and rights

## Current goal and project authority

The research goal remains the strongest open-source Scrabble engine. The active owner directive currently controls project execution: integrate established Macondo/Quackle/MAGPIE methods and demonstrate a reproducible strength advantage over pinned Macondo SIMMING with lower per-game thinking time. The directive forbids changing champion/defaults without adoption evidence and currently limits interim work to asset-free source/correctness tasks. The research diversity policy has been read; its discovery-family rotation is suspended under this owner directive.

## Verified state

- M794 is the latest valid competitive screen: adaptive depth four vs depth two yielded +6.0 paired points/game, cluster 95% CI [-26.32,+38.32], below the preregistered advancement criteria. Absolute strength was also inconclusive. No package was selected.
- M795/M796 six-ply competitive attempts stopped on Windows Modern Standby. Their seed blocks 20297469-20297476 and 20297477-20297484 are retired; no strength result exists. Do not change this laptop's lid or power-button behavior or launch another long match here.
- M815 repository and NASPA public-source audit found no project record establishing NWL23 authorization for ephemeral cloud processing. Do not transfer NWL23 or run a cloud match. No message to NASPA has been sent.
- The only unchecked item in the active `tasks/todo.md` routing is resolving the existing NASPA license scope for Colab. The available host/right questions were already presented to the user and remain unanswered.
- EX-250 stopped at fixture eligibility. EX-251 passed a 32-position synthetic opening cache timing gate (ratio 0.7835, cluster 95% CI [0.7671,0.7991]) with identical actions/work, but it is not realistic strength evidence and the cache remains opt-in.
- Source review found existing boundary, parity, tile-conservation, interruption and fallback tests for the current M794/M795 depth routes; no new correctness defect or independently runnable strength integration was established in this audit.

## Blocker and continuation condition

Strength-bearing competitive evaluation cannot proceed under current constraints without both (1) a host approved for long-running matches without the recorded suspend failure and (2) an established NWL23 processing-rights scope for the selected environment. Do not reserve or invoke official seed 20297485 before both conditions clear. The user has not supplied the license record/permission, an alternate approved host, or authorization to contact NASPA.

Resume by rereading `AGENT_CURRENT.md`, `tasks/plan.md`, `tasks/todo.md`, this checkpoint, and `docs/plan/mitsake-integration-efficiency-gap-matrix.md`. If both gates clear, preregister a fresh M794-family selective-depth comparison under unchanged owner criteria, freeze source/config, run exact zero-game preflight, then collect on fresh authorized seed 20297485 or a later seed if that label is no longer available. Never reuse M794-M796 data/seeds for tuning or confirmation. If only rights clear, first establish a reliable host. If only a host clears, keep all licensed assets local and do not run the cloud comparison.

## Reproduction references

- M794: `experiments/M-794_disposition.md`, `experiments/M-794_source_freeze.json`, `experiments/M-794_aggregate.json`
- M795/M796: corresponding dispositions, timer diagnosis, and `2026-11-21-M796-power-button-stop.md`
- M815: `experiments/M-815_nwl23_cloud_rights_audit.md`
- Latest local cache diagnostic: `experiments/EX-251_movegen_context_cache_disposition.md` and `experiments/EX-251_movegen_context_cache_results.json`
- Do not commit, push, alter champion/defaults, or change machine power behavior as part of resumption.

## 2026-11-23 continuation addendum

The user resumed the broad research goal to active and explicitly authorized a NASPA inquiry. The inquiry is drafted at `experiments/M-815_NASPA_contact_draft.md` for `info@scrabbleplayers.org`; it remains unsent because no email-sending connector is connected in this session. Connect Gmail (or another email sender), send it, and record the response before treating NWL23 cloud processing as resolved. The Colab workbench skill is present, but no Colab MCP tools are exposed in this session, so no runtime probe was performed. The M796 host restriction and all seed/promotion gates remain unchanged. Preserve the active goal and continue independent asset-free work while these external conditions are addressed.


## EX-256 research continuation

EX-256 passed its seedless Tier-2 mechanism gate. The new MovegenBoardContext::after_placements matches a full rebuild over 67 occupancy transitions, and generated best-play output matched on a tiny in-test trie. In release mode, three-fixture median ratios were 0.1074/0.1196/0.1183, geometric mean 0.1150. This is an isolated context-construction speed result only; method is not called by search. Next preregister a serial depth-2 integration that derives each root child context from the parent board and move placements; test legal-move, deadline/fallback, and complete-decision parity/cost on synthetic fixtures. Preserve champion/defaults and M796/M815 gates. Exact results, raw timing and frozen hashes: experiments/EX-256_incremental_movegen_context_results.json, EX-256_incremental_movegen_context_source_freeze_v01.json, and disposition.
