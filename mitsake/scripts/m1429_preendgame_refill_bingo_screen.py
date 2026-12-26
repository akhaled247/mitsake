"""Outcome-blind common-world screen of pre-endgame afterstate bingo potential."""

from __future__ import annotations

import collections
import hashlib
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.board import Board  # noqa: E402
from scrabble_engine.evaluate import equity, remaining_letters  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.moves import notation, tie_key  # noqa: E402
from scrabble_engine.native_bridge import native_list_plays  # noqa: E402
from scrabble_engine.tiles import Tile  # noqa: E402

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TURNS_PATH = EXP / "M1372_main.turns.jsonl"
SEED = 14290001
WORLDS = 128
TRAIN_WORLDS = 64
TOP_STATIC = 8
LEGAL_HOLDOUT_WORLDS = 64


def board_from_view(grid: list[list[str | None]]) -> Board:
    board = Board()
    for r, row in enumerate(grid):
        for c, token in enumerate(row):
            if token is not None:
                face = str(token)
                board.place(r, c, Tile(face.upper(), face.islower()))
    return board


def is_bingo_anagram(tokens: list[str], signatures: set[str]) -> bool:
    if len(tokens) != 7:
        return False
    letters = [x for x in tokens if x != "?"]
    blanks = 7 - len(letters)
    base = "".join(sorted(letters))
    if blanks == 0:
        return base in signatures
    if blanks == 1:
        return any("".join(sorted(base + chr(65 + i))) in signatures for i in range(26))
    if blanks == 2:
        for i in range(26):
            for j in range(i, 26):
                if "".join(sorted(base + chr(65 + i) + chr(65 + j))) in signatures:
                    return True
    return False


def physical_unseen(unseen: dict[str, int]) -> list[str]:
    return [tile for tile, count in sorted(unseen.items()) for _ in range(int(count))]


def one_root(row: dict, lex: Lexicon, signatures: set[str], rng: random.Random) -> dict | None:
    view = row["public_view_before"]
    board = board_from_view(view["board"])
    rack = [Tile(x.upper(), x == "?") for x in view["rack"]]
    legal = native_list_plays(board, rack, lex)
    chosen_key = row.get("move_notation", "")
    chosen = next((m for m in legal if notation(board, m) == chosen_key), None)
    if chosen is None or chosen.kind != "play" or not chosen.placements:
        return None

    static_ranked = sorted(
        legal,
        key=lambda m: (equity(board, rack, m, lexicon_name="NWL23"), m.score, tie_key(m)),
        reverse=True,
    )[:TOP_STATIC]
    static_equity = {
        notation(board, m): equity(board, rack, m, lexicon_name="NWL23") for m in static_ranked
    }
    candidates = list(static_ranked)
    chosen_id = notation(board, chosen)
    if all(notation(board, m) != chosen_id for m in candidates):
        candidates.append(chosen)
    cand_ids = [notation(board, m) for m in candidates]
    if len(cand_ids) != len(set(cand_ids)):
        raise RuntimeError("duplicate candidate notation")

    unseen = physical_unseen(view["unseen"])
    opp_size = int(view["opponent_rack_size"])
    bag_size = int(view["bag_count"])
    if len(unseen) != opp_size + bag_size:
        raise RuntimeError("public unseen count does not equal opponent rack plus bag")

    leaves: dict[str, list[str]] = {}
    placements_by_id = {}
    for m in candidates:
        mid = notation(board, m)
        leaves[mid] = remaining_letters(rack, m.placements)
        placements_by_id[mid] = m.placements

    values = {mid: [] for mid in cand_ids}
    refill_streams = []
    root_seed = (SEED ^ (int(row["seed"]) << 12) ^ int(row["turn_index"])) & 0xFFFFFFFFFFFFFFFF
    world_rng = random.Random(root_seed)
    for _ in range(WORLDS):
        hidden = unseen.copy()
        world_rng.shuffle(hidden)
        refill_stream = hidden[opp_size:]
        refill_streams.append(refill_stream)
        for mid in cand_ids:
            k = len(placements_by_id[mid])
            draw_count = min(k, len(refill_stream))
            filled = leaves[mid] + refill_stream[:draw_count]
            values[mid].append(1.0 if is_bingo_anagram(filled, signatures) else 0.0)

    chosen_values = values[chosen_id]
    train_rates = {mid: sum(xs[:TRAIN_WORLDS]) / TRAIN_WORLDS for mid, xs in values.items()}
    selected_alt = max(cand_ids, key=lambda mid: (train_rates[mid], -cand_ids.index(mid)))
    chosen_equity = static_equity[chosen_id]
    nonregressing = [mid for mid in cand_ids if static_equity[mid] + 1e-9 >= chosen_equity]
    constrained_alt = max(nonregressing, key=lambda mid: (train_rates[mid], -cand_ids.index(mid)))
    heldout_delta = (
        sum(values[selected_alt][TRAIN_WORLDS:]) - sum(chosen_values[TRAIN_WORLDS:])
    ) / (WORLDS - TRAIN_WORLDS)
    static_top = notation(board, static_ranked[0])
    legal_rates = {}
    for mid in dict.fromkeys((chosen_id, selected_alt, constrained_alt)):
        move = next(m for m in candidates if notation(board, m) == mid)
        after = board.copy()
        for p in move.placements:
            after.place(p.row, p.col, Tile(p.letter, p.is_blank))
        hits = 0
        eligible_legal = 0
        for world_i in range(TRAIN_WORLDS, TRAIN_WORLDS + LEGAL_HOLDOUT_WORLDS):
            draw_count = min(len(move.placements), len(refill_streams[world_i]))
            filled = leaves[mid] + refill_streams[world_i][:draw_count]
            if len(filled) != 7:
                continue
            eligible_legal += 1
            after_rack = [Tile(x.upper(), x == "?") for x in filled]
            if any(len(m.placements) == 7 for m in native_list_plays(after, after_rack, lex)):
                hits += 1
        legal_rates[mid] = hits / eligible_legal if eligible_legal else 0.0
    return {
        "seed": int(row["seed"]),
        "game_index": int(row["game_index"]),
        "turn_index": int(row["turn_index"]),
        "candidate_count": len(cand_ids),
        "chosen_static_rank": next(
            (i + 1 for i, m in enumerate(static_ranked) if notation(board, m) == chosen_id),
            None,
        ),
        "selected_alt_static_rank": next(
            (i + 1 for i, m in enumerate(static_ranked) if notation(board, m) == selected_alt),
            None,
        ),
        "selected_alt_static_equity_delta_vs_actual": static_equity[selected_alt] - chosen_equity,
        "selected_alt_score_delta_vs_actual": next(m.score for m in candidates if notation(board, m) == selected_alt) - chosen.score,
        "chosen_train_rate": train_rates[chosen_id],
        "best_train_candidate_is_chosen": selected_alt == chosen_id,
        "heldout_delta": heldout_delta,
        "chosen_heldout_rate": sum(chosen_values[TRAIN_WORLDS:]) / (WORLDS - TRAIN_WORLDS),
        "selected_alt_heldout_rate": sum(values[selected_alt][TRAIN_WORLDS:]) / (WORLDS - TRAIN_WORLDS),
        "legal_bingo_actual_holdout_rate": legal_rates[chosen_id],
        "legal_bingo_selected_alt_holdout_rate": legal_rates[selected_alt],
        "legal_bingo_heldout_delta": legal_rates[selected_alt] - legal_rates[chosen_id],
        "selected_alt_is_static_top": selected_alt == static_top,
        "nonregressing_candidate_is_actual": constrained_alt == chosen_id,
        "nonregressing_candidate_static_equity_delta_vs_actual": static_equity[constrained_alt] - chosen_equity,
        "nonregressing_candidate_heldout_anagram_delta": (
            sum(values[constrained_alt][TRAIN_WORLDS:]) - sum(chosen_values[TRAIN_WORLDS:])
        ) / (WORLDS - TRAIN_WORLDS),
        "nonregressing_candidate_legal_bingo_delta": legal_rates[constrained_alt] - legal_rates[chosen_id],
    }


def main() -> None:
    lex_path = default_lexicon_path()
    lex = Lexicon(lex_path.read_text(encoding="utf-8").splitlines(), name="NWL23", path=str(lex_path))
    signatures = {"".join(sorted(word)) for word in lex.words if len(word) == 7}
    eligible = []
    ordinal = 0
    with TURNS_PATH.open(encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            if (
                row.get("agent_id") == "search"
                and row.get("move_kind") == "play"
                and 1 <= int(row.get("bag_count_before", -1)) <= 14
            ):
                if ordinal % 8 == 0:
                    eligible.append(row)
                ordinal += 1

    rng = random.Random(SEED)
    roots = []
    for i, row in enumerate(eligible):
        result = one_root(row, lex, signatures, rng)
        if result is not None:
            roots.append(result)
        if (i + 1) % 20 == 0:
            print(f"processed {i + 1}/{len(eligible)} sampled roots", flush=True)

    by_seed = collections.defaultdict(list)
    for row in roots:
        by_seed[row["seed"]].append(row["heldout_delta"])
    cluster_means = [sum(v) / len(v) for v in by_seed.values()]
    legal_by_seed = collections.defaultdict(list)
    for row in roots:
        legal_by_seed[row["seed"]].append(row["legal_bingo_heldout_delta"])
    legal_cluster_means = [sum(v) / len(v) for v in legal_by_seed.values()]
    nonreg_by_seed = collections.defaultdict(list)
    for row in roots:
        nonreg_by_seed[row["seed"]].append(row["nonregressing_candidate_legal_bingo_delta"])
    nonreg_cluster_means = [sum(v) / len(v) for v in nonreg_by_seed.values()]
    bootstrap_rng = random.Random(SEED + 1)
    boot = []
    if cluster_means:
        for _ in range(20000):
            draw = [bootstrap_rng.choice(cluster_means) for _ in cluster_means]
            boot.append(sum(draw) / len(draw))
        boot.sort()
    qlo = boot[int(0.025 * (len(boot) - 1))] if boot else None
    qhi = boot[int(0.975 * (len(boot) - 1))] if boot else None
    legal_boot = []
    if legal_cluster_means:
        for _ in range(20000):
            draw = [bootstrap_rng.choice(legal_cluster_means) for _ in legal_cluster_means]
            legal_boot.append(sum(draw) / len(draw))
        legal_boot.sort()
    legal_qlo = legal_boot[int(0.025 * (len(legal_boot) - 1))] if legal_boot else None
    legal_qhi = legal_boot[int(0.975 * (len(legal_boot) - 1))] if legal_boot else None
    nonreg_boot = []
    if nonreg_cluster_means:
        for _ in range(20000):
            draw = [bootstrap_rng.choice(nonreg_cluster_means) for _ in nonreg_cluster_means]
            nonreg_boot.append(sum(draw) / len(draw))
        nonreg_boot.sort()
    nonreg_qlo = nonreg_boot[int(0.025 * (len(nonreg_boot) - 1))] if nonreg_boot else None
    nonreg_qhi = nonreg_boot[int(0.975 * (len(nonreg_boot) - 1))] if nonreg_boot else None
    result = {
        "experiment": "M1429",
        "stage": "outcome_blind_common_refill_bingo_anagram_screen",
        "source_experiment": "M1372 public Search decisions; outcome fields not read",
        "inputs_sha256": {
            "turns": hashlib.sha256(TURNS_PATH.read_bytes()).hexdigest(),
            "lexicon": hashlib.sha256(lex_path.read_bytes()).hexdigest(),
        },
        "selection": "every 8th eligible Search play with public bag count 1..14, stream order",
        "eligible_turns": ordinal,
        "sampled_roots": len(roots),
        "worlds_per_root": WORLDS,
        "common_worlds_split": {"train": TRAIN_WORLDS, "heldout": WORLDS - TRAIN_WORLDS},
        "legal_bingo_validation": f"first {LEGAL_HOLDOUT_WORLDS} heldout worlds; native NWL23 board-legal generator; same train-selected alternative",
        "candidate_set": f"top {TOP_STATIC} static-equity legal plays plus actual Search play if absent",
        "estimand": "heldout change in probability that the post-play, post-refill rack is a 7-letter NWL23 anagram; board legality and opponent reply intentionally omitted",
        "mean_heldout_delta_selected_candidate_minus_actual": (
            sum(row["heldout_delta"] for row in roots) / len(roots) if roots else None
        ),
        "cluster_bootstrap_95_ci": [qlo, qhi],
        "mean_legal_bingo_delta_selected_candidate_minus_actual": (
            sum(row["legal_bingo_heldout_delta"] for row in roots) / len(roots) if roots else None
        ),
        "legal_bingo_cluster_bootstrap_95_ci": [legal_qlo, legal_qhi],
        "mean_nonregressing_legal_bingo_delta": (
            sum(row["nonregressing_candidate_legal_bingo_delta"] for row in roots) / len(roots) if roots else None
        ),
        "nonregressing_legal_bingo_cluster_bootstrap_95_ci": [nonreg_qlo, nonreg_qhi],
        "roots_with_nonregressing_candidate_higher_heldout_anagram_rate": sum(
            r["nonregressing_candidate_heldout_anagram_delta"] > 0 for r in roots
        ),
        "roots_with_nonregressing_candidate_better_heldout_legal_rate": sum(
            r["nonregressing_candidate_legal_bingo_delta"] > 0 for r in roots
        ),
        "roots_best_train_candidate_is_actual": sum(r["best_train_candidate_is_chosen"] for r in roots),
        "roots_actual_static_rank_missing_from_top8": sum(r["chosen_static_rank"] is None for r in roots),
        "per_root": roots,
    }
    out = EXP / "M1429_results.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "per_root"}, indent=2))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
