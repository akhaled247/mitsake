# M‑955 stopped at the opening integrity gate

Thirty-seven pairs passed. At seed 20298268 both arms opened with an exchange from `BBCDKLR` and recorded zero placement candidates. Each arm passed its individual integrity checks. The paired opening check explicitly requires a positive root count, so it stopped on this opening. The treatment recorded zero symmetric placement decisions in that pair.

The reservation retired seeds 20298269 and 20298270 without dispatch and records no outcome analysis. This is a coverage gap in the opening check. A fresh comparison should register a separate zero-root branch that verifies equal initial views and racks, both root lists and visit lists empty, and the same legal fallback action. Keep the positive-root and orbit checks for openings with placements. Require coverage of both branches before dispatching new match seeds.
