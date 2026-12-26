# M1393 preregistration — timed SIU no-inference SIMMING profile

**Question.** Can the pinned Macondo v1.0.8 `go auto` interface execute a faithful no-inference SIMMING search under an enforced 2,000 ms decision clock in each phase, with stable legal results on ordinary local hardware?

**Identity.** This is a development-only command/profile feasibility screen, not an official ladder result and not a strength comparison. The candidate identity is `Macondo v1.0.8 SIU go auto`, one worker, local NWL23/English, `movetime 2000`, `inferbudget 0`, `candidates 100`, `stopcondition 99`, `cap 1000`, `bestcap 10000`, `cycle 1`, `leaves 1`, `leafbag 2`, `leafplies 2`. These are the documented SIMMING autoplay search settings exposed by `go auto`; the label remains a **timed no-inference SIU SIMMING-policy profile**, because `autoplay` itself is rollout-budgeted and not clocked.

**Cohort.** Generate 6 fresh, local, public-information CGP snapshots from a new deterministic native self-play trajectory: two ordinary midgame positions (bag > 8), two one-tile pre-endgame positions (bag = 1 / unseen = 8), and two bag-empty endgame positions (bag = 0 / unseen <= 7). No M1368–M1392 trace or official match seed is eligible. A position may be reused across candidate and baseline commands only.

**Arms.** Run each position first with default `go auto movetime 2000`, then with the explicit candidate options above, using the same pinned binary, process settings, and 1 worker. Use the existing SIU wrapper’s external stop at 1,980 ms and read grace to a maximum host wall of 2,080 ms. Warm process/data before timing; exclude startup. Record full command, returned move, native `info` lines (including provenance and phase/result status), native elapsed/search time when reported, wrapper elapsed, stop request, and parse/legal validation. Do not record hidden racks or score game outcomes.

**Feasibility gate.** Candidate passes only if all six searches return a move parseable and legal in the corresponding public state; each completes within the registered 2,080 ms host bound; no unexpected fallback or protocol error occurs; and output identifies/establishes the expected auto phase in every case. A stopped search counts as clock-feasible only if it returns a legal move and is explicitly marked stopped. Report all position rows, including failures. Any phase mismatch, unresolved policy parity, or missing timing evidence fails equivalence (the profile may still be described literally as timed `go auto`).

**Limits.** No W/D/L, spread, strength, or official ladder inference. Passing permits a separately preregistered fresh paired-game panel with equal clock/rules/workers and game-total clock accounting. Failure closes the route without games. No champion/default change.

**Source.** Macondo v1.0.8 `zigcore/SIU.md`, sections Auto and Autoplay; pinned release-local data and executable. Existing M1368–M1370 failures remain unchanged and are not reinterpreted.
