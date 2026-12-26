"""Outcome-blind nonregressing action screen using validated reply-threat probability."""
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

from scrabble_engine.board import Board  # noqa: E402
from scrabble_engine.evaluate import equity, tie_key  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.moves import notation  # noqa: E402
from scrabble_engine.native_bridge import native_list_plays, native_max_play_score  # noqa: E402
from scrabble_engine.tiles import Tile  # noqa: E402

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PANEL_PATH = EXP / "M1372_main.panel.json"
TURNS_PATH = EXP / "M1372_main.turns.jsonl"
PREREG = EXP / "M1435_reply_threat_action_screen_preregistration.md"
WORLDS, TRAIN, BOOT_SEED = 32, 16, 14350001


def main() -> None:
    if not PREREG.is_file():
        raise FileNotFoundError(PREREG)
    panel = json.loads(PANEL_PATH.read_text(encoding="utf-8"))
    cluster = {int(g["index"]): int(g["pairing_key"]) for g in panel["games_detail"]}
    lex_path = default_lexicon_path()
    lex = Lexicon(lex_path.read_text(encoding="utf-8").splitlines(), name="NWL23", path=str(lex_path))
    roots, eligible = [], 0
    with TURNS_PATH.open(encoding="utf-8") as f:
        for line in f:
            a = json.loads(line)
            if (a.get("agent_id") != "search" or a.get("move_kind") != "play"
                    or not 1 <= int(a.get("bag_count_before", -1)) <= 14):
                continue
            if eligible % 8 != 0:
                eligible += 1
                continue
            eligible += 1
            view = a["public_view_before"]
            board = Board()
            for rr, row in enumerate(view["board"]):
                for cc, token in enumerate(row):
                    if token is not None:
                        text = str(token)
                        board.place(rr, cc, Tile(text.upper(), text.islower()))
            rack = [Tile(x.upper(), x == "?") for x in view["rack"]]
            legal = native_list_plays(board, rack, lex)
            baseline = next((m for m in legal if notation(board, m) == a.get("move_notation")), None)
            if baseline is None:
                raise RuntimeError(f"M1372 Search action replay mismatch at turn {a['turn_index']}")
            ranked = sorted(
                [(equity(board, rack, m, lexicon_name="NWL23"), m) for m in legal],
                key=lambda x: (x[0], x[1].score, tie_key(x[1])), reverse=True,
            )[:8]
            base_eq = equity(board, rack, baseline, lexicon_name="NWL23")
            candidates = [(val, m) for val, m in ranked if val + 1e-9 >= base_eq]
            base_id = notation(board, baseline)
            if all(notation(board, m) != base_id for _, m in candidates):
                candidates.append((base_eq, baseline))
            candidates.sort(key=lambda x: (x[0], x[1].score, tie_key(x[1])), reverse=True)
            ids = [notation(board, m) for _, m in candidates]
            if len(ids) != len(set(ids)):
                raise RuntimeError("duplicate candidate in M1435")
            unseen = [t for t, count in sorted(view["unseen"].items()) for _ in range(int(count))]
            opp_size, bag = int(view["opponent_rack_size"]), int(view["bag_count"])
            if len(unseen) != opp_size + bag:
                raise RuntimeError("M1435 public unseen inventory mismatch")
            afterboards = {}
            for _, move in candidates:
                after = board.copy()
                for p in move.placements:
                    after.place(p.row, p.col, Tile(p.letter, p.is_blank))
                afterboards[notation(board, move)] = after
            threat = {mid: [] for mid in ids}
            maxscores = {mid: [] for mid in ids}
            rng = random.Random((int(a["seed"]) << 20) ^ int(a["turn_index"]) ^ BOOT_SEED)
            for _ in range(WORLDS):
                rack_tokens = rng.sample(unseen, opp_size)
                opp_rack = [Tile(t, t == "?") for t in rack_tokens]
                for mid in ids:
                    score = float(native_max_play_score(afterboards[mid], opp_rack, lex).max_score)
                    maxscores[mid].append(score)
                    threat[mid].append(float(score >= 50))
            rates = {mid: sum(threat[mid][:TRAIN]) / TRAIN for mid in ids}
            best_id = min(ids, key=lambda mid: (rates[mid], ids.index(mid)))
            if rates[best_id] >= rates[base_id]:
                best_id = base_id
            held_delta = statistics.mean(threat[best_id][TRAIN:] ) - statistics.mean(threat[base_id][TRAIN:])
            max_delta = statistics.mean(maxscores[best_id][TRAIN:]) - statistics.mean(maxscores[base_id][TRAIN:])
            best_eq = next(val for val, m in candidates if notation(board, m) == best_id)
            roots.append({
                "seed": int(a["seed"]), "pairing_key": cluster[int(a["game_index"])],
                "game_index": int(a["game_index"]), "turn_index": int(a["turn_index"]),
                "candidate_count": len(candidates), "changed": best_id != base_id,
                "chosen_static_equity_delta": best_eq - base_eq,
                "train_threat_delta": rates[best_id] - rates[base_id],
                "heldout_threat_delta": held_delta,
                "heldout_max_score_delta": max_delta,
            })

    clusters = collections.defaultdict(list)
    for row in roots:
        clusters[row["pairing_key"]].append(row["heldout_threat_delta"])
    values = [statistics.mean(v) for v in clusters.values()]
    rng = random.Random(BOOT_SEED + 1)
    boot = sorted(statistics.mean(rng.choice(values) for _ in values) for _ in range(20_000))
    ci = [boot[int(.025 * (len(boot)-1))], boot[int(.975 * (len(boot)-1))]]
    changed = sum(r["changed"] for r in roots)
    mean_delta = statistics.mean(r["heldout_threat_delta"] for r in roots)
    result = {
        "experiment": "M1435", "stage": "outcome_blind_action_screen_complete",
        "preregistration": PREREG.name,
        "input_sha256": {"panel": hashlib.sha256(PANEL_PATH.read_bytes()).hexdigest(),
                         "turns": hashlib.sha256(TURNS_PATH.read_bytes()).hexdigest(),
                         "lexicon": hashlib.sha256(lex_path.read_bytes()).hexdigest()},
        "eligible_turns": eligible, "sampled_roots": len(roots),
        "pairing_clusters": len(clusters), "worlds_per_root": WORLDS,
        "training_worlds": TRAIN, "changed": changed,
        "mean_heldout_threat_delta_candidate_minus_baseline": mean_delta,
        "pairing_cluster_bootstrap_ci95": ci,
        "mean_heldout_maxscore_delta": statistics.mean(r["heldout_max_score_delta"] for r in roots),
        "mean_static_equity_delta": statistics.mean(r["chosen_static_equity_delta"] for r in roots),
        "registered_gate": {"changed_at_least_6": changed >= 6,
                            "mean_threat_delta_le_minus_0_03": mean_delta <= -.03,
                            "ci_upper_below_zero": ci[1] < 0},
        "records": roots,
        "outcome_fields_read": False,
        "strength_inference_permitted": False,
    }
    out = EXP / "M1435_results.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "records"}, indent=2))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
