# M-170 — Tier B POMDP-core phase charter

**Phase:** `S-TIER-B-POMDP-CORE` (M-170–M-186)  
**Initiative:** `NWL23-MACONDO-ELITE`  
**Spec:** [`SPEC-mitsake-ladder-supremacy.md`](../../../docs/spec/SPEC-mitsake-ladder-supremacy.md) Tier B (remaining)  
**Prior exit:** [`M-169_tier_b_search_synthesis.md`](M-169_tier_b_search_synthesis.md)

## Frozen baseline

**EX-182** rust court unchanged unless an `EX-###` prereg names **one** knob. Post–S-TIER-B-SEARCH engineering (margin weight + trial rebalance) ships in tree but **falsified** on 5g (`EX-198` **−81.0**, `EX-199` **−59.6**); **EX-200** does not assume those knobs as defaults.

## Serial strength panels

| Order | EX / guard | Seeds (SC-RUN 5g) | Knob class |
| --- | --- | --- | --- |
| 1 | **EX-200** | `20263621`–`20263625` | Reply / **explicit belief** package (M-172–M-175) |
| 2 | **EX-201** | `20263631`–`20263635` | PV / progressive deepening (M-176–M-177) |
| (opt) | **EX-202** | `20263641`–`20263643` | Late-game EG diagnostic (M-179 green only) |
| Guard | **M-185** | `20263651`–`20263655` | Hasty-cgp regression |

**GADDAG** track **M-187**–**M-188** is engineering-only (owner **GO** M-171); no strength panel unless optional **EX-203** later.

No bench JSON before prereg md. No champion default change.

## Halt lines

- **M-173 no-go** on rust stochastic reply → EX-200 **belief-only** court (document in prereg).
- **M-176 no-go** → EX-201 HALT with synthesis note; guard **M-185** still runs on EX-200 package if EX-200 completed.
- Rung 13 remains **BLOCKED** unless owner opens ladder confirm with **`significant_win`**.

## Unchecked spec items (this phase)

| Item | Tasks |
| --- | --- |
| GADDAG root gen | M-187–M-188 |
| Explicit rack belief in rollouts | M-172–M-175, EX-200 |
| PV / progressive deepening | M-176–M-177, EX-201 |
| Endgame parity vs simming | M-178–M-180, optional EX-202 |
