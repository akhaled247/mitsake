from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"))

import m1273_native_root_error_decomposition as source
from scrabble_engine.agents import _rank_search_candidates, diagnostic_shared_trial_racks
from scrabble_engine.native_bridge import pack_board_cells, pack_cross_masks
from scrabble_engine.tiles import Tile

OUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = OUT / "M1343_sibling_lane_reuse_preregistration.md"
RESULT = OUT / "M1343_sibling_lane_reuse_preflight.json"
SEED = 13430017
RACKS_PER_ROOT = 8
LEXICON_SHA256 = "fe303b9bee29cfe56415913e8c16bdc7c457631297bb1b74d242b16461dd540b"


def signature(board, cross, rack, horizontal: bool, fixed: int):
    cells = pack_board_cells(board)
    if horizontal:
        lane = tuple(cells[fixed * 15 + col] for col in range(15))
    else:
        lane = tuple(cells[row * 15 + fixed] for row in range(15))

    occupied = [(idx, cell) for idx, cell in enumerate(lane) if cell]
    anchors = []
    for idx, cell in enumerate(lane):
        if cell:
            continue
        row, col = (fixed, idx) if horizontal else (idx, fixed)
        adjacent = (
            (row > 0 and cells[(row - 1) * 15 + col] != 0)
            or (row < 14 and cells[(row + 1) * 15 + col] != 0)
            or (col > 0 and cells[row * 15 + col - 1] != 0)
            or (col < 14 and cells[row * 15 + col + 1] != 0)
        )
        if adjacent or not occupied and (row, col) == (7, 7):
            anchors.append(idx)

    cross_items = []
    cross_dir = 1 if horizontal else 0
    for idx, cell in enumerate(lane):
        if cell:
            continue
        row, col = (fixed, idx) if horizontal else (idx, fixed)
        cross_mask = int(cross[(row * 15 + col) * 2 + cross_dir])
        words = []
        if horizontal:
            up = row - 1
            while up >= 0 and cells[up * 15 + col]:
                words.append(cells[up * 15 + col])
                up -= 1
            words.reverse()
            down = row + 1
            while down < 15 and cells[down * 15 + col]:
                words.append(cells[down * 15 + col])
                down += 1
        else:
            left = col - 1
            while left >= 0 and cells[row * 15 + left]:
                words.append(cells[row * 15 + left])
                left -= 1
            words.reverse()
            right = col + 1
            while right < 15 and cells[row * 15 + right]:
                words.append(cells[row * 15 + right])
                right += 1
        cross_items.append((idx, cross_mask, tuple(words)))

    return (
        "maxscore-v1",
        LEXICON_SHA256,
        tuple(rack),
        horizontal,
        fixed,
        lane,
        tuple(anchors),
        tuple(cross_items),
    )


def board_after(view, move):
    board = view.board.copy()
    for placement in move.placements:
        board.place(
            placement.row,
            placement.col,
            Tile(placement.letter, placement.is_blank),
        )
    return board


def run():
    if not PREREG.is_file() or RESULT.exists():
        raise RuntimeError("preregistration missing or output already exists")
    started = time.perf_counter()
    positions, _hashes = source.collect_positions()
    selected = [p for phase in ("early", "middle", "late") for p in positions[phase]]
    records = []
    exact_total = 0
    potential_hits = 0
    weighted_total = 0
    weighted_hits = 0
    signature_ns = 0
    for position in selected:
        view = source.codec.parse_view(position["view"], source.get_cached_lexicon(source.default_lexicon_path()))
        moves = _rank_search_candidates(
            source.generate_plays(view.board, view.rack, view.lexicon),
            view,
            candidates=6,
            candidate_pool="equity",
        )
        if len(moves) != 6:
            raise RuntimeError("root did not yield exact six-action support")
        racks = diagnostic_shared_trial_racks(
            dict(view.unseen), view.opponent_rack_size, RACKS_PER_ROOT,
            SEED ^ (position["cluster"] << 16) ^ position["bag_count"],
        )
        # Count exact signatures per common hypothetical rack. Only duplicates
        # across different sibling boards are opportunities for this cache.
        siblings = [board_after(view, move) for move in moves]
        root_calls = root_hits = root_weighted_calls = root_weighted_hits = 0
        for rack in racks:
            seen: dict[tuple, tuple[int, int]] = {}
            for board_idx, board in enumerate(siblings):
                cross = pack_cross_masks(board, view.lexicon)
                for horizontal in (True, False):
                    for fixed in range(15):
                        t0 = time.perf_counter_ns()
                        sig = signature(board, cross, rack, horizontal, fixed)
                        signature_ns += time.perf_counter_ns() - t0
                        # Empty-anchor lanes are not called by the generator.
                        anchors = len(sig[6])
                        if not anchors:
                            continue
                        root_calls += 1
                        root_weighted_calls += anchors
                        previous = seen.get(sig)
                        if previous is None:
                            seen[sig] = (board_idx, anchors)
                        elif previous[0] != board_idx:
                            root_hits += 1
                            root_weighted_hits += min(previous[1], anchors)
        # Reverse sibling order independently: exact signature multiset and
        # hit count must stay invariant despite first-owner changes.
        reverse_seen = {}
        reverse_hits = 0
        for rack in racks:
            seen = {}
            for board_idx in reversed(range(len(siblings))):
                board = siblings[board_idx]
                cross = pack_cross_masks(board, view.lexicon)
                for horizontal in (True, False):
                    for fixed in range(15):
                        sig = signature(board, cross, rack, horizontal, fixed)
                        if not sig[6]:
                            continue
                        prior = seen.get(sig)
                        if prior is None:
                            seen[sig] = board_idx
                        elif prior != board_idx:
                            reverse_hits += 1
        if reverse_hits != root_hits:
            raise RuntimeError("sibling-order reversal changed exact hit count")
        exact_total += root_calls
        potential_hits += root_hits
        weighted_total += root_weighted_calls
        weighted_hits += root_weighted_hits
        records.append({
            "cluster": position["cluster"],
            "game_index": position["game_index"],
            "bag_count": position["bag_count"],
            "lane_calls": root_calls,
            "exact_cross_sibling_hits": root_hits,
            "anchor_weighted_calls": root_weighted_calls,
            "anchor_weighted_hits": root_weighted_hits,
            "reverse_order_hits": reverse_hits,
            "reply_rack_samples": len(racks),
        })
    result = {
        "experiment": "M1343",
        "stage": "outcome_blind_exact_sibling_lane_input_preflight",
        "strength_inference_permitted": False,
        "protocol_outcomes_read": False,
        "source_experiment": "M1273/M1126 public views; no M1254/1255 view overlap",
        "roots": len(records),
        "root_actions": 6,
        "common_reply_racks_per_root": RACKS_PER_ROOT,
        "lexicon_sha256": LEXICON_SHA256,
        "lane_calls": exact_total,
        "exact_cross_sibling_hits": potential_hits,
        "exact_hit_fraction": potential_hits / exact_total if exact_total else 0,
        "anchor_weighted_lane_calls": weighted_total,
        "anchor_weighted_hits": weighted_hits,
        "anchor_weighted_hit_fraction": weighted_hits / weighted_total if weighted_total else 0,
        "signature_construction_ms": signature_ns / 1e6,
        "elapsed_seconds": time.perf_counter() - started,
        "records": records,
    }
    RESULT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "records"}, indent=2))


if __name__ == "__main__":
    run()
