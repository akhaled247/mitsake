"""Record the EX-242 audit and supersede the pre-preregistration M742 route."""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault"
ENTRIES = {
    VAULT / "EXPERIMENT_REGISTRY.md": "\n| M-742 route correction | Delayed-resolution hidden-history search | Search structure (selected before preregistration) | Supersedes the initial direct-ISMCTS route after audit found EX-242's crushed treatment screen. M742 now tests explicit sampled subgame construction and information-set solving; no implementation/data/seeds yet. | `experiments/M-742_preselection_audit01_existing_search_failures.md`, corrected slate |\n",
    VAULT / "HYPOTHESES.md": "\n\n**H-M742 route correction (pre-preregistration):** Do not repeat EX-242's shared-visit ISMCTS. The corrected M742 candidate is delayed-resolution hidden-history subgame search, structurally distinct from UCB visit pooling. M718's toy exact result supports only the abstract mechanism; its Scrabble feasibility timed out. M742 remains untested and must pass fresh exact parity/runtime gates before any panel.\n",
    VAULT / "DECISION_LOG.md": "\n\n**2026-11-19 - M742 preselection audit correction:** The initial post-M741 slate selected direct public-observation MCTS before auditing EX-242. The existing EX-242 result shows its shared-info UCB MCTS was crushed on the five-game Macondo-simming screen (-50.8 mean), so a near-identical direct MCTS test is not a new hypothesis. Supersede that selection before preregistration. The corrected three-family slate selects delayed-resolution hidden-history subgame search: a different mechanism, with M718 abstract exact support but unresolved Scrabble feasibility. No code/data/seeds exist for M742. First audit M718 interfaces, then preregister exact toy parity and bounded Scrabble runtime.\n",
    VAULT / "SESSION_LOG.md": "\n\n**2026-11-19 M742 slate correction:** Source audit found EX-242's direct ISMCTS treatment screen was crushed (-50.8 mean vs simming); the preregistered confirm was not run. M683's public MCTS also did not receive algorithm values due cohort infeasibility. The first M741 slate's direct-MCTS selection is superseded before preregistration. Corrected slate selects M742 delayed-resolution subgame search, based on M718's abstract exact counterexample but with fresh bounded Scrabble feasibility gates. No EX-242 data were tuned; only its disposition was consulted. No seeds/code for M742.\n",
    VAULT / "RESEARCH_INDEX.md": "\n- **M742 selection corrected before preregistration:** EX-242's shared-info UCB MCTS was crushed on its simming screen; do not repeat it. A three-family correction selects delayed-resolution hidden-history subgame search, subject to exact toy parity and new bounded Scrabble feasibility. See M742 preselection audit and corrected M741 slate.\n",
    VAULT / "CURRENT_STATE.md": "\n\n**M742 preselection correction (2026-11-19):** The initial direct public-observation MCTS route is superseded before preregistration because EX-242's shared-information UCB MCTS was crushed on the simming screen. The corrected slate selects delayed-resolution hidden-history subgame search, with M718 toy parity as bounded mechanism context and its Scrabble timeout preserved as a feasibility warning. No M742 implementation or seeds. Next audit M718 code and define the structural delta before preregistration.\n",
}
MARKERS = {
    "EXPERIMENT_REGISTRY.md": b"| M-742 route correction",
    "HYPOTHESES.md": b"H-M742 route correction",
    "DECISION_LOG.md": b"M742 preselection audit correction",
    "SESSION_LOG.md": b"M742 slate correction",
    "RESEARCH_INDEX.md": b"M742 selection corrected",
    "CURRENT_STATE.md": b"M742 preselection correction (2026-11-19)",
}


def append_once(path: Path, marker: bytes, entry: str) -> None:
    data = path.read_bytes()
    if marker in data[-10000:]:
        raise SystemExit(f"duplicate M742 correction in {path}")
    with path.open("ab") as stream:
        stream.write(entry.encode("utf-8"))
        stream.flush()
        os.fsync(stream.fileno())


def main() -> None:
    for path, entry in ENTRIES.items():
        append_once(path, MARKERS[path.name], entry)

    route = (
        b"**Current route (2026-11-19; M740/M741 infrastructure dispositions / M742 corrected selection):** Champion/defaults unchanged. "
        b"M739 conditional-logit prediction failed development (-0.45495 nats/choice; descriptive CI [-0.55699,-0.35904]); confirmation was not collected. "
        b"Retire M739 source/unused confirmation seeds; next fresh Macondo seed 20297080. M740/M741 failed registered fixture quotas before decision-mechanism evaluation; no values or strength results. "
        b"Last substantive remains M739 Opponent action/reply (streak 1). The initial direct-ISMCTS M742 route is superseded: EX-242's shared-info UCB MCTS screen was crushed (-50.8 mean vs simming). "
        b"Corrected slate selects M742 delayed-resolution hidden-history subgame search, based on M718 abstract parity but with Scrabble feasibility unresolved. No M742 code/seeds. Next audit M718 and define the structural delta, then preregister. "
        b"See M742 preselection audit/corrected slate and `session_checkpoints/2026-11-19-m741-disposition-m742-route.md`.\n\n"
        b"```text\n"
        b"LOOP|initiative=NWL23-MACONDO-ELITE|phase=M742_DELAYED_RESOLUTION_SUBGAME_SEARCH|status=CORRECTED_SELECTION_PRE_PREREGISTRATION|open_tasks=1|blocked=none|next=AUDIT_M718_IMPLEMENTATION_AND_DEFINE_M742_STRUCTURAL_DELTA|last_slice=M742_EX242_PRESELECTION_AUDIT|last_gate=INITIAL_ISMCTS_ROUTE_REJECTED_EX242_SCREEN_CRUSHED|family_streak=Search_structure_endgame:2->Opponent_action_reply:1\n"
        b"```"
    )
    for path in (VAULT / "AGENT_CURRENT.md", ROOT / "tasks" / "todo.md", ROOT / "tasks" / "plan.md"):
        data = path.read_bytes()
        if route in data[:12000]:
            continue
        if path.name == "AGENT_CURRENT.md":
            old = data[:data.index(b"\n\n**Superseded M703")]
        elif path.name == "todo.md":
            start = data.index(b"**Current route (2026-11-19; M740/M741 infrastructure dispositions / M742 selected):**")
            begin = data.index(b"```text", start)
            end = data.index(b"```", begin + 7) + 3
            old = data[start:end]
        else:
            old = data[:data.index(b"**Current checkpoint (2026-11-17; M728):**")].rstrip(b"\r\n")
        if data.count(old) != 1:
            raise SystemExit(f"expected one active route block in {path}")
        new = route if path.name != "plan.md" else route + b"\r\n\r\n"
        path.write_bytes(data.replace(old, new, 1))

    next_actions = VAULT / "NEXT_ACTIONS.md"
    actions = next_actions.read_bytes()
    heading = b"## Current NWL23 next action (2026-11-19; M742 selected, preregister before implementation)"
    if heading in actions:
        actions = actions[:actions.index(heading)]
    actions += (
        b"## Current NWL23 next action (2026-11-19; M742 corrected, preregister before implementation)\n\n"
        b"1. Audit M718 delayed-resolution prototype, exact toy oracle, and Scrabble timeout cause; inspect only source/results, not any forbidden M718 fixture values.\n"
        b"2. Define a mechanism materially distinct from EX-242 UCB-ISMCTS and M718's unmodified timed-out probe.\n"
        b"3. Preregister exact toy parity, Scrabble state/runtime feasibility, and a fresh competitive test before code changes or seed reservation.\n"
        b"4. Preserve EX-182 official promotion criteria, M739 exclusions, and next fresh Macondo seed 20297080.\n"
    )
    next_actions.write_bytes(actions)
    print("EX-242 audit recorded; initial M742 route superseded before preregistration")


if __name__ == "__main__":
    main()
