# M1405 preregistration — exact W/D/L feasibility on larger bagless racks

## Question

Can either existing native exact W/D/L solver complete enough first bag-empty states with 11–14 combined rack tiles under the existing 100 ms per-call cap to make terminal-label correction practical? M1391/M1404 showed the <=10 population covers only a small fraction of fresh bagless states. This is a new rack-size population with no cap increase and no solver implementation change.

## Cohort and controls

Generate 300 fresh deterministic M1122-style games from seeds 140510001–140510300, with the exact top-2/top-4/top-8 schedule and fixed policy seed mapping used by M1391/M1404. Select each game's first unfinished bag-empty state. Run both existing native alpha-beta and DFPN solvers on an identical state whenever combined racks are <=14. Each call receives 100 ms, root player `game.turn`, maximum rack tiles 14, and DFPN node limit 100,000. Alternate invocation order by seed parity. The 1–10 and 11–14 combined-rack strata are reported separately; states over 14 are counted as ineligible. Do not retry calls or inspect terminal game outcomes.

Before the main cohort, choose the first 11–14-tile bagless state in the excluded ascending smoke seed range 140519999–140520098, based only on public-to-simulator tile count. Confirm both solvers invoke, return legal move/fallback, finish within tolerance, and agree if both prove. Smoke games are excluded from the 300-game cohort.

## Decision rule

Report state counts and each solver's completion rate separately by rack-size stratum, paired completion difference in 11–14, elapsed percentiles, category disagreements, and cap violations. Unproven values remain unknown. Advance only if the 11–14 stratum contains at least 20 states, at least 20 exact proofs complete across the two solvers, and there are zero W/D/L disagreements among shared completions. This permits a separately preregistered label-quality study only; no label, model, engine default, or strength claim changes here.

## Integrity

Fresh local seeds 140510001–140510300; no benchmark seeds. NWL23 remains local. Persist aggregate solver telemetry only; never write boards, actions, racks, bag contents, or final outcomes. Freeze script, protocol, existing M1404 solver wrapper, native extension, and lexicon before smoke/main invocation.
