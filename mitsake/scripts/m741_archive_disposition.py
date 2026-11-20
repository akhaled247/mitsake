"""Append M741 fixture-infeasible disposition and route M742 in byte-safe logs."""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault"
ENTRIES = {
    ROOT / "docs" / "plan" / "benchmark-seeds.md": "\n\n**M741 disposition (2026-11-19):** The six preregistered seedless canonical-deck rotations yielded five eligible low-bag public roots, below the frozen six-root quota. No root rows or values persisted; no algorithm evaluation or Macondo seeds. Rotations exhausted under amendment03; no replacement. Next fresh Macondo seed remains 20297080.\n",
    VAULT / "EXPERIMENT_REGISTRY.md": "\n| M-741 disposition | Event-keyed common-random-world coupling | Compute allocation/sampling (infrastructure-only) | **FIXTURE_INFEASIBLE; mechanism untested.** Ten primitive tests passed; deterministic fixture generator found 5/6 roots and discarded rows under the frozen gate. No rollout/exact values or strength evidence. | `experiments/M-741_disposition.md`, fixture/freeze/preflight artifacts |\n| M-742 selected | Time-bounded public-observation search in direct Macondo play | Search structure and endgame solving (pre-preregistration) | Three-family slate selects an anytime public-information search with native shared-frontier evaluation against the frozen champion. No implementation or seeds yet. | `experiments/M-741_post_disposition_three_family_slate.md` |\n",
    VAULT / "HYPOTHESES.md": "\n\n**H-M741 disposition (Compute allocation/sampling; no family-streak change):** Event-key primitives passed component tests, but the preregistered seedless six-rotation fixture gate produced only five eligible roots. No root rows, tile-marginal audit, rollout, covariance, regret, or strength result exists. Retire the fixed fixture ensemble; do not add rotations or seeds. The event-key mechanism remains untested.\n\n**H-M742 (Search structure; selected, not preregistered):** A deadline-bounded public-observation search with legal anytime incumbent and batched shared-frontier evaluation may improve full-game spread against Macondo over the frozen champion under matched decision clocks. M683's analogous local search was not evaluated due cohort feasibility; M736's batch kernel passed exact parity and speed feasibility. Test directly in fresh competitive games after interface/runtime audit.\n",
    VAULT / "DECISION_LOG.md": "\n\n**2026-11-19 - M741 fixture disposition / M742 route:** M741's primitive event-key tests passed 10/10, but its frozen seedless six-rotation fixture generator produced five eligible roots where six were required. No root rows, exact values, rollouts, covariance, regret, or Macondo seeds were retained/used. The fixed rotation set is retired with no addition. This is infrastructure-only; M739 remains the last substantive experiment (Opponent action/reply, streak 1). M740's similar fixture failure is also infrastructure-only; its registered Root family does not enter the substantive streak. The three-family slate selects M742 time-bounded public-observation Search in direct Macondo play. First audit M683/M736 interfaces and current opponent/clock configuration; preregister and freeze before implementation or seed reservation.\n",
    VAULT / "SESSION_LOG.md": "\n\n**2026-11-19 M741 disposition:** Event-key primitive unit check passed 10/10 in 0.17s. The frozen seedless fixture generator processed 192 plies across six fixed canonical-deck rotations and found five eligible public roots (bag sizes 1-3); it wrote no root rows because the required quota was six (two per bag size). No exact or rollout evaluation ran. No hidden rack, bag order, random seed, or Macondo seed was persisted/used. Do not add rotations or rerun for replacement roots. M741 is fixture-infrastructure failure, not a mechanism result. Correct family route remains M739 Opponent action/reply streak 1; M740/M741 do not advance/reset. M742 slate selects direct competitive evaluation of time-bounded public-observation search.\n",
    VAULT / "RESEARCH_INDEX.md": "\n- **M741 disposition:** Event-key primitive tests passed, but seedless fixture feasibility failed (5/6 roots); no algorithm values. Retire fixed rotations. Infrastructure-only, no streak change. See `experiments/M-741_disposition.md`.\n- **M742 selected:** Search-family public-observation anytime search in direct Macondo play, with native shared-frontier evaluation, after a three-family slate. Audit interfaces/configuration and preregister before implementation/seeds. No source or target seeds reserved.\n",
    VAULT / "CURRENT_STATE.md": "\n\n## Current NWL23 mission state (2026-11-19; M741 disposed / M742 selected)\n\nChampion `champion-guarded-legacy-depth1`, production defaults, official Macondo ladder, and promotion gates remain unchanged. M741's primitive event-key tests passed, but the six fixed deterministic trajectories yielded only five eligible roots against the required six. No root rows or rollout/exact values were persisted; no mechanism or strength conclusion follows. Retire the fixed trajectory set without additional rotations or seeds. M740 and M741 were both infrastructure-only, so the last substantive family remains M739 Opponent action/reply (streak 1). The post-M741 three-family slate selects M742 Search: time-bounded public-observation search with an anytime legal incumbent and native shared-frontier evaluation in direct Macondo games. No code change or seed reservation yet; next fresh Macondo seed remains 20297080. First audit M683/M736 and current clock/opponent interfaces, then preregister. See `AGENT_CURRENT.md` and the M741/M742 checkpoint.\n",
}
MARKERS = {
    "benchmark-seeds.md": b"M741 disposition (2026-11-19)",
    "EXPERIMENT_REGISTRY.md": b"| M-741 disposition | Event-keyed",
    "HYPOTHESES.md": b"H-M741 disposition (Compute allocation",
    "DECISION_LOG.md": b"M741 fixture disposition / M742 route",
    "SESSION_LOG.md": b"M741 disposition:** Event-key",
    "RESEARCH_INDEX.md": b"M741 disposition:** Event-key",
    "CURRENT_STATE.md": b"Current NWL23 mission state (2026-11-19; M741 disposed",
}


def append_once(path: Path, marker: bytes, entry: str) -> None:
    raw = path.read_bytes()
    if marker in raw[-9000:]:
        raise SystemExit(f"refusing duplicate append: {path}")
    with path.open("ab") as stream:
        stream.write(entry.encode("utf-8"))
        stream.flush()
        os.fsync(stream.fileno())


def replace_route(path: Path, route: bytes) -> None:
    data = path.read_bytes()
    if route in data[:12000]:
        return
    if path.name == "AGENT_CURRENT.md":
        old = data[:data.index(b"\n\n**Superseded M703")]
    elif path.name == "todo.md":
        start = data.index(b"**Current route (2026-11-19; M740 disposed / M741 Tier1 in progress):**")
        begin = data.index(b"```text", start)
        end = data.index(b"```", begin + 7) + 3
        old = data[start:end]
    else:
        old = data[:data.index(b"**Current checkpoint (2026-11-17; M728):**")].rstrip(b"\r\n")
    if data.count(old) != 1:
        raise SystemExit(f"expected one active route in {path}")
    new = route if path.name != "plan.md" else route + b"\r\n\r\n"
    path.write_bytes(data.replace(old, new, 1))


def main() -> None:
    for path, entry in ENTRIES.items():
        append_once(path, MARKERS[path.name], entry)

    route = (
        b"**Current route (2026-11-19; M740/M741 infrastructure dispositions / M742 selected):** Champion/defaults unchanged. "
        b"M739 conditional-logit prediction failed development (-0.45495 nats/choice; descriptive CI [-0.55699,-0.35904]); "
        b"confirmation was not collected. Retire M739 source/unused confirmation seeds; next fresh Macondo seed 20297080. "
        b"M740's single fixture and M741's six fixed seedless rotations failed their registered fixture quotas before "
        b"evaluating a decision mechanism; no value/strength results and no replacement fixtures. They do not advance or reset "
        b"the family streak; last substantive remains M739 Opponent action/reply (streak 1). M742 is selected from a "
        b"three-family slate: time-bounded public-observation search in direct Macondo play, with a legal anytime incumbent "
        b"and native shared-frontier evaluation. No code or seeds yet. Next audit M683/M736 interfaces and frozen "
        b"opponent/clock settings, then preregister. See M741 disposition/slate and `session_checkpoints/2026-11-19-m741-disposition-m742-route.md`.\n\n"
        b"```text\n"
        b"LOOP|initiative=NWL23-MACONDO-ELITE|phase=M742_PUBLIC_OBSERVATION_SEARCH_COMPETITIVE_SCREEN|status=SELECTED_PRE_PREREGISTRATION|open_tasks=1|blocked=none|next=AUDIT_M683_M736_INTEGRATION_AND_FROZEN_MACONDO_CLOCKS|last_slice=M741_FIXTURE_DISPOSITION_THREE_FAMILY_SLATE|last_gate=M741_PRIMITIVE_TESTS_PASS_FIXTURE_GATE_FAIL_5_OF_6|family_streak=Search_structure_endgame:2->Opponent_action_reply:1\n"
        b"```"
    )
    for path in (VAULT / "AGENT_CURRENT.md", ROOT / "tasks" / "todo.md", ROOT / "tasks" / "plan.md"):
        replace_route(path, route)

    next_actions = VAULT / "NEXT_ACTIONS.md"
    actions = next_actions.read_bytes()
    heading = b"## Current NWL23 next action (2026-11-19; M741 authoritative over legacy ENABLE actions)"
    if heading in actions:
        actions = actions[:actions.index(heading)]
    actions += (
        b"## Current NWL23 next action (2026-11-19; M742 selected, preregister before implementation)\n\n"
        b"1. Audit M683 public-information MCTS interfaces and M736 shared-frontier evaluator; confirm the exact algorithmic delta.\n"
        b"2. Verify current Macondo binary/version, HASTY/SIMMING configurations, official clock, Rust champion settings, and harness capability.\n"
        b"3. Preregister M742 as a direct competitive screen against the unchanged champion; define paired seats, fresh seeds, work/clock parity, and the existing promotion continuation gate.\n"
        b"4. Freeze source/config before integration or target-seed reservation. Do not use M683 roots, M738 data, or M739 labels.\n"
    )
    next_actions.write_bytes(actions)
    print("M741 disposition archived; M742 selected and routed for pre-registration audit")


if __name__ == "__main__":
    main()
