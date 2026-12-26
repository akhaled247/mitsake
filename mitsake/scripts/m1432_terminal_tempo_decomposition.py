"""M1432: replay locked M1430 branches and decompose terminal tempo."""
from __future__ import annotations

import collections
import hashlib
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))

import m1430_bingo_afterstate_terminal_screen as m1430  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
LOCK = EXP / "M1430_actions_locked.json"
RESULT = EXP / "M1430_results.json"


def main() -> None:
    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    prior = json.loads(RESULT.read_text(encoding="utf-8"))
    locked = {int(r["seed"]): r for r in lock["roots"]}
    prior_rows = {int(r["seed"]): r for r in prior["rows"]}
    lex_path = default_lexicon_path()
    lex = Lexicon(lex_path.read_text(encoding="utf-8").splitlines(), name="NWL23", path=str(lex_path))
    signatures = {"".join(sorted(w)) for w in lex.words if len(w) == 7}
    rows = []
    for seed in sorted(locked):
        r = m1430.make_root(seed, lex, signatures)
        board = r["game"].public_view().board
        old = locked[seed]
        if (m1430.action_id(board, r["baseline"]) != old["baseline_action"]
                or m1430.action_id(board, r["candidate"]) != old["candidate_action"]
                or r["root_hash"] != old["root_hash"]):
            raise RuntimeError(f"M1430 root/action replay mismatch at {seed}")
        branches = {}
        for name, move in (("baseline", r["baseline"]), ("candidate", r["candidate"])):
            game = m1430.copy_game(r["game"], lex)
            game.apply(move)
            m1430.finish(game, r["ply"], r["style"], r["continuation_rng_state"], lex)
            tail = game.history[r["ply"]:]
            branches[name] = {
                "end_reason": game.end_reason,
                "terminal_turns_from_root": len(tail),
                "terminal_actor": tail[-1]["player"] if tail else None,
                "terminal_rackout_actor": tail[-1]["player"] if game.end_reason == "playout" and tail else None,
                "bag_after_root": max(0, int(r["bag"]) - len(move.placements)),
                "root_tiles_played": len(move.placements),
                "root_score": int(move.score),
                "final_margin_actor": int(game.scores[r["actor"]] - game.scores[1-r["actor"]]),
            }
        rows.append({"seed": seed, "changed": bool(old["changed"]), "root_actor": r["actor"], **branches})

    changed = [r for r in rows if r["changed"]]
    end_transitions = collections.Counter(
        f"{r['baseline']['end_reason']}->{r['candidate']['end_reason']}" for r in changed
    )
    rackout_actor = collections.Counter(
        f"{r['baseline']['terminal_rackout_actor']}->{r['candidate']['terminal_rackout_actor']}"
        for r in changed
    )
    relative_rackout = collections.Counter(
        f"{'self' if r['baseline']['terminal_rackout_actor'] == r['root_actor'] else 'opponent'}->"
        f"{'self' if r['candidate']['terminal_rackout_actor'] == r['root_actor'] else 'opponent'}"
        for r in changed
    )
    result = {
        "experiment": "M1432", "stage": "locked_branch_terminal_tempo_decomposition",
        "source": "all 80 pre-outcome M1430 action locks; terminal labels are M1430's already-opened outcomes",
        "input_lock_sha256": hashlib.sha256(LOCK.read_bytes()).hexdigest(),
        "roots": len(rows), "changed_roots": len(changed),
        "changed_end_reason_transitions": dict(end_transitions),
        "changed_rackout_actor_transitions": dict(rackout_actor),
        "changed_rackout_relative_to_root_actor": dict(relative_rackout),
        "mean_candidate_minus_baseline_tiles_played_at_root": statistics.mean(
            r["candidate"]["root_tiles_played"] - r["baseline"]["root_tiles_played"] for r in changed
        ) if changed else None,
        "mean_candidate_minus_baseline_terminal_turns": statistics.mean(
            r["candidate"]["terminal_turns_from_root"] - r["baseline"]["terminal_turns_from_root"] for r in changed
        ) if changed else None,
        "mean_candidate_minus_baseline_actor_margin": statistics.mean(
            r["candidate"]["final_margin_actor"] - r["baseline"]["final_margin_actor"] for r in changed
        ) if changed else None,
        "per_root": rows,
    }
    out = EXP / "M1432_results.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "per_root"}, indent=2))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
