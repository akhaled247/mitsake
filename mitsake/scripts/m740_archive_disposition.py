"""Append the M740 fixture disposition and route M741 without rewriting legacy logs."""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault"
EXPERIMENTS = VAULT / "experiments"

ENTRIES = {
    ROOT / "docs" / "plan" / "benchmark-seeds.md": "\n\n**M740 fixture retirement (2026-11-19):** Retire the one-shot local fixture seed 7400001 after it yielded no eligible registered low-bag root. No replacement. Proposed local source frame 7400201-7401400 was never reserved or invoked. No Macondo target seed was used; next fresh remains 20297080. See M-740 disposition and seed-retirement record.\n",
    VAULT / "EXPERIMENT_REGISTRY.md": "\n| M-740 | QD heldout champion-action regret discovery | Root candidate generation/action support (registered; infrastructure-only disposition) | **FIXTURE_INFEASIBLE / HYPOTHESIS UNTESTED.** Tier1 passed 5 tests; one-shot fixture 7400001 yielded no eligible root; no exact values or source frame. Retire fixture seed without replacement. | `experiments/M-740_disposition.md`, Tier1/fixture artifacts, reservation and seed retirement |\n| M-741 | Event-keyed common-random-world rollout coupling | Compute allocation, sampling, and metareasoning (preregistered; pre-implementation) | Hypothesis: stable event-keyed latent-world coupling lowers paired action-difference variance and fixed-budget simple regret with exact marginal parity. No source or Macondo seeds reserved. | `experiments/M-741_event_keyed_rollout_coupling_preregistration.md`, M740 three-family slate |\n",
    VAULT / "HYPOTHESES.md": "\n\n**H-M740 (Root candidate generation/action support; no family-streak change):** Fresh MAP-Elites counterexample enrichment was not evaluated. The one-shot fixture seed did not produce an eligible low-bag public root; no regret values, source cohort, or strength evidence exist. Retire the fixture seed; do not invoke the M740 source frame. A deterministic-fixture hypothesis is registered separately as M741.\n\n**H-M741 (Compute allocation/sampling/metareasoning; preregistered):** Event-keyed coupling of public-conditional hidden-rack/bag worlds and stochastic reply events will create positively correlated action-return samples, reducing paired-difference variance and fixed-budget simple regret while preserving exact arm marginals. This is untested. M373's empty-bag cohort had no hidden-rack uncertainty; M674 did not isolate event-key semantics. See M741 preregistration.\n",
    VAULT / "DECISION_LOG.md": "\n\n**2026-11-19 - M740 disposition / M741 route:** M740 Tier1 passed five quota/archive tests. Its one-shot low-bag fixture seed 7400001 yielded no eligible public root; no exact regret/value computation ran and the preregistered rule forbids replacement. Retire 7400001. Source frame 7400201-7401400 was never reserved or invoked. This is fixture infeasibility, not an algorithm result; Root-family streak is unchanged. After a three-family slate, select M741 event-keyed common-random-world coupling under Compute allocation. First construct deterministic exact low-bag fixtures and prove marginal parity; no source or Macondo seeds are reserved. Champion/defaults and official gates remain unchanged.\n",
    VAULT / "SESSION_LOG.md": "\n\n**2026-11-19 M740 fixture disposition:** Tier1 passed 5 focused tests. The one-shot registered fixture seed 7400001 produced no root meeting low-bag, hidden-world, and legal-play bounds. No regret/score values were retained; exact search and source collection did not run. Retire 7400001 without replacement. M740 source frame 7400201-7401400 remains unreserved and unused. Infrastructure-only failure; no hypothesis/strength inference and no champion/default change. Three-family slate selects M741 event-keyed common-random-world coupling.\n",
    VAULT / "RESEARCH_INDEX.md": "\n- **M740 disposition:** One-shot fixture infeasible; no QD mechanism values or source cohort. Retire fixture seed 7400001, no replacement; proposed source frame unused. Family streak unchanged. See `experiments/M-740_disposition.md`.\n- **M741 selected and preregistered:** Compute-allocation family; event-keyed common-random-world coupling versus independent and ordinary shared-sequential streams, with exact marginal parity and simple-regret gates. No seeds reserved. See M740 slate and M741 preregistration.\n",
    VAULT / "CURRENT_STATE.md": "\n\n## Current NWL23 mission state (2026-11-19; M740 disposed / M741 preregistered)\n\nChampion `champion-guarded-legacy-depth1`, production defaults, official Macondo ladder, and promotion criteria are unchanged. M740's single fixture seed 7400001 produced no eligible low-bag root; no exact values or source roots were generated. Retire 7400001 with no replacement; source frame 7400201-7401400 remains unused/unreserved. This infrastructure-only failure does not change the family streak. M741 is preregistered in Compute allocation: test event-keyed common-random-world coupling using deterministic exact fixtures. No source or Macondo seeds are reserved. See `AGENT_CURRENT.md` and the M740/M741 checkpoint.\n",
}

MARKERS = {
    "benchmark-seeds.md": b"M740 fixture retirement",
    "EXPERIMENT_REGISTRY.md": b"| M-740 | QD heldout",
    "HYPOTHESES.md": b"H-M740 (Root candidate",
    "DECISION_LOG.md": b"M740 disposition / M741 route",
    "SESSION_LOG.md": b"M740 fixture disposition",
    "RESEARCH_INDEX.md": b"M740 disposition:** One-shot",
    "CURRENT_STATE.md": b"Current NWL23 mission state (2026-11-19; M740 disposed",
}


def append_once(path: Path, marker: bytes, entry: str) -> None:
    data = path.read_bytes()
    if marker in data[-8000:]:
        raise SystemExit(f"refusing duplicate disposition append: {path}")
    with path.open("ab") as stream:
        stream.write(entry.encode("utf-8"))
        stream.flush()
        os.fsync(stream.fileno())


def replace_once(path: Path, old: bytes, new: bytes) -> None:
    data = path.read_bytes()
    if new in data[:12000]:
        return
    if data.count(old) != 1:
        raise SystemExit(f"expected one active route block in {path}; found {data.count(old)}")
    path.write_bytes(data.replace(old, new, 1))


def main() -> None:
    for path, entry in ENTRIES.items():
        append_once(path, MARKERS[path.name], entry)

    current = (
        b"**Current route (2026-11-19; M740 disposed / M741 preregistered):** Champion/defaults unchanged. "
        b"M739's conditional-logit model failed development (-0.45495 nats/choice; descriptive game-cluster CI "
        b"[-0.55699,-0.35904]); confirmation was not collected. Retire used 20297000-20297039 and unused "
        b"20297040-20297079; next fresh Macondo seed 20297080. M740's low-bag fixture seed 7400001 yielded no "
        b"eligible root; retire without replacement. No values were computed and no source frame was reserved. "
        b"This infrastructure-only failure does not change the family streak. M741 preregisters event-keyed "
        b"common-random-world coupling with exact marginal parity and fixed-budget regret gates. No source or "
        b"Macondo seeds are reserved. See M740 disposition, M740 three-family slate, M741 preregistration, "
        b"and `session_checkpoints/2026-11-19-m740-disposition-m741-route.md`.\n\n"
        b"```text\n"
        b"LOOP|initiative=NWL23-MACONDO-ELITE|phase=M741_EVENT_KEYED_ROLLOUT_COUPLING|status=PREREGISTERED_PRE_IMPLEMENTATION|open_tasks=1|blocked=none|next=IMPLEMENT_M741_DETERMINISTIC_EXACT_FIXTURES_AND_MARGINAL_PARITY|last_slice=M740_FIXTURE_DISPOSITION_THREE_FAMILY_SLATE|last_gate=M740_TIER1_PASS_TIER2_FIXTURE_INFEASIBLE|family_streak=Search_structure_endgame:2->Opponent_action_reply:1->Root_candidate_generation:1->Compute_allocation:1\n"
        b"```"
    )
    old_agent = Path(VAULT / "AGENT_CURRENT.md").read_bytes().split(b"\n\n**Superseded M703", 1)[0]
    replace_once(VAULT / "AGENT_CURRENT.md", old_agent, current)

    todo = ROOT / "tasks" / "todo.md"
    todo_bytes = todo.read_bytes()
    loop_start = todo_bytes.index(b"**Current route (2026-11-19; M739 disposed / M740 preregistered):**")
    loop_end = todo_bytes.index(b"```", todo_bytes.index(b"```text", loop_start) + 7) + 3
    todo_block = todo_bytes[loop_start:loop_end]
    route = current.replace(b"'s", b"'s")
    replace_once(todo, todo_block, route)

    plan = ROOT / "tasks" / "plan.md"
    plan_bytes = plan.read_bytes()
    plan_end = plan_bytes.index(b"**Current checkpoint (2026-11-17; M728):**")
    plan_block = plan_bytes[:plan_end].rstrip(b"\r\n")
    replace_once(plan, plan_block, current + b"\r\n\r\n")

    next_actions = VAULT / "NEXT_ACTIONS.md"
    next_data = next_actions.read_bytes()
    heading = b"## Current NWL23 next action (2026-11-19; authoritative over legacy ENABLE actions)"
    if heading in next_data:
        start = next_data.index(heading)
        next_data = next_data[:start]
    else:
        next_data += b"\n\n"
    next_data += (
        b"## Current NWL23 next action (2026-11-19; M741 authoritative over legacy ENABLE actions)\n\n"
        b"1. Implement deterministic, handcrafted legal NWL23 low-bag fixtures with exact hidden-rack/bag-world enumeration.\n"
        b"2. Implement event-keyed world and stochastic-event streams; add exact marginal, legal-move, tile-conservation, and public-state-invariance tests.\n"
        b"3. Freeze fixture/source hashes before computing any M741 rollout covariance or regret values. No seeds or Macondo data are reserved.\n"
        b"4. Run only the preregistered Tier1 then Tier2 gates; stop if fixture feasibility, marginal parity, or resource caps fail.\n"
        b"5. Keep champion/defaults and promotion criteria unchanged; exclude M738 roots/events and M739 labels.\n"
    )
    next_actions.write_bytes(next_data)

    print("M740 disposition archived; M741 route updated")


if __name__ == "__main__":
    main()
