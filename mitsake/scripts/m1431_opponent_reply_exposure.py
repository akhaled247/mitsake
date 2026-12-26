"""Outcome-blind public-rack estimate of immediate reply exposure for M1430 locked choices."""
from __future__ import annotations

import collections
import hashlib
import json
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))

import m1430_bingo_afterstate_terminal_screen as m1430  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.native_bridge import native_max_play_score  # noqa: E402
from scrabble_engine.tiles import Tile  # noqa: E402

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
LOCK = EXP / "M1430_actions_locked.json"
WORLDS = 64
SEED = 143100001


def after_board(board, move):
    out = board.copy()
    for p in move.placements:
        out.place(p.row, p.col, Tile(p.letter, p.is_blank))
    return out


def main() -> None:
    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    changed = [r for r in lock["roots"] if r["changed"]]
    lex_path = default_lexicon_path()
    lex = Lexicon(lex_path.read_text(encoding="utf-8").splitlines(), name="NWL23", path=str(lex_path))
    rows = []
    for locked in changed:
        root = m1430.make_root(int(locked["seed"]), lex,
                               {"".join(sorted(w)) for w in lex.words if len(w) == 7})
        board = root["game"].public_view().board
        base_id = m1430.action_id(board, root["baseline"])
        cand_id = m1430.action_id(board, root["candidate"])
        if base_id != locked["baseline_action"] or cand_id != locked["candidate_action"]:
            raise RuntimeError(f"M1430 locked action replay mismatch at {locked['seed']}")
        view = root["game"].public_view()
        unknown = [token for token, count in sorted(view.unseen.items()) for _ in range(int(count))]
        opponent_size = int(view.opponent_rack_size)
        base_board = after_board(board, root["baseline"])
        cand_board = after_board(board, root["candidate"])
        rng = random.Random(SEED ^ int(root["seed"]))
        base_scores, cand_scores, base_counts, cand_counts = [], [], [], []
        for _ in range(WORLDS):
            sample = rng.sample(unknown, opponent_size)
            opp_rack = [Tile(t, t == "?") for t in sample]
            b = native_max_play_score(base_board, opp_rack, lex)
            c = native_max_play_score(cand_board, opp_rack, lex)
            base_scores.append(float(b.max_score))
            cand_scores.append(float(c.max_score))
            base_counts.append(int(b.count))
            cand_counts.append(int(c.count))
        rows.append({
            "seed": int(root["seed"]), "worlds": WORLDS,
            "mean_baseline_max_reply_score": statistics.mean(base_scores),
            "mean_candidate_max_reply_score": statistics.mean(cand_scores),
            "candidate_minus_baseline": statistics.mean(c - b for b, c in zip(base_scores, cand_scores)),
            "candidate_higher_worlds": sum(c > b for b, c in zip(base_scores, cand_scores)),
            "candidate_lower_worlds": sum(c < b for b, c in zip(base_scores, cand_scores)),
            "candidate_equal_worlds": sum(c == b for b, c in zip(base_scores, cand_scores)),
            "mean_baseline_best_move_count": statistics.mean(base_counts),
            "mean_candidate_best_move_count": statistics.mean(cand_counts),
        })
    by_seed = [r["candidate_minus_baseline"] for r in rows]
    rng = random.Random(SEED + 1)
    boots = sorted(statistics.mean(rng.choice(by_seed) for _ in by_seed) for _ in range(20000))
    result = {
        "experiment": "M1431", "stage": "outcome_blind_public_opponent_reply_exposure",
        "source": "changed actions in M1430 all-action lock; M1430 outcome file was not read",
        "input_lock_sha256": hashlib.sha256(LOCK.read_bytes()).hexdigest(),
        "changed_roots": len(rows), "worlds_per_root": WORLDS,
        "sampling": "uniform opponent rack from public unseen tile multiset, common worlds for both root actions",
        "mean_candidate_minus_baseline_max_reply_score": statistics.mean(by_seed) if by_seed else None,
        "seed_cluster_bootstrap_95_ci": [boots[int(.025*(len(boots)-1))], boots[int(.975*(len(boots)-1))]] if boots else [None,None],
        "roots_candidate_exposes_higher_mean_reply": sum(x > 0 for x in by_seed),
        "roots_candidate_exposes_lower_mean_reply": sum(x < 0 for x in by_seed),
        "roots_equal_mean_reply": sum(x == 0 for x in by_seed),
        "per_root": rows,
        "strength_inference_permitted": False,
    }
    out = EXP / "M1431_results.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "per_root"}, indent=2))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
