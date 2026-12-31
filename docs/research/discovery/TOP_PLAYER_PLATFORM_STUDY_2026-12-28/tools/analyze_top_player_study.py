#!/usr/bin/env python3
"""Parse public GCG records into tidy derived features and descriptive summaries.

This script is deliberately lexicon-free: it does not read or write any restricted
lexicon file. Geometry/leave features use only the public board, recorded rack,
and standard English tile face values. Retrospective racks are parsed only for
descriptive archival analysis and are never presented as production inputs.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import os
import re
import sys
import zlib
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

STUDY_ID = "TOP_PLAYER_PLATFORM_STUDY_2026-12-28"
STUDY_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = Path(__file__).resolve().parents[5]
DEFAULT_CACHE = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "Temp" / "opencode" / "top_player_study" / "raw"
ELITE = ["Nigel Richards", "Adam Logan", "Wellington Jighere", "Ganesh Asirvatham", "David Eldar", "Hubert Wee"]
NIGEL = "Nigel Richards"
ELITE_OTHER = set(ELITE[1:])
ELITE_ALL = set(ELITE)
BOOT_SEED = 20261228
BOOT_B = 2000

FACE = {c: v for c, v in zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", [1, 3, 3, 2, 1, 4, 2, 4, 1, 8, 5, 1, 3, 1, 1, 3, 10, 1, 1, 1, 1, 4, 4, 8, 4, 10])}
VOWELS = set("AEIOU")
HIGH_VALUE = set("JQXZ")

BOARD_PREMIUM = {}
_TW = {(0, 0), (0, 7), (0, 14), (7, 0), (7, 14), (14, 0), (14, 7), (14, 14)}
_DW = {(1, 1), (2, 2), (3, 3), (4, 4), (10, 10), (11, 11), (12, 12), (13, 13),
       (1, 13), (2, 12), (3, 11), (4, 10), (10, 4), (11, 3), (12, 2), (13, 1)}
_TL = {(1, 5), (1, 9), (5, 1), (5, 5), (5, 9), (5, 13), (9, 1), (9, 5), (9, 9), (9, 13), (13, 5), (13, 9)}
_DL = {(0, 3), (0, 11), (2, 6), (2, 8), (3, 0), (3, 7), (3, 14), (6, 2), (6, 6), (6, 8), (6, 12),
       (7, 3), (7, 11), (8, 2), (8, 6), (8, 8), (8, 12), (11, 0), (11, 7), (11, 14), (12, 6), (12, 8),
       (14, 3), (14, 11)}
for _r in range(15):
    for _c in range(15):
        _ch = "."
        if (_r, _c) in _TW:
            _ch = "TW"
        elif (_r, _c) in _DW:
            _ch = "DW"
        elif (_r, _c) in _TL:
            _ch = "TL"
        elif (_r, _c) in _DL:
            _ch = "DL"
        BOARD_PREMIUM[(_r, _c)] = _ch


def norm_name(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


ELITE_NORM = {norm_name(name): name for name in ELITE}
ELITE_COMPACT_NORM = {norm_name(name).replace(" ", ""): name for name in ELITE}
ELITE_OTHER_NORM = {norm_name(name) for name in ELITE_OTHER}
NIGEL_NORM = norm_name(NIGEL)


def face_value(tile: str) -> int:
    return FACE.get((tile or "").upper(), 0)


def normalize_tiles(s: str) -> str:
    """Normalize GCG unknown-tile markers and blanks for feature counting."""
    return (s or "").replace("_", "?")


def tile_multiset(s: str) -> Counter:
    out = Counter()
    for ch in normalize_tiles(s):
        if ch in ".()":
            continue
        if ch == "?":
            out["?"] += 1
        elif "A" <= ch.upper() <= "Z":
            out[ch.upper()] += 1
    return out


def subtract_tiles(rack: str, spent: str) -> tuple[str | None, bool]:
    """Return sorted leave string and consistency. Blanks are represented as '?'."""
    rc = tile_multiset(rack)
    sc = tile_multiset(spent)
    ok = True
    for k, v in sc.items():
        have = rc.get(k, 0)
        if have < v:
            if k != "?" and rc.get("?", 0) >= (v - have):
                rc["?"] -= (v - have)
                rc[k] = 0
            else:
                ok = False
                rc[k] = max(0, have - v)
        else:
            rc[k] = have - v
    leave = "".join(k * v for k, v in sorted(rc.items()) if v > 0)
    return leave, ok


def parse_position(pos: str):
    m = re.fullmatch(r"(\d{1,2})([A-Oa-o])", pos or "")
    if m:
        row = int(m.group(1)) - 1
        col = ord(m.group(2).upper()) - 65
        if 0 <= row < 15 and 0 <= col < 15:
            return row, col, "H"
        return None
    m = re.fullmatch(r"([A-Oa-o])(\d{1,2})", pos or "")
    if m:
        col = ord(m.group(1).upper()) - 65
        row = int(m.group(2)) - 1
        if 0 <= row < 15 and 0 <= col < 15:
            return row, col, "V"
        return None
    return None


def board_from_rows(rows) -> dict[tuple[int, int], str]:
    b = {}
    if not rows:
        return b
    for r in range(min(15, len(rows))):
        row = rows[r]
        if isinstance(row, str):
            for c, ch in enumerate(row[:15]):
                if ch not in ". ":
                    b[(r, c)] = ch.upper()
        else:
            for c in range(min(15, len(row))):
                cell = row[c]
                if cell and str(cell) not in (".", " ", "None"):
                    b[(r, c)] = str(cell).upper()
    return b


def board_geometry(b: dict) -> dict:
    occupied = len(b)
    frontier = 0
    open_premium = 0
    for r in range(15):
        for c in range(15):
            if (r, c) in b:
                continue
            adj = False
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (r + dr, c + dc) in b:
                    adj = True
                    break
            if adj:
                frontier += 1
                if BOARD_PREMIUM.get((r, c), ".") != ".":
                    open_premium += 1
    # Lexicon-free bingo-lane proxy: maximal empty contiguous run >=7 in a row/column
    # with at least one orthogonally adjacent tile (side or end of the segment).
    lanes = 0
    for r in range(15):
        c = 0
        while c < 15:
            if (r, c) in b:
                c += 1
                continue
            s = c
            while c < 15 and (r, c) not in b:
                c += 1
            if c - s >= 7:
                adj = any(((rr, cc) in b) for cc in range(s, c) for rr in (r - 1, r + 1) if 0 <= rr < 15)
                if not adj and s > 0 and (r, s - 1) in b:
                    adj = True
                if not adj and c < 15 and (r, c) in b:
                    adj = True
                if adj:
                    lanes += 1
    for c in range(15):
        r = 0
        while r < 15:
            if (r, c) in b:
                r += 1
                continue
            s = r
            while r < 15 and (r, c) not in b:
                r += 1
            if r - s >= 7:
                adj = any(((rr, cc) in b) for rr in range(s, r) for cc in (c - 1, c + 1) if 0 <= cc < 15)
                if not adj and s > 0 and (s - 1, c) in b:
                    adj = True
                if not adj and r < 15 and (r, c) in b:
                    adj = True
                if adj:
                    lanes += 1
    return {"occupied": occupied, "frontier": frontier, "open_premium": open_premium, "open_bingo_lanes": lanes}


def count_crosswords(b: dict, new_cells: list[tuple[int, int]], orientation: str) -> int:
    n = 0
    for r, c in new_cells:
        if orientation == "H":
            length = 1
            rr = r - 1
            while rr >= 0 and (rr, c) in b:
                length += 1
                rr -= 1
            rr = r + 1
            while rr < 15 and (rr, c) in b:
                length += 1
                rr += 1
        else:
            length = 1
            cc = c - 1
            while cc >= 0 and (r, cc) in b:
                length += 1
                cc -= 1
            cc = c + 1
            while cc < 15 and (r, cc) in b:
                length += 1
                cc += 1
        if length >= 2:
            n += 1
    return n


def leave_features(rack: str, leave: str | None) -> dict:
    rack_n = normalize_tiles(rack)
    out = {
        "rack_len": sum(tile_multiset(rack_n).values()) if rack_n else None,
        "rack_face": sum(face_value(c) for c in rack_n if c not in "?") if rack_n else None,
        "rack_has_blank": ("?" in rack_n) if rack_n else None,
        "rack_has_s": ("S" in rack_n.upper()) if rack_n else None,
        "leave": leave,
        "leave_valid": leave is not None,
        "leave_len": None,
        "leave_face": None,
        "leave_vowels": None,
        "leave_cons": None,
        "leave_keeps_blank": None,
        "leave_keeps_s": None,
        "leave_balanced": None,
    }
    if leave is not None:
        ln = normalize_tiles(leave)
        out["leave_len"] = sum(tile_multiset(ln).values())
        out["leave_face"] = sum(face_value(c) for c in ln if c not in "?")
        out["leave_vowels"] = sum(1 for c in ln if c in VOWELS)
        out["leave_cons"] = sum(1 for c in ln if c.isalpha() and c.upper() not in VOWELS)
        out["leave_keeps_blank"] = "?" in ln
        out["leave_keeps_s"] = "S" in ln.upper()
        out["leave_balanced"] = (ln == "" or (1 <= out["leave_vowels"] <= 3 and out["leave_cons"] <= 4))
    return out


def make_play_features(board_before: dict, board_after: dict, row: int, col: int, orientation: str,
                        word_token: str, rack: str, score: int, bag_before: int, turn_index: int) -> dict:
    new_cells = []
    spent_chars = []
    for idx, ch in enumerate(word_token):
        if ch == ".":
            continue
        rr = row + (idx if orientation == "V" else 0)
        cc = col + (idx if orientation == "H" else 0)
        new_cells.append((rr, cc))
        if ch == "?" or ch.islower():
            spent_chars.append("?")
        elif ch.isalpha():
            spent_chars.append(ch.upper())
    spent = "".join(spent_chars)
    leave, consistent = subtract_tiles(rack, spent) if rack else (None, False)
    crosses = count_crosswords(board_after, new_cells, orientation)
    gb = board_geometry(board_before)
    ga = board_geometry(board_after)
    prem = [BOARD_PREMIUM.get((r, c), ".") for r, c in new_cells]
    word_mult = 1
    for p in prem:
        if p == "DW":
            word_mult *= 2
        elif p == "TW":
            word_mult *= 3
    letter_mult_count = sum(1 for p in prem if p in ("DL", "TL"))
    opening = turn_index == 0
    center_idx = None
    before_center = after_center = None
    front_space = back_space = None
    symmetric = None
    if opening:
        for i, ch in enumerate(word_token):
            r = row + (i if orientation == "V" else 0)
            c = col + (i if orientation == "H" else 0)
            if (r, c) == (7, 7):
                center_idx = i
                break
        if center_idx is not None:
            before_center = center_idx
            after_center = len(word_token) - center_idx - 1
            symmetric = (before_center == after_center)
        if orientation == "H":
            front_space = col
            back_space = 14 - (col + len(word_token) - 1)
        else:
            front_space = row
            back_space = 14 - (row + len(word_token) - 1)
    feat = {
        "spent_tiles": spent, "tiles_played": len(spent_chars), "consistent_rack": consistent,
        "word_len": len(word_token), "new_tiles": len(new_cells),
        "reused_tiles": sum(1 for ch in word_token if ch == "."),
        "orientation": orientation, "crosses": crosses, "has_cross": crosses > 0,
        "premium_count": sum(1 for p in prem if p != "."), "word_multiplier": word_mult,
        "letter_multiplier_count": letter_mult_count, "on_premium": any(p != "." for p in prem),
        "front_space": front_space, "back_space": back_space,
        "center_idx": center_idx, "before_center": before_center, "after_center": after_center,
        "opening_symmetric": symmetric,
        "uses_blank": "?" in spent,
        "high_value_tiles": sum(1 for c in spent if c in HIGH_VALUE),
        "word_vowels": sum(1 for c in spent if c in VOWELS),
        "word_cons": sum(1 for c in spent if c.isalpha() and c not in VOWELS),
        "occupied_before": gb["occupied"], "occupied_after": ga["occupied"],
        "frontier_before": gb["frontier"], "frontier_after": ga["frontier"],
        "open_premium_before": gb["open_premium"], "open_premium_after": ga["open_premium"],
        "open_bingo_lanes_before": gb["open_bingo_lanes"], "open_bingo_lanes_after": ga["open_bingo_lanes"],
    }
    feat.update(leave_features(rack, leave if consistent else None))
    feat.update({
        "spent_face": sum(face_value(c) for c in spent if c != "?"),
        "nonbonus_score": score - (50 if len(spent_chars) == 7 else 0),
        "is_bingo": len(spent_chars) == 7,
    })
    if feat["leave_face"] is not None:
        feat["nonbonus_plus_leave_face"] = feat["nonbonus_score"] + feat["leave_face"]
        feat["premium_uplift"] = feat["nonbonus_score"] - feat["spent_face"]
    else:
        feat["nonbonus_plus_leave_face"] = None
        feat["premium_uplift"] = None
    return feat


def deterministic_seed(metric: str, extra: int = 0) -> int:
    return BOOT_SEED + extra + (zlib.crc32(metric.encode("utf-8")) % 100000)


def parse_gcg(game_id, text: str, meta: dict | None = None) -> dict:
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    headers = {}
    notes = 0
    p_nick = {}
    p_disp = {}
    seat_names = {}
    meta_names = (meta or {}).get("player_names") or []
    for ln in lines:
        if ln.startswith("#"):
            if ln.lower().startswith("#note"):
                notes += 1
                continue
            body = ln[1:].strip()
            if not body:
                continue
            bits = body.split(None, 1)
            key = bits[0]
            rest = bits[1].strip() if len(bits) > 1 else ""
            if key in ("player1", "player2"):
                if rest:
                    nb = rest.split(None, 1)
                    p_nick[key] = nb[0]
                    p_disp[key] = nb[1].strip() if len(nb) > 1 else nb[0]
                else:
                    p_nick[key] = ""
                    p_disp[key] = ""
            else:
                headers[key.lower()] = rest
    # Canonical display names: prefer metadata names when they clearly match header display/nick.
    for idx, key in enumerate(("player1", "player2")):
        mname = meta_names[idx].strip() if len(meta_names) == 2 and meta_names[idx] else ""
        hname = p_disp.get(key, "").strip()
        if mname:
            ht = set(norm_name(hname).split()) | set(norm_name(p_nick.get(key, "")).split())
            mt = set(norm_name(mname).split())
            if ht & mt:
                seat_names[key] = mname
                continue
        if hname:
            seat_names[key] = hname
        else:
            seat_names[key] = mname or key
    for key in ("player1", "player2"):
        nn = norm_name(seat_names.get(key, ""))
        if nn in ELITE_NORM:
            seat_names[key] = ELITE_NORM[nn]
        elif nn.replace(" ", "") in ELITE_COMPACT_NORM:
            seat_names[key] = ELITE_COMPACT_NORM[nn.replace(" ", "")]
    nick_map = {}
    for key in ("player1", "player2"):
        for cand in (p_nick.get(key, ""), p_disp.get(key, ""), seat_names.get(key, "")):
            if cand:
                nick_map[norm_name(cand)] = key
    seat_tokens = {}
    for key in ("player1", "player2"):
        seat_tokens[key] = set(norm_name(" ".join([p_nick.get(key, ""), p_disp.get(key, ""), seat_names.get(key, "")])).split())

    def resolve_actor(actor_raw: str):
        n = norm_name(actor_raw)
        if n in nick_map:
            return nick_map[n], ""
        toks = set(n.split())
        if toks:
            best = [(len(toks & seat_tokens[k]), k) for k in ("player1", "player2")]
            best.sort(reverse=True)
            if best and best[0][0] > 0 and (len(best) == 1 or best[0][0] > best[1][0]):
                return best[0][1], "fuzzy_actor"
        return "player1", f"unresolved_actor:{actor_raw}"

    board = {}
    scores = {"player1": 0, "player2": 0}
    cum = {"player1": 0, "player2": 0}
    total_played_before = 0
    turn_index = 0
    events = []
    warnings = []
    last_play_cells: dict[str, list[tuple[int, int, str]]] = {}
    last_play_event_idx: dict[str, int] = {}
    game_transpose = None
    raw_first_play_orientation = None
    raw_opening_orientation = None
    for ln_no, ln in enumerate(lines, 1):
        if not ln.startswith(">"):
            continue
        if ln.startswith(">>"):
            continue
        m = re.match(r"^>\s*([^:]+):\s?(.*)$", ln)
        if not m:
            warnings.append(f"line {ln_no}: unparsed > line")
            continue
        actor_raw, rest = m.group(1).strip(), m.group(2).strip()
        actor, resolve_note = resolve_actor(actor_raw)
        if resolve_note:
            warnings.append(f"line {ln_no}: {resolve_note}: {ln[:100]}")
        tokens = rest.split()
        if not tokens:
            continue
        si = None
        for i, tok in enumerate(tokens):
            if re.fullmatch(r"[+-]\d+", tok) and i + 1 < len(tokens) and re.fullmatch(r"-?\d+", tokens[i + 1]):
                si = i
                break
        if si is None:
            for i, tok in enumerate(tokens):
                if re.fullmatch(r"[+-]\d+", tok):
                    si = i
                    break
        if si is None:
            warnings.append(f"line {ln_no}: no score token: {ln[:120]}")
            continue
        score_delta = int(tokens[si])
        cumulative = int(tokens[si + 1]) if si + 1 < len(tokens) and re.fullmatch(r"-?\d+", tokens[si + 1]) else None
        pre = tokens[:si]
        kind = None
        rack = ""
        word = None
        pos = None
        exchanged = ""
        leftover_rack = None
        parsed_pos = None
        low_pre = [t.lower() for t in pre]
        has_paren = any(t.startswith("(") and t.endswith(")") for t in pre)
        # Classify adjustment and turn events.
        if any(t == "--" for t in pre):
            kind = "challenge_withdrawal"
            if pre and pre[0] and not pre[0].startswith(("-", "(")):
                rack = pre[0]
            elif pre and pre[0].startswith("("):
                leftover_rack = pre[0].strip("()")
        elif any("(challenge)" in t for t in low_pre):
            kind = "challenge_bonus"
            rack = pre[0] if pre and not pre[0].startswith("(") else ""
        elif any("(time)" in t for t in low_pre):
            kind = "time_penalty"
            rack = pre[0] if pre and not pre[0].startswith("(") else ""
        elif has_paren:
            ptok = next(t for t in pre if t.startswith("(") and t.endswith(")"))
            leftover_rack = ptok.strip("()")
            rack = pre[0] if pre and not pre[0].startswith("(") and pre[0] != ptok else ""
            kind = "rack_credit" if score_delta >= 0 else "rack_debit"
        elif any(t == "-" for t in pre):
            kind = "pass"
            rack = pre[0] if pre and pre[0] != "-" else ""
        elif len(pre) >= 2 and pre[1].startswith("-") and pre[1] != "-":
            kind = "exchange"
            rack = pre[0]
            exchanged = pre[1][1:]
        elif len(pre) == 1 and pre[0].startswith("-") and pre[0] != "-":
            kind = "exchange"
            rack = ""
            exchanged = pre[0][1:]
        else:
            # Play: normal [rack, pos, word...] or missing-rack [pos, word...]
            if len(pre) >= 2 and parse_position(pre[0]) is not None and (len(pre) == 2 or parse_position(pre[1]) is None):
                parsed_pos = parse_position(pre[0])
                rack = ""
                pos = pre[0]
                word = "".join(pre[1:])
                kind = "play"
            elif len(pre) >= 3 and parse_position(pre[1]) is not None:
                parsed_pos = parse_position(pre[1])
                rack = pre[0]
                pos = pre[1]
                word = "".join(pre[2:])
                kind = "play"
            else:
                warnings.append(f"line {ln_no}: unrecognized event: {ln[:120]}")
                continue
        is_turn = kind in ("play", "exchange", "pass")
        scores_before = dict(scores)
        board_before_copy = dict(board) if kind == "play" else None
        feat = {
            "game_id": game_id, "source": (meta or {}).get("_source", "cross-tables-annotated"),
            "lexicon": (meta or {}).get("lexicon") or headers.get("lexicon", ""),
            "event_index": len(events),
            "turn_index": turn_index if is_turn else None,
            "is_turn": is_turn, "event_kind": kind,
            "actor": seat_names.get(actor, actor_raw.replace("_", " ")),
            "seat": 1 if actor == "player1" else 2,
            "opponent": seat_names.get("player2" if actor == "player1" else "player1", ""),
            "rack_before": rack, "bag_before": max(0, 86 - total_played_before),
            "score_delta": score_delta, "cumulative_recorded": cumulative,
            "leftover_rack": leftover_rack, "exchanged": exchanged,
        }
        feat["score_before_actor"] = scores_before[actor]
        feat["score_before_opp"] = scores_before["player2" if actor == "player1" else "player1"]
        feat["margin_before"] = feat["score_before_actor"] - feat["score_before_opp"]
        if kind == "play":
            raw_rr, raw_cc, raw_ori = parsed_pos
            if game_transpose is None:
                raw_first_play_orientation = raw_ori
                game_transpose = (raw_ori == "V")
            if turn_index == 0:
                raw_opening_orientation = raw_ori
            if game_transpose:
                rr, cc = raw_cc, raw_rr
                ori = "V" if raw_ori == "H" else "H"
            else:
                rr, cc, ori = raw_rr, raw_cc, raw_ori
            ok_board = True
            placed_cells = []
            aligned_chars = []
            for idx, ch in enumerate(word):
                r2 = rr + (idx if ori == "V" else 0)
                c2 = cc + (idx if ori == "H" else 0)
                if ch == ".":
                    aligned_chars.append(".")
                    if (r2, c2) not in board:
                        ok_board = False
                elif (r2, c2) in board:
                    # Some annotators repeat an already-present tile instead of using '.'.
                    if board[(r2, c2)] == ch.upper():
                        aligned_chars.append(".")
                    else:
                        ok_board = False
                        aligned_chars.append(ch)
                else:
                    board[(r2, c2)] = ch.upper()
                    placed_cells.append((r2, c2, ch))
                    aligned_chars.append(ch)
            aligned_word = "".join(aligned_chars)
            feat.update(make_play_features(board_before_copy, board, rr, cc, ori, aligned_word, rack, score_delta,
                                           feat["bag_before"], turn_index))
            feat["board_consistent"] = ok_board
            feat["position"] = pos
            feat["word"] = word
            last_play_cells[actor] = placed_cells
            last_play_event_idx[actor] = len(events)
            feat["is_opening"] = turn_index == 0
            feat["is_opening_reply"] = turn_index == 1
            feat["is_rackout"] = bool(feat["bag_before"] == 0 and feat.get("leave_valid") and feat.get("leave_len") == 0)
            feat["is_leave_one_bag"] = bool(2 <= feat["bag_before"] <= 8 and feat["tiles_played"] == feat["bag_before"] - 1)
            feat["is_rack_leave_one"] = bool(feat.get("leave_valid") and feat.get("leave_len") == 1)
            feat["is_exchange"] = False
            feat["is_pass"] = False
            feat["is_challenged"] = False
            total_played_before += feat["tiles_played"]
        elif kind == "exchange":
            exchanged_n = normalize_tiles(exchanged)
            unknown_count = bool(re.fullmatch(r"\d+", exchanged_n))
            if unknown_count:
                ex_size = int(exchanged_n)
                leave = None
                consistent = False
            else:
                ex_size = sum(tile_multiset(exchanged_n).values())
                leave, consistent = subtract_tiles(rack, exchanged_n) if rack else (None, False)
            lf = leave_features(rack, leave if consistent else None)
            feat.update(lf)
            feat.update({
                "is_bingo": False, "is_opening": False, "is_opening_reply": False,
                "is_rackout": False, "is_leave_one_bag": False, "is_rack_leave_one": False,
                "is_exchange": True, "is_pass": False, "is_challenged": False,
                "exchange_size": ex_size,
                "exchange_face": 0 if unknown_count else sum(face_value(c) for c in exchanged_n if c != "?"),
                "exchange_vowels": 0 if unknown_count else sum(1 for c in exchanged_n.upper() if c in VOWELS),
                "exchange_cons": 0 if unknown_count else sum(1 for c in exchanged_n.upper() if c.isalpha() and c not in VOWELS),
                "exchange_has_blank": (False if unknown_count else "?" in exchanged_n),
                "exchange_unknown_count": unknown_count,
                "consistent_rack": consistent,
            })
            total_played_before = total_played_before
        elif kind == "pass":
            lf = leave_features(rack, rack if rack else None)
            feat.update(lf)
            feat.update({"is_bingo": False, "is_opening": False, "is_opening_reply": False,
                         "is_rackout": False, "is_leave_one_bag": False, "is_rack_leave_one": False,
                         "is_exchange": False, "is_pass": True, "is_challenged": False})
        elif kind == "challenge_withdrawal":
            prior = None
            if actor in last_play_event_idx:
                pidx = last_play_event_idx[actor]
                if 0 <= pidx < len(events) and events[pidx].get("event_kind") == "play":
                    prior = events[pidx]
            if prior is not None and not prior.get("is_challenged"):
                prior["is_challenged"] = True
                for rr, cc, ch in last_play_cells.get(actor, []):
                    if board.get((rr, cc)) == ch.upper():
                        del board[(rr, cc)]
                total_played_before = max(0, total_played_before - int(prior.get("tiles_played") or 0))
            else:
                warnings.append(f"line {ln_no}: challenge withdrawal without prior play")
            feat.update({"is_bingo": False, "is_opening": False, "is_opening_reply": False,
                         "is_rackout": False, "is_leave_one_bag": False, "is_rack_leave_one": False,
                         "is_exchange": False, "is_pass": False, "is_challenged": False,
                         "withdrawn_event_index": prior.get("event_index") if prior else None})
        else:
            feat.update({"is_bingo": False, "is_opening": False, "is_opening_reply": False,
                         "is_rackout": False, "is_leave_one_bag": False, "is_rack_leave_one": False,
                         "is_exchange": False, "is_pass": False, "is_challenged": False})
            if leftover_rack is not None:
                lf = leave_features("", leftover_rack)
                feat["leftover_len"] = sum(tile_multiset(leftover_rack).values())
                feat["leftover_face"] = sum(face_value(c) for c in leftover_rack if c != "?")
                feat["leftover_has_blank"] = "?" in leftover_rack
            if kind == "time_penalty":
                feat["time_penalty_points"] = -score_delta
            if kind == "challenge_bonus":
                feat["challenge_bonus_points"] = score_delta
        # Update score and cumulative.
        if cumulative is not None:
            cum[actor] = cumulative
            scores[actor] = cumulative
        else:
            scores[actor] += score_delta
            cum[actor] += score_delta
        feat["cumulative_after"] = cum[actor]
        feat["score_after_actor"] = scores[actor]
        events.append(feat)
        if is_turn:
            turn_index += 1
    # Final scores, results, context.
    final_scores = dict(cum)
    context_turns = [ev for ev in events if ev["is_turn"] and not ev.get("is_challenged")]
    for ev in events:
        actor = "player1" if ev["seat"] == 1 else "player2"
        opp = "player2" if actor == "player1" else "player1"
        ev["actor_final_score"] = final_scores[actor]
        ev["opp_final_score"] = final_scores[opp]
        ev["final_margin"] = final_scores[actor] - final_scores[opp]
        ev["result"] = "win" if final_scores[actor] > final_scores[opp] else ("loss" if final_scores[actor] < final_scores[opp] else "tie")
        ev["game_margin"] = abs(final_scores["player1"] - final_scores["player2"])
    for i, ev in enumerate(context_turns):
        opp_name = ev["opponent"]
        opp_n = norm_name(opp_name)
        ev["opponent_is_elite"] = opp_n in ELITE_NORM
        ev["opponent_is_nigel"] = opp_n == NIGEL_NORM
        ev["opponent_group"] = "nigel" if ev["opponent_is_nigel"] else ("elite_other" if opp_n in ELITE_OTHER_NORM else "other")
        prev = None
        for j in range(i - 1, -1, -1):
            if context_turns[j]["actor"] != ev["actor"]:
                prev = context_turns[j]
                break
        nxt = None
        for j in range(i + 1, len(context_turns)):
            if context_turns[j]["actor"] != ev["actor"]:
                nxt = context_turns[j]
                break
        ev["prev_opp_kind"] = prev["event_kind"] if prev else None
        ev["prev_opp_score"] = prev["score_delta"] if prev else None
        ev["prev_opp_bingo"] = bool(prev.get("is_bingo")) if prev else None
        ev["after_opp_bingo"] = bool(prev.get("is_bingo")) if prev and prev["event_kind"] == "play" else None
        ev["prev_opp_exchange"] = bool(prev.get("is_exchange")) if prev else None
        ev["next_opp_kind"] = nxt["event_kind"] if nxt else None
        ev["opp_reply_score"] = nxt["score_delta"] if nxt and nxt["event_kind"] == "play" else (0 if nxt else None)
        ev["opp_reply_bingo"] = bool(nxt.get("is_bingo")) if nxt and nxt["event_kind"] == "play" else (False if nxt else None)
        ev["opp_reply_exchange"] = bool(nxt.get("is_exchange")) if nxt else None
        ev["has_next_opp"] = nxt is not None
    # Marks for challenged attempts that are excluded from ordinary turn metrics.
    for ev in events:
        if ev["is_turn"]:
            bi = ev["bag_before"]
            if ev.get("turn_index") is not None and ev["turn_index"] <= 1:
                ev["phase"] = "opening"
            elif bi == 0:
                ev["phase"] = "endgame"
            elif bi <= 19:
                ev["phase"] = "late"
            elif bi <= 49:
                ev["phase"] = "mid"
            else:
                ev["phase"] = "early"
        else:
            ev["phase"] = "adjustment"
    credits = [ev for ev in events if ev["event_kind"] == "rack_credit"]
    debits = [ev for ev in events if ev["event_kind"] == "rack_debit"]
    endgame_style = "none"
    endgame_leftover_len = None
    endgame_leftover_face = None
    endgame_credit_delta = None
    endgame_credit_actor = None
    if credits:
        c = credits[0]
        endgame_credit_actor = c["actor"]
        endgame_credit_delta = c["score_delta"]
        endgame_leftover_len = int(c.get("leftover_len") or 0)
        endgame_leftover_face = int(c.get("leftover_face") or 0)
        matching_debit = any(d["actor"] != c["actor"] for d in debits)
        if matching_debit:
            endgame_style = "explicit_two_line"
        elif endgame_leftover_face > 0 and endgame_credit_delta == 2 * endgame_leftover_face:
            endgame_style = "single_line_double"
        else:
            endgame_style = "other"
    game_meta = {
        "game_id": game_id,
        "source": (meta or {}).get("_source", "cross-tables-annotated"),
        "lexicon": (meta or {}).get("lexicon") or headers.get("lexicon", ""),
        "player1": seat_names.get("player1", ""), "player2": seat_names.get("player2", ""),
        "final_score1": final_scores.get("player1", 0), "final_score2": final_scores.get("player2", 0),
        "final_margin": abs(final_scores.get("player1", 0) - final_scores.get("player2", 0)),
        "winner": seat_names.get("player1", "") if final_scores.get("player1", 0) > final_scores.get("player2", 0) else (seat_names.get("player2", "") if final_scores.get("player2", 0) > final_scores.get("player1", 0) else "tie"),
        "n_events": len(events), "n_turns": len(context_turns),
        "n_play_turns": sum(1 for e in context_turns if e["event_kind"] == "play"),
        "n_challenged_plays": sum(1 for e in events if e.get("is_challenged")),
        "n_exchanges": sum(1 for e in context_turns if e["event_kind"] == "exchange"),
        "n_passes": sum(1 for e in context_turns if e["event_kind"] == "pass"),
        "n_adjustments": sum(1 for e in events if not e["is_turn"]),
        "notes": notes,
        "has_title": bool(headers.get("title")),
        "has_description": bool(headers.get("description")),
        "date_present": bool(headers.get("date")),
        "incomplete_flag": ("incomplete" in headers) or ("incomplete" in text[:500].lower()),
        "warnings": warnings, "events": events,
        "endgame_adjustment_style": endgame_style,
        "endgame_credit_actor": endgame_credit_actor,
        "endgame_credit_delta": endgame_credit_delta,
        "endgame_leftover_len": endgame_leftover_len,
        "endgame_leftover_face": endgame_leftover_face,
        "coordinate_transposed": bool(game_transpose),
        "raw_first_play_orientation": raw_first_play_orientation,
        "raw_opening_orientation": raw_opening_orientation,
    }
    return game_meta


def classify_group(actor: str, source: str) -> str:
    n = norm_name(actor)
    if source == "woogles_native_unverified":
        if n in {NIGEL_NORM, norm_name("TheScrabblePlayer100")}:
            return "woogles_native_nigel_unverified"
        return "other_opponent"
    if n == NIGEL_NORM:
        return "nigel"
    if n in ELITE_OTHER_NORM:
        return "elite_other"
    if source == "control_pool":
        return "control"
    return "other_opponent"


def load_metadata(cache: Path):
    plan = json.loads((cache / "plan.json").read_text(encoding="utf-8"))
    metas = {int(k): v for k, v in plan["metadata"].items()}
    focal = set(ELITE_NORM.keys())
    control_ids = set()
    for gid, m in metas.items():
        names = {norm_name(n) for n in m.get("player_names", [])}
        if names & focal:
            m["_source"] = "cross-tables-annotated"
        else:
            m["_source"] = "control_pool"
            control_ids.add(gid)
    return plan, metas, control_ids


def _engine_row_bingo(row: dict) -> tuple[bool, int, dict, dict]:
    bb = board_from_rows(row.get("board_before") or [])
    ba = board_from_rows(row.get("board_after") or [])
    new_cells = [cell for cell, ch in ba.items() if bb.get(cell) != ch]
    return (len(new_cells) == 7 if row.get("move_kind") == "play" else False), len(new_cells), bb, ba


def parse_engine_reference() -> list[dict]:
    """Parse frozen M1476 local control Search turns into the same derived schema."""
    path = REPO_ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M1476_main_control_turns.jsonl"
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as f:
        raw = [json.loads(line) for line in f if line.strip()]
    by_game = defaultdict(list)
    for r in raw:
        by_game[r.get("game_index", r.get("seed", 0))].append(r)
    out = []
    for gidx, grs in sorted(by_game.items(), key=lambda kv: str(kv[0])):
        grs.sort(key=lambda r: int(r.get("turn_index", 0)))
        first_play = next((x for x in grs if x.get("move_kind") == "play"), None)
        first_pos = parse_position(((first_play or {}).get("move_notation") or "").split()[0]) if first_play else None
        game_transpose = bool(first_pos and first_pos[2] == "V")
        for pos_in_game, r in enumerate(grs):
            if r.get("agent_id") != "search" and r.get("player") != r.get("search_seat"):
                continue
            pv = r.get("public_view_before") or {}
            if not pv.get("rack"):
                continue
            mk = r.get("move_kind")
            score = int(r.get("move_score") or 0)
            bag_before = int(r.get("bag_count_before", pv.get("bag_count", 0)) or 0)
            turn_index = int(r.get("turn_index", pos_in_game))
            rack = "".join(pv.get("rack") or [])
            scores = r.get("scores_before") or pv.get("scores") or [0, 0]
            bb_is_bingo, _, bb, ba = _engine_row_bingo(r)
            if game_transpose:
                bb = {(c, r0): ch for (r0, c), ch in bb.items()}
                ba = {(c, r0): ch for (r0, c), ch in ba.items()}
            ev = {
                "game_id": f"engine_{gidx}", "source": "engine_m1476_search",
                "lexicon": "M1476_NWL_unspecified", "event_index": turn_index,
                "turn_index": turn_index, "is_turn": True, "event_kind": mk,
                "actor": "Mitsake Search M1476", "seat": 1, "opponent": "Macondo Zig M1476",
                "rack_before": rack, "bag_before": bag_before,
                "score_delta": score, "score_before_actor": scores[r.get("player", 0)],
                "score_before_opp": scores[1 - r.get("player", 0)],
                "is_bingo": False, "is_opening": turn_index == 0, "is_opening_reply": turn_index == 1,
                "is_rackout": False, "is_leave_one_bag": False, "is_rack_leave_one": False,
                "is_exchange": mk == "exchange", "is_pass": mk == "pass", "is_challenged": False,
                "opponent_is_elite": False, "opponent_is_nigel": False,
                "opponent_group": "engine_opponent",
            }
            ev["margin_before"] = ev["score_before_actor"] - ev["score_before_opp"]
            if mk == "play":
                note = (r.get("move_notation") or "").strip().split()
                pos = parse_position(note[0]) if len(note) >= 2 else None
                word = note[1] if len(note) >= 2 else ""
                if pos is None:
                    continue
                rr, cc, ori = pos
                if game_transpose:
                    rr, cc = cc, rr
                    ori = "V" if ori == "H" else "H"
                new_cells = [cell for cell, ch in ba.items() if bb.get(cell) != ch]
                aligned_chars = []
                for idx, ch in enumerate(word):
                    r2 = rr + (idx if ori == "V" else 0)
                    c2 = cc + (idx if ori == "H" else 0)
                    if (r2, c2) in new_cells:
                        aligned_chars.append(ch)
                    else:
                        aligned_chars.append(".")
                aligned = "".join(aligned_chars)
                feat = make_play_features(bb, ba, rr, cc, ori, aligned, rack, score, bag_before, turn_index)
                ev.update(feat)
                ev["board_consistent"] = (len(new_cells) == feat.get("new_tiles"))
                ev["position"] = note[0]
                ev["word"] = word
                ev["is_bingo"] = ev["tiles_played"] == 7
                ev["is_rackout"] = bool(bag_before == 0 and ev.get("leave_valid") and ev.get("leave_len") == 0)
                ev["is_leave_one_bag"] = bool(2 <= bag_before <= 8 and ev["tiles_played"] == bag_before - 1)
                ev["is_rack_leave_one"] = bool(ev.get("leave_valid") and ev.get("leave_len") == 1)
            elif mk == "exchange":
                tokens = (r.get("move_notation") or "").split()
                exchanged = tokens[1] if len(tokens) > 1 else ""
                if re.fullmatch(r"EXCH", exchanged or ""):
                    exchanged = tokens[2] if len(tokens) > 2 else ""
                exchanged_n = normalize_tiles(exchanged)
                unknown_count = bool(re.fullmatch(r"\d+", exchanged_n))
                if unknown_count:
                    ex_size = int(exchanged_n)
                    leave = None
                    consistent = False
                else:
                    ex_size = sum(tile_multiset(exchanged_n).values())
                    leave, consistent = subtract_tiles(rack, exchanged_n) if rack else (None, False)
                ev.update(leave_features(rack, leave if consistent else None))
                ev.update({"is_bingo": False, "is_opening": False, "is_opening_reply": False,
                           "is_rackout": False, "is_leave_one_bag": False, "is_rack_leave_one": False,
                           "is_exchange": True, "is_pass": False,
                           "exchange_size": ex_size,
                           "exchange_face": 0 if unknown_count else sum(face_value(c) for c in exchanged_n if c != "?"),
                           "exchange_vowels": 0 if unknown_count else sum(1 for c in exchanged_n.upper() if c in VOWELS),
                           "exchange_cons": 0 if unknown_count else sum(1 for c in exchanged_n.upper() if c.isalpha() and c not in VOWELS),
                           "exchange_has_blank": (False if unknown_count else "?" in exchanged_n),
                           "exchange_unknown_count": unknown_count,
                           "consistent_rack": consistent})
            else:
                ev.update(leave_features(rack, rack if rack else None))
                ev.update({"is_bingo": False, "is_opening": False, "is_opening_reply": False,
                           "is_rackout": False, "is_leave_one_bag": False, "is_rack_leave_one": False,
                           "is_exchange": False, "is_pass": True})
            # Adjacent full-game rows (including Macondo rows) provide context.
            if pos_in_game > 0:
                p = grs[pos_in_game - 1]
                p_bingo, _, _, _ = _engine_row_bingo(p)
                ev["prev_opp_kind"] = p.get("move_kind")
                ev["prev_opp_score"] = int(p.get("move_score") or 0)
                ev["prev_opp_bingo"] = bool(p_bingo)
                ev["after_opp_bingo"] = bool(p_bingo) if p.get("move_kind") == "play" else None
                ev["prev_opp_exchange"] = bool(p.get("move_kind") == "exchange")
            else:
                ev["prev_opp_kind"] = None
                ev["prev_opp_score"] = None
                ev["prev_opp_bingo"] = None
                ev["after_opp_bingo"] = None
                ev["prev_opp_exchange"] = None
            if pos_in_game + 1 < len(grs):
                n = grs[pos_in_game + 1]
                n_bingo, _, _, _ = _engine_row_bingo(n)
                ev["has_next_opp"] = True
                ev["next_opp_kind"] = n.get("move_kind")
                ev["opp_reply_score"] = int(n.get("move_score") or 0) if n.get("move_kind") == "play" else 0
                ev["opp_reply_bingo"] = bool(n_bingo) if n.get("move_kind") == "play" else False
                ev["opp_reply_exchange"] = bool(n.get("move_kind") == "exchange")
            else:
                ev["has_next_opp"] = False
                ev["next_opp_kind"] = None
                ev["opp_reply_score"] = None
                ev["opp_reply_bingo"] = None
                ev["opp_reply_exchange"] = None
            if ev["turn_index"] <= 1:
                ev["phase"] = "opening"
            elif bag_before == 0:
                ev["phase"] = "endgame"
            elif bag_before <= 19:
                ev["phase"] = "late"
            elif bag_before <= 49:
                ev["phase"] = "mid"
            else:
                ev["phase"] = "early"
            out.append(ev)
    return out


def lex_family(lex: str) -> str:
    lx = (lex or "").upper()
    if lx.startswith("CSW") or lx == "SOWPODS":
        return "csw"
    if lx.startswith(("NWL", "TWL", "OSPD")):
        return "nwl"
    if lx.startswith("WOW"):
        return "wow"
    return "other"


def csw_modern(lex: str) -> bool:
    return (lex or "").upper() in {"CSW15", "CSW19", "CSW21", "CSW24"}


def filter_scope(rows: list[dict], scope: str) -> list[dict]:
    if scope == "all":
        return rows
    if scope == "csw":
        return [r for r in rows if r.get("lex_family") == "csw"]
    if scope == "csw15_plus":
        return [r for r in rows if csw_modern(r.get("lexicon", ""))]
    raise ValueError(scope)


def value_for_metric(ev: dict, metric: str):
    kind = ev.get("event_kind")
    if metric == "challenged_play_rate":
        return (1.0 if ev.get("is_challenged") else 0.0) if kind == "play" else None
    if ev.get("is_challenged"):
        return None
    if metric == "turn_exchange_rate":
        return 1.0 if kind == "exchange" else 0.0
    if metric == "turn_pass_rate":
        return 1.0 if kind == "pass" else 0.0
    if metric == "turn_play_rate":
        return 1.0 if kind == "play" else 0.0
    if metric == "score":
        return float(ev.get("score_delta", 0)) if kind == "play" else None
    if metric == "bingo_rate":
        return (1.0 if ev.get("is_bingo") else 0.0) if kind == "play" else None
    if metric == "bingo_score":
        return float(ev.get("score_delta", 0)) if kind == "play" and ev.get("is_bingo") else None
    if metric == "bingo_word_len":
        return float(ev.get("word_len", 0)) if kind == "play" and ev.get("is_bingo") else None
    if metric == "bingo_uses_blank_rate":
        return (1.0 if ev.get("uses_blank") else 0.0) if kind == "play" and ev.get("is_bingo") else None
    if metric == "bingo_on_premium_rate":
        return (1.0 if ev.get("on_premium") else 0.0) if kind == "play" and ev.get("is_bingo") else None
    if metric == "bingo_cross_rate":
        return (1.0 if ev.get("has_cross") else 0.0) if kind == "play" and ev.get("is_bingo") else None
    if metric == "bingo_parallel_axis_rate":
        return (1.0 if ev.get("orientation") == "H" else 0.0) if kind == "play" and ev.get("is_bingo") else None
    if metric == "leave_face":
        return float(ev["leave_face"]) if kind == "play" and ev.get("leave_valid") else None
    if metric == "leave_len":
        return float(ev["leave_len"]) if kind == "play" and ev.get("leave_valid") else None
    if metric == "leave_balanced":
        return (1.0 if ev["leave_balanced"] else 0.0) if kind == "play" and ev.get("leave_valid") else None
    if metric == "keeps_blank_rate":
        if kind != "play" or not ev.get("leave_valid") or not ev.get("rack_has_blank"):
            return None
        return 1.0 if ev.get("leave_keeps_blank") else 0.0
    if metric == "keeps_s_rate":
        if kind != "play" or not ev.get("leave_valid") or not ev.get("rack_has_s"):
            return None
        return 1.0 if ev.get("leave_keeps_s") else 0.0
    if metric == "nonbonus_plus_leave_face":
        return float(ev["nonbonus_plus_leave_face"]) if kind == "play" and ev.get("nonbonus_plus_leave_face") is not None else None
    if metric == "premium_uplift":
        return float(ev["premium_uplift"]) if kind == "play" and ev.get("premium_uplift") is not None else None
    if metric == "spent_face":
        return float(ev["spent_face"]) if kind == "play" and ev.get("spent_face") is not None else None
    if metric == "uses_blank_rate":
        return (1.0 if ev.get("uses_blank") else 0.0) if kind == "play" else None
    if metric == "high_value_tile_rate":
        return (1.0 if ev.get("high_value_tiles", 0) > 0 else 0.0) if kind == "play" else None
    if metric == "on_premium_rate":
        return (1.0 if ev.get("on_premium") else 0.0) if kind == "play" else None
    if metric == "word_len":
        return float(ev["word_len"]) if kind == "play" else None
    if metric == "open_bingo_lanes":
        return float(ev["open_bingo_lanes_after"]) if kind == "play" else None
    if metric == "delta_open_bingo_lanes":
        return float(ev["open_bingo_lanes_after"] - ev["open_bingo_lanes_before"]) if kind == "play" else None
    if metric == "created_lane_rate":
        return (1.0 if ev["open_bingo_lanes_after"] > ev["open_bingo_lanes_before"] else 0.0) if kind == "play" else None
    if metric == "frontier":
        return float(ev["frontier_after"]) if kind == "play" else None
    if metric == "delta_frontier":
        return float(ev["frontier_after"] - ev["frontier_before"]) if kind == "play" else None
    if metric == "open_premium":
        return float(ev["open_premium_after"]) if kind == "play" else None
    if metric == "delta_open_premium":
        return float(ev["open_premium_after"] - ev["open_premium_before"]) if kind == "play" else None
    if metric == "cross_play_rate":
        return (1.0 if ev.get("has_cross") else 0.0) if kind == "play" else None
    if metric == "parallel_axis_rate":
        return (1.0 if ev.get("orientation") == "H" else 0.0) if kind == "play" else None
    if metric == "opening_reply_score":
        return float(ev.get("score_delta", 0)) if kind == "play" and ev.get("turn_index") == 1 else None
    if metric == "opening_reply_parallel_rate":
        return (1.0 if ev.get("orientation") == "H" else 0.0) if kind == "play" and ev.get("turn_index") == 1 else None
    if metric == "opening_reply_bingo_rate":
        return (1.0 if ev.get("is_bingo") else 0.0) if kind == "play" and ev.get("turn_index") == 1 else None
    if metric == "opening_turn_exchange_rate":
        if ev.get("turn_index") != 0 or kind not in ("play", "exchange", "pass"):
            return None
        return 1.0 if kind == "exchange" else 0.0
    if metric == "opening_turn_pass_rate":
        if ev.get("turn_index") != 0 or kind not in ("play", "exchange", "pass"):
            return None
        return 1.0 if kind == "pass" else 0.0
    if metric == "bag_leave_one_rate":
        if kind != "play" or not (2 <= ev.get("bag_before", 0) <= 8):
            return None
        return 1.0 if ev.get("is_leave_one_bag") else 0.0
    if metric == "rack_leave_one_rate":
        return (1.0 if ev.get("is_rack_leave_one") else 0.0) if kind == "play" and ev.get("leave_valid") else None
    if metric == "exchange_size":
        return float(ev.get("exchange_size", 0)) if kind == "exchange" else None
    if metric == "exchange_face":
        return float(ev.get("exchange_face", 0)) if kind == "exchange" else None
    if metric == "exchange_blank_rate":
        return (1.0 if ev.get("exchange_has_blank") else 0.0) if kind == "exchange" else None
    if metric == "exchange_leave_face":
        return float(ev["leave_face"]) if kind == "exchange" and ev.get("leave_valid") else None
    if metric == "exchange_scoring_context_margin":
        return float(ev["margin_before"]) if kind == "exchange" else None
    if metric == "exchange_when_trailing_rate":
        if kind != "exchange":
            return None
        return 1.0 if ev.get("margin_before", 0) < 0 else 0.0
    if metric == "exchange_when_leading_rate":
        if kind != "exchange":
            return None
        return 1.0 if ev.get("margin_before", 0) > 0 else 0.0
    if metric == "opp_reply_score":
        return float(ev["opp_reply_score"]) if kind == "play" and ev.get("has_next_opp") and ev.get("opp_reply_score") is not None else None
    if metric == "opp_reply_bingo_rate":
        return (1.0 if ev["opp_reply_bingo"] else 0.0) if kind == "play" and ev.get("has_next_opp") and ev.get("next_opp_kind") == "play" else None
    if metric == "opp_reply_exchange_rate":
        return (1.0 if ev.get("opp_reply_exchange") else 0.0) if kind == "play" and ev.get("has_next_opp") else None
    if metric == "after_opp_bingo_score":
        return float(ev.get("score_delta", 0)) if kind == "play" and ev.get("after_opp_bingo") else None
    if metric == "after_opp_bingo_bingo_rate":
        return (1.0 if ev.get("is_bingo") else 0.0) if kind == "play" and ev.get("after_opp_bingo") else None
    if metric == "after_opp_bingo_exchange_rate":
        if kind not in ("play", "exchange") or not ev.get("after_opp_bingo"):
            return None
        return 1.0 if kind == "exchange" else 0.0
    if metric == "endgame_score":
        return float(ev.get("score_delta", 0)) if kind == "play" and ev.get("bag_before") == 0 else None
    if metric == "endgame_rackout_rate":
        if kind != "play" or ev.get("bag_before") != 0:
            return None
        return 1.0 if ev.get("is_rackout") else 0.0
    if metric == "endgame_bingo_rate":
        if kind != "play" or ev.get("bag_before") != 0:
            return None
        return 1.0 if ev.get("is_bingo") else 0.0
    if metric == "endgame_pass_rate":
        if ev.get("bag_before") != 0:
            return None
        return 1.0 if kind == "pass" else 0.0
    if metric == "trailing_score":
        return float(ev.get("score_delta", 0)) if kind == "play" and ev.get("margin_before", 0) < -20 else None
    if metric == "leading_score":
        return float(ev.get("score_delta", 0)) if kind == "play" and ev.get("margin_before", 0) > 20 else None
    if metric == "trailing_bingo_rate":
        if kind != "play" or ev.get("margin_before", 0) >= -20:
            return None
        return 1.0 if ev.get("is_bingo") else 0.0
    if metric == "trailing_exchange_rate":
        if kind not in ("play", "exchange") or ev.get("margin_before", 0) >= -20:
            return None
        return 1.0 if kind == "exchange" else 0.0
    if metric == "leading_bingo_rate":
        if kind != "play" or ev.get("margin_before", 0) <= 20:
            return None
        return 1.0 if ev.get("is_bingo") else 0.0
    if metric == "leading_exchange_rate":
        if kind not in ("play", "exchange") or ev.get("margin_before", 0) <= 20:
            return None
        return 1.0 if kind == "exchange" else 0.0
    if metric == "opp_elite_score":
        return float(ev.get("score_delta", 0)) if kind == "play" and ev.get("opponent_is_elite") else None
    if metric == "opp_nonelite_score":
        return float(ev.get("score_delta", 0)) if kind == "play" and not ev.get("opponent_is_elite") else None
    if metric == "opp_elite_bingo_rate":
        if kind != "play" or not ev.get("opponent_is_elite"):
            return None
        return 1.0 if ev.get("is_bingo") else 0.0
    if metric == "opp_nonelite_bingo_rate":
        if kind != "play" or ev.get("opponent_is_elite"):
            return None
        return 1.0 if ev.get("is_bingo") else 0.0
    return None


METRICS = [
    "turn_play_rate", "turn_exchange_rate", "turn_pass_rate", "challenged_play_rate",
    "score", "bingo_rate", "bingo_score", "bingo_word_len", "bingo_uses_blank_rate",
    "bingo_on_premium_rate", "bingo_cross_rate", "bingo_parallel_axis_rate",
    "leave_face", "leave_len", "leave_balanced", "keeps_blank_rate", "keeps_s_rate",
    "nonbonus_plus_leave_face", "premium_uplift", "spent_face",
    "uses_blank_rate", "high_value_tile_rate", "on_premium_rate", "word_len",
    "open_bingo_lanes", "delta_open_bingo_lanes", "created_lane_rate", "frontier",
    "delta_frontier", "open_premium", "delta_open_premium", "cross_play_rate",
    "parallel_axis_rate", "opening_reply_score", "opening_reply_parallel_rate",
    "opening_reply_bingo_rate", "opening_turn_exchange_rate", "opening_turn_pass_rate",
    "bag_leave_one_rate", "rack_leave_one_rate",
    "exchange_size", "exchange_face", "exchange_blank_rate", "exchange_leave_face",
    "exchange_scoring_context_margin", "exchange_when_trailing_rate", "exchange_when_leading_rate",
    "opp_reply_score", "opp_reply_bingo_rate", "opp_reply_exchange_rate",
    "after_opp_bingo_score", "after_opp_bingo_bingo_rate", "after_opp_bingo_exchange_rate",
    "endgame_score", "endgame_rackout_rate", "endgame_bingo_rate", "endgame_pass_rate",
    "trailing_score", "leading_score", "trailing_bingo_rate", "trailing_exchange_rate",
    "leading_bingo_rate", "leading_exchange_rate",
    "opp_elite_score", "opp_nonelite_score", "opp_elite_bingo_rate", "opp_nonelite_bingo_rate",
]

OPENING_METRICS = [
    "opening_score", "opening_word_len", "opening_leave_face", "opening_symmetric_rate",
    "opening_center_imbalance", "opening_front_back_imbalance",
    "opening_open_lanes_after", "opening_frontier_after", "opening_uses_blank_rate",
    "opening_is_bingo_rate",
]


def opening_value_for_metric(ev: dict, metric: str):
    if ev.get("is_challenged") or ev.get("event_kind") != "play" or not ev.get("is_opening"):
        return None
    if metric == "opening_score":
        return float(ev.get("score_delta", 0))
    if metric == "opening_word_len":
        return float(ev.get("word_len", 0))
    if metric == "opening_leave_face":
        return float(ev["leave_face"]) if ev.get("leave_valid") else None
    if metric == "opening_symmetric_rate":
        return (1.0 if ev.get("opening_symmetric") else 0.0) if ev.get("opening_symmetric") is not None else None
    if metric == "opening_center_imbalance":
        return float(abs(ev["before_center"] - ev["after_center"])) if ev.get("before_center") is not None else None
    if metric == "opening_front_back_imbalance":
        return float(abs(ev["front_space"] - ev["back_space"])) if ev.get("front_space") is not None else None
    if metric == "opening_open_lanes_after":
        return float(ev["open_bingo_lanes_after"])
    if metric == "opening_frontier_after":
        return float(ev["frontier_after"])
    if metric == "opening_uses_blank_rate":
        return 1.0 if ev.get("uses_blank") else 0.0
    if metric == "opening_is_bingo_rate":
        return 1.0 if ev.get("is_bingo") else 0.0
    return None


def _per_game(rows: list[dict], metric: str, opening: bool = False):
    per_game = defaultdict(lambda: [0.0, 0])
    fn = opening_value_for_metric if opening else value_for_metric
    for r in rows:
        v = fn(r, metric)
        if v is None:
            continue
        gid = r.get("game_id")
        per_game[gid][0] += float(v)
        per_game[gid][1] += 1
    return per_game


def bootstrap_ci_for_rows(rows: list[dict], metric: str, opening: bool = False) -> dict:
    per_game = _per_game(rows, metric, opening)
    games = sorted(per_game, key=str)
    if not games:
        return {"n": 0, "games": 0, "mean": None, "ci_low": None, "ci_high": None}
    sums = np.array([per_game[g][0] for g in games], dtype=float)
    cnts = np.array([per_game[g][1] for g in games], dtype=float)
    n = float(cnts.sum())
    mean = float(sums.sum() / n)
    if len(games) == 1:
        return {"n": int(n), "games": 1, "mean": mean, "ci_low": mean, "ci_high": mean}
    rng = np.random.default_rng(deterministic_seed(metric + ("|open" if opening else ""), 0))
    w = rng.multinomial(len(games), np.full(len(games), 1.0 / len(games)), size=BOOT_B).astype(float)
    den = w @ cnts
    num = w @ sums
    vals = np.divide(num, den, out=np.full_like(num, np.nan), where=den > 0)
    vals = vals[~np.isnan(vals)]
    if vals.size:
        lo, hi = np.percentile(vals, [2.5, 97.5])
    else:
        lo = hi = mean
    return {"n": int(n), "games": len(games), "mean": mean, "ci_low": float(lo), "ci_high": float(hi)}


def bootstrap_diff_ci(rows_a: list[dict], rows_b: list[dict], metric: str, opening: bool = False) -> dict:
    da = _per_game(rows_a, metric, opening)
    db = _per_game(rows_b, metric, opening)
    games = sorted(set(da) | set(db), key=str)
    if not games:
        return {"diff": None, "ci_low": None, "ci_high": None, "n_a": 0, "n_b": 0, "games_a": 0, "games_b": 0}
    sa = np.array([da.get(g, [0.0, 0])[0] for g in games], dtype=float)
    ca = np.array([da.get(g, [0.0, 0])[1] for g in games], dtype=float)
    sb = np.array([db.get(g, [0.0, 0])[0] for g in games], dtype=float)
    cb = np.array([db.get(g, [0.0, 0])[1] for g in games], dtype=float)
    ma = float(sa.sum() / ca.sum()) if ca.sum() > 0 else None
    mb = float(sb.sum() / cb.sum()) if cb.sum() > 0 else None
    if ma is None or mb is None:
        return {"diff": None, "ci_low": None, "ci_high": None,
                "n_a": int(ca.sum()), "n_b": int(cb.sum()), "games_a": len(da), "games_b": len(db)}
    diff = ma - mb
    if len(games) == 1:
        return {"diff": diff, "ci_low": diff, "ci_high": diff,
                "n_a": int(ca.sum()), "n_b": int(cb.sum()), "games_a": len(da), "games_b": len(db)}
    rng = np.random.default_rng(deterministic_seed(metric + ("|open" if opening else ""), 7919))
    w = rng.multinomial(len(games), np.full(len(games), 1.0 / len(games)), size=BOOT_B).astype(float)
    den_a = w @ ca
    den_b = w @ cb
    va = np.divide(w @ sa, den_a, out=np.full(BOOT_B, np.nan), where=den_a > 0)
    vb = np.divide(w @ sb, den_b, out=np.full(BOOT_B, np.nan), where=den_b > 0)
    diffs = (va - vb)[~np.isnan(va - vb)]
    if diffs.size:
        lo, hi = np.percentile(diffs, [2.5, 97.5])
    else:
        lo = hi = diff
    return {"diff": float(diff), "ci_low": float(lo), "ci_high": float(hi),
            "n_a": int(ca.sum()), "n_b": int(cb.sum()), "games_a": len(da), "games_b": len(db)}


def compute_group_metrics(rows_by_group: dict[str, list[dict]], scope: str) -> dict:
    out = {}
    for group, rows in rows_by_group.items():
        scoped = filter_scope(rows, scope)
        gd = {}
        for m in METRICS:
            gd[m] = bootstrap_ci_for_rows(scoped, m)
        opens = [r for r in scoped if r.get("event_kind") == "play" and r.get("is_opening") and not r.get("is_challenged")]
        for om in OPENING_METRICS:
            gd[om] = bootstrap_ci_for_rows(opens, om, opening=True)
        if opens:
            gd["opening_orientation_distribution"] = dict(Counter(r.get("orientation") for r in opens))
            gd["opening_center_imbalance_hist"] = dict(Counter(int(abs(r["before_center"] - r["after_center"])) for r in opens if r.get("before_center") is not None))
            gd["opening_length_hist"] = dict(Counter(int(r["word_len"]) for r in opens))
            gd["opening_games"] = len({r.get("game_id") for r in opens})
        plays = [r for r in scoped if r.get("event_kind") == "play" and not r.get("is_challenged")]
        if plays:
            tot = sum(r.get("score_delta", 0) for r in plays)
            bp = sum(r.get("score_delta", 0) for r in plays if r.get("is_bingo"))
            gd["bingo_points_share"] = {
                "n": len(plays),
                "mean": (bp / tot) if tot else None,
                "games": len({r.get("game_id") for r in plays}),
            }
            gd["play_turns"] = len(plays)
            gd["games_with_any_turn"] = len({r.get("game_id") for r in scoped})
        phase_break = {}
        for ph in ("opening", "early", "mid", "late", "endgame"):
            pr = [r for r in scoped if r.get("phase") == ph]
            phase_break[ph] = {
                "turns": len(pr),
                "play_turns": sum(1 for r in pr if r.get("event_kind") == "play" and not r.get("is_challenged")),
                "score": bootstrap_ci_for_rows(pr, "score"),
                "bingo_rate": bootstrap_ci_for_rows(pr, "bingo_rate"),
                "leave_face": bootstrap_ci_for_rows(pr, "leave_face"),
                "exchange_rate": bootstrap_ci_for_rows(pr, "turn_exchange_rate"),
                "pass_rate": bootstrap_ci_for_rows(pr, "turn_pass_rate"),
                "bag_leave_one_rate": bootstrap_ci_for_rows(pr, "bag_leave_one_rate"),
            }
        gd["by_phase"] = phase_break
        out[group] = gd
    return out


RAW_TEXT_COLUMNS = {"rack_before", "word", "position", "leftover_rack", "exchanged", "spent_tiles", "leave", "title", "description", "warnings", "notes"}


def write_derived(games: list[dict], all_events: list[dict], engine_events: list[dict], cache: Path, summary: dict):
    der = STUDY_DIR / "derived"
    der.mkdir(parents=True, exist_ok=True)
    game_cols = ["game_id", "source", "lexicon", "player1", "player2", "final_score1", "final_score2",
                 "final_margin", "winner", "n_events", "n_turns", "n_play_turns", "n_challenged_plays",
                 "n_exchanges", "n_passes", "n_adjustments", "notes", "has_title", "has_description",
                 "date_present", "incomplete_flag", "endgame_adjustment_style", "endgame_credit_actor",
                 "endgame_credit_delta", "endgame_leftover_len", "endgame_leftover_face",
                 "coordinate_transposed", "raw_first_play_orientation", "raw_opening_orientation", "n_warnings"]
    with gzip.open(der / "games.csv.gz", "wt", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=game_cols, extrasaction="ignore")
        w.writeheader()
        for g in games:
            row = {k: g.get(k) for k in game_cols}
            row["n_warnings"] = len(g.get("warnings", []))
            w.writerow(row)
    rows = []
    for g in games:
        for ev in g["events"]:
            r = {k: v for k, v in ev.items() if k not in RAW_TEXT_COLUMNS and not isinstance(v, (list, dict))}
            r["group"] = classify_group(ev.get("actor", ""), g.get("source", ""))
            r["opponent_actor_group"] = classify_group(ev.get("opponent", ""), g.get("source", ""))
            r["lex_family"] = lex_family(g.get("lexicon", ""))
            rows.append(r)
    all_cols = sorted({k for r in rows for k in r})
    with gzip.open(der / "turns_features.csv.gz", "wt", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=all_cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)
    if engine_events:
        erows = []
        for ev in engine_events:
            r = {k: v for k, v in ev.items() if k not in RAW_TEXT_COLUMNS and not isinstance(v, (list, dict))}
            r["group"] = "engine_m1476_search"
            r["opponent_actor_group"] = "engine_opponent"
            r["lex_family"] = "engine"
            erows.append(r)
        ecols = sorted({k for r in erows for k in r})
        with gzip.open(der / "engine_m1476_search_features.csv.gz", "wt", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=ecols, extrasaction="ignore")
            w.writeheader()
            for r in erows:
                w.writerow(r)
    (der / "behavior_metrics.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    (der / "provenance.json").write_text(json.dumps(summary.get("provenance", {}), indent=1), encoding="utf-8")
    # Flattened tables for convenient reuse.
    with (der / "group_metrics.csv").open("wt", encoding="utf-8", newline="") as f:
        cols = ["scope", "group", "metric", "n", "games", "mean", "ci_low", "ci_high"]
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for scope, gs in summary.get("scopes", {}).items():
            for group, gd in gs.items():
                for metric in METRICS + OPENING_METRICS:
                    v = gd.get(metric)
                    if isinstance(v, dict):
                        w.writerow({"scope": scope, "group": group, "metric": metric,
                                    "n": v.get("n"), "games": v.get("games"), "mean": v.get("mean"),
                                    "ci_low": v.get("ci_low"), "ci_high": v.get("ci_high")})
        # Engine is only present in all.
    with (der / "contrasts.csv").open("wt", encoding="utf-8", newline="") as f:
        cols = ["scope", "contrast", "metric", "diff", "ci_low", "ci_high", "n_a", "n_b", "games_a", "games_b"]
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for scope, comp in summary.get("comparisons", {}).items():
            for contrast, cm in comp.items():
                for metric, v in cm.items():
                    if isinstance(v, dict) and "diff" in v:
                        w.writerow({"scope": scope, "contrast": contrast, "metric": metric, **{k: v.get(k) for k in cols[3:]}})
    with (der / "phase_metrics.csv").open("wt", encoding="utf-8", newline="") as f:
        cols = ["scope", "group", "phase", "metric", "n", "games", "mean", "ci_low", "ci_high"]
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for scope, gs in summary.get("scopes", {}).items():
            for group, gd in gs.items():
                for ph, pd in (gd.get("by_phase") or {}).items():
                    for metric in ("score", "bingo_rate", "leave_face", "exchange_rate", "pass_rate", "bag_leave_one_rate"):
                        v = pd.get(metric)
                        if isinstance(v, dict):
                            w.writerow({"scope": scope, "group": group, "phase": ph, "metric": metric,
                                        "n": v.get("n"), "games": v.get("games"), "mean": v.get("mean"),
                                        "ci_low": v.get("ci_low"), "ci_high": v.get("ci_high")})


def build_provenance(cache: Path, plan: dict, games: list[dict], metas: dict, verify_stats: dict) -> dict:
    manifest_path = cache / "manifest.jsonl"
    manifest = []
    if manifest_path.exists():
        with manifest_path.open(encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    try:
                        manifest.append(json.loads(line))
                    except Exception:
                        pass
    by_platform = defaultdict(list)
    status_counts = Counter()
    for m in manifest:
        status_counts[(m.get("platform"), m.get("status"))] += 1
        if m.get("status") == 200:
            by_platform[m.get("platform")].append(m)
    manifest_summary = {}
    for plat, items in by_platform.items():
        times = sorted(x.get("fetched_at") for x in items if x.get("fetched_at"))
        manifest_summary[plat] = {
            "status_200_count": len(items),
            "first_fetched_at": times[0] if times else None,
            "last_fetched_at": times[-1] if times else None,
            "total_logged_entries": sum(1 for m in manifest if m.get("platform") == plat),
        }
    native_recent = cache / "meta" / "recent_TheScrabblePlayer100.json"
    native_games_meta = None
    if native_recent.exists():
        try:
            obj = json.loads(native_recent.read_text(encoding="utf-8"))
            gi = obj.get("game_info", [])
            native_games_meta = {
                "n_games": len(gi),
                "created_at_range": [min(g.get("created_at", "") for g in gi), max(g.get("created_at", "") for g in gi)] if gi else None,
                "lexicons": dict(Counter((g.get("game_request") or {}).get("lexicon", "") for g in gi)),
                "game_end_reasons": dict(Counter(g.get("game_end_reason", "") for g in gi)),
                "scores_sample": [g.get("scores") for g in gi],
                "opponents": sorted({p.get("nickname", "") for g in gi for p in g.get("players", []) if p.get("nickname") != "TheScrabblePlayer100"}),
            }
        except Exception:
            native_games_meta = None
    prov = {
        "study": STUDY_ID,
        "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "retrieval_date": None,
        "sources": [
            {
                "source": "Woogles public ConnectRPC/JSON API",
                "base_url": "https://woogles.io/api/",
                "endpoints": [
                    "POST crosstables_service.CrossTablesService/ListAnnotatedGames",
                    "POST crosstables_service.CrossTablesService/GetAnnotatedGame",
                    "POST user_service.ProfileService/GetProfile",
                    "POST game_service.GameMetadataService/GetRecentGames",
                    "POST game_service.GameMetadataService/GetGCG (for separate unverified native-account check)",
                ],
                "use": "Annotated-game list metadata, identity profile checks, stratified GCG verification sample, and separate limited native-account recent games.",
                "retrieval": "Paced public POST requests without authentication/API key (~6.2 s minimum spacing; Retry-After honoured on observed HTTP 429).",
                "license_terms": "Public Woogles API; liwords server code is AGPL-3.0; user-annotated game text is third-party content. Raw cache local only; not redistributed.",
                "redistributable_raw": False,
            },
            {
                "source": "Cross-tables.com public annotated GCG page",
                "endpoints": ["GET https://www.cross-tables.com/annotatedselfgcg.php?u=<id>"],
                "use": "Raw GCG retrieval for cross-table annotated-game corpus selected from Woogles metadata.",
                "retrieval": "Polite paced GET (~0.45 s spacing); raw files cached only in local untracked temp directory.",
                "license_terms": "Public cross-tables page; robots.txt permits path for general agents but sets Content-Signal ai-train=no and disallows named AI crawlers. Used observationally only; no model training, no raw redistribution.",
                "redistributable_raw": False,
            },
            {
                "source": "elbbarcs.com Nigel Richards endgame archive",
                "endpoints": ["GET https://elbbarcs.com/en/EndGame/statistics.htm", "GET https://elbbarcs.com/en/EndGame/description.htm"],
                "use": "Manual public context check; raw archive/RawData.zip not downloaded or used in quantitative corpus because it bundles restricted dictionaries and reuse terms were not verified.",
                "retrieval": "Public information pages inspected only.",
                "license_terms": "No raw redistribution; excluded from corpus to avoid restricted lexicon assets and terms concerns.",
                "redistributable_raw": False,
            },
            {
                "source": "Published WSC/WESPAC/cross-tables event records",
                "endpoints": [],
                "use": "Not separately scraped; some event/date context appears inside public annotated records, but systematic event-level verification was not performed.",
                "retrieval": "None beyond annotated metadata.",
                "license_terms": "Public event pages vary; no raw redistribution.",
                "redistributable_raw": False,
            },
        ],
        "identity_evidence": {
            "Nigel Richards cross-tables filter": "Exact full-name match on ListAnnotatedGames player_names; near-name annotations (e.g., Nigel Roy, Nigel Peltier) excluded; name-order/metadata variants such as 'Nigel_Richard' resolved to metadata name when token overlaps.",
            "Woogles TheScrabblePlayer100": "ProfileService returned full_name='Nigel Richards', first_name='Nigel', last_name='Richards', country_code='my', user_id='HShy4fjNmFdrZJ63qkECET'. This is self-reported profile text and not conclusive identity proof; kept as separate unverified native sample.",
            "Woogles thescrabbleplayer": "Distinct profile with blank full_name and different user_id; excluded.",
        },
        "manifest_summary": manifest_summary,
        "manifest_status_counts": {f"{k[0]}|{k[1]}": v for k, v in status_counts.items()},
        "coverage_by_platform": dict(Counter(g.get("source", "") for g in games)),
        "woogles_cross_tables_verification": verify_stats,
        "woogles_native_recent_metadata": native_games_meta,
        "raw_cache_policy": "Raw downloads live only in local temp cache; committed artifacts are derived tables/summaries/report/scripts, never raw GCG/notes.",
        "privacy": "Only public game records. Rack data parsed for retrospective description only; no production/public-information feature uses historical opponent racks or hidden tiles.",
        "lexicon_policy": "No restricted lexicon files read or redistributed. Lexicon labels are taken from public headers/metadata; lexicon-family mismatch is reported explicitly.",
    }
    for plat, s in manifest_summary.items():
        if s.get("first_fetched_at"):
            prov["retrieval_date"] = s["first_fetched_at"][:10]
            break
    return prov


def verification_stats(cache: Path) -> dict:
    vdir = cache / "woogles_verify"
    stats = {"verified_ids": 0, "match_moves": 0, "match_lexicon": 0, "checked": []}
    if not vdir.exists():
        return stats

    def move_lines(txt: str):
        out = []
        for ln in txt.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
            if ln.startswith(">"):
                out.append(re.sub(r"\s+", " ", ln.strip()))
        return out

    for f in sorted(vdir.glob("*.json")):
        try:
            obj = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        gid = obj.get("id")
        gcg = obj.get("gcg", "")
        wlex = obj.get("lexicon", "")
        rawp = cache / "gcg" / f"{gid}.gcg"
        if not rawp.exists():
            continue
        raw = rawp.read_text(encoding="utf-8", errors="replace")
        m1, m2 = move_lines(gcg), move_lines(raw)
        mm = re.search(r"^#lexicon\s+(\S+)", raw, re.M)
        rlex = mm.group(1) if mm else ""
        stats["verified_ids"] += 1
        move_ok = (m1 == m2)
        lex_ok = (wlex == rlex) or (not rlex)
        stats["match_moves"] += int(move_ok)
        stats["match_lexicon"] += int(lex_ok)
        stats["checked"].append({"id": gid, "moves_match": move_ok, "woogles_lexicon": wlex, "crosstables_lexicon": rlex})
    return stats


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE)
    ap.add_argument("--available-only", action="store_true")
    args = ap.parse_args()
    cache = args.cache_dir
    plan, metas, control_ids = load_metadata(cache)
    missing = [gid for gid in plan["selected_ids"] if not (cache / "gcg" / f"{gid}.gcg").exists()]
    if missing and not args.available_only:
        raise SystemExit(f"Missing {len(missing)} cached GCGs; run fetch first. First missing: {missing[:10]}")
    all_games = []
    all_events = []
    parse_errors = []
    for gid in plan["selected_ids"]:
        if missing and gid in missing:
            continue
        p = cache / "gcg" / f"{gid}.gcg"
        if not p.exists():
            continue
        try:
            txt = p.read_text(encoding="utf-8", errors="replace")
            gm = parse_gcg(int(gid), txt, metas.get(int(gid)))
            if int(gid) in control_ids:
                gm["source"] = "control_pool"
                for ev in gm["events"]:
                    ev["source"] = "control_pool"
            all_games.append(gm)
            all_events.extend(gm["events"])
        except Exception as e:
            parse_errors.append({"game_id": gid, "error": repr(e)})
    # Optional Woogles-native self-reported account GCGs (unverified).
    native_dir = cache / "woogles_native_gcg"
    native_games = 0
    if native_dir.exists():
        for f in sorted(native_dir.glob("*.json"), key=lambda p: p.stem):
            try:
                obj = json.loads(f.read_text(encoding="utf-8"))
            except Exception as e:
                parse_errors.append({"game_id": f.stem, "error": "native_json:" + repr(e)})
                continue
            gid = obj.get("game_id", f.stem)
            gcg = obj.get("gcg")
            if not gcg:
                continue
            try:
                meta = {
                    "lexicon": obj.get("lexicon", ""),
                    "_source": "woogles_native_unverified",
                    "player_names": obj.get("player_names") or [],
                }
                gm = parse_gcg(f"woogles_native_{gid}", gcg, meta)
                gm["source"] = "woogles_native_unverified"
                for ev in gm["events"]:
                    ev["source"] = "woogles_native_unverified"
                all_games.append(gm)
                all_events.extend(gm["events"])
                native_games += 1
            except Exception as e:
                parse_errors.append({"game_id": gid, "error": "native:" + repr(e)})
    engine_events = parse_engine_reference()
    by_group = defaultdict(list)
    for ev in all_events:
        if not ev.get("is_turn"):
            continue
        g = classify_group(ev.get("actor", ""), ev.get("source", ""))
        if g == "other_opponent":
            continue
        ev2 = dict(ev)
        ev2["_group"] = g
        ev2["lex_family"] = lex_family(ev2.get("lexicon", ""))
        by_group[g].append(ev2)
    for ev in engine_events:
        ev2 = dict(ev)
        ev2["_group"] = "engine_m1476_search"
        ev2["lex_family"] = "engine"
        by_group["engine_m1476_search"].append(ev2)
    groups_main = ["nigel", "elite_other", "control", "woogles_native_nigel_unverified", "engine_m1476_search"]
    groups_present = [g for g in groups_main if by_group.get(g)]
    all_play_events = [e for e in all_events if e.get("event_kind") == "play" and e.get("is_turn")]
    context_turns = [e for e in all_events if e.get("is_turn") and not e.get("is_challenged")]
    summary = {
        "study": STUDY_ID,
        "stage": "exploration",
        "analysis_type": "retrospective archival descriptive; public-information boundaries for any engine proposal",
        "n_games_parsed": len(all_games),
        "n_native_unverified_games_parsed": native_games,
        "n_turn_events": sum(1 for e in all_events if e.get("is_turn")),
        "n_valid_turn_events": len(context_turns),
        "parse_errors": parse_errors,
        "groups": {},
        "scopes": {},
        "comparisons": {},
        "gate_coverage": {},
        "engine_reference_available": bool(engine_events),
        "notes": [
            "All estimates are descriptive retrospective relationships, not causal effects or strength claims.",
            "Bootstrap intervals are 95% percentile intervals over game-cluster resamples (2000 replicates, fixed seed 20261228); they quantify corpus-sampling uncertainty conditional on the selected public corpus, not tournament-universe uncertainty.",
            "GCG endgame convention varies: some records credit the winner with twice the opponent leftover and omit the loser debit (margin preserved, absolute totals inflated), while others record explicit winner credit and loser debit. Final margin/win-loss in raw cumulative scores is preserved in both cases; absolute final totals may be inflated in legacy records.",
            "A few GCG files omit the opponent side of a challenge-bonus adjustment; score-margin context variables are therefore approximate in those records.",
            "No restricted lexicon was read. Lexical features are orthographic/rack-composition/geometry proxies only; no word validity, hook, or dictionary-stem claims are made.",
            "Rack/leave features are retrospective archival descriptors; no engine proposal should use historical opponent racks or hidden information.",
        ],
    }
    for g in groups_main:
        grows = by_group.get(g, [])
        if not grows and g not in ("woogles_native_nigel_unverified",):
            continue
        ggames = {r.get("game_id") for r in grows if r.get("game_id")}
        allg = [gm for gm in all_games if any(classify_group(ev.get("actor", ""), ev.get("source", "")) == g for ev in gm["events"])]
        lex_game = Counter(gm.get("lexicon", "") for gm in allg)
        summary["groups"][g] = {
            "games": len(ggames),
            "turns": sum(1 for r in grows if not r.get("is_challenged")),
            "turn_events_with_challenged": len(grows),
            "play_turns": sum(1 for r in grows if r.get("event_kind") == "play" and not r.get("is_challenged")),
            "challenged_plays": sum(1 for r in grows if r.get("is_challenged")),
            "exchange_events": sum(1 for r in grows if r.get("event_kind") == "exchange"),
            "pass_events": sum(1 for r in grows if r.get("event_kind") == "pass"),
            "lexicons_by_game": dict(lex_game),
            "lexicons_by_turn": dict(Counter((r.get("lexicon", "") or "") for r in grows)),
            "lexicon_families": dict(Counter(r.get("lex_family", "") for r in grows)),
            "play_turns_missing_leave": sum(1 for r in grows if r.get("event_kind") == "play" and not r.get("is_challenged") and not r.get("leave_valid")),
            "clock_turns_with_structured_time": 0,
            "notes_present_games": sum(1 for x in allg if x.get("notes", 0) > 0) if g != "engine_m1476_search" else None,
            "opponents_unique": len({r.get("opponent") for r in grows if r.get("opponent")}),
        }
    for scope in ("all", "csw", "csw15_plus"):
        gdict = {g: rows for g, rows in by_group.items() if g in groups_present and (g != "engine_m1476_search" or scope == "all")}
        if gdict:
            summary["scopes"][scope] = compute_group_metrics(gdict, scope)
    pairs = [("nigel", "elite_other"), ("nigel", "control"), ("elite_other", "control"),
             ("nigel", "engine_m1476_search"), ("elite_other", "engine_m1476_search")]
    for scope in ("all", "csw", "csw15_plus"):
        comp = {}
        for a, b in pairs:
            if a not in by_group or b not in by_group:
                continue
            if scope != "all" and (a == "engine_m1476_search" or b == "engine_m1476_search"):
                continue
            ra = filter_scope(by_group[a], scope)
            rb = filter_scope(by_group[b], scope)
            if not ra or not rb:
                continue
            cm = {}
            for m in METRICS:
                cm[m] = bootstrap_diff_ci(ra, rb, m)
            oa = [r for r in ra if r.get("event_kind") == "play" and r.get("is_opening") and not r.get("is_challenged")]
            ob = [r for r in rb if r.get("event_kind") == "play" and r.get("is_opening") and not r.get("is_challenged")]
            for m in OPENING_METRICS:
                cm[m] = bootstrap_diff_ci(oa, ob, m, opening=True)
            comp[f"{a}_minus_{b}"] = cm
        if comp:
            summary["comparisons"][scope] = comp
    summary["gate_coverage"] = {
        "total_games_parsed": len(all_games),
        "native_unverified_games_parsed": native_games,
        "selected_ids_requested": len(plan["selected_ids"]),
        "selected_ids_parsed": sum(1 for g in all_games if isinstance(g["game_id"], int)),
        "games_with_zero_play_turns": sum(1 for g in all_games if g.get("n_play_turns", 0) == 0),
        "play_turns_all": len(all_play_events),
        "play_turns_challenged": sum(1 for e in all_play_events if e.get("is_challenged")),
        "play_turns_valid": sum(1 for e in all_play_events if not e.get("is_challenged")),
        "play_turns_with_rack_consistent": sum(1 for e in all_play_events if not e.get("is_challenged") and e.get("consistent_rack")),
        "play_turns_with_leave_valid": sum(1 for e in all_play_events if not e.get("is_challenged") and e.get("leave_valid")),
        "play_turns_missing_or_inconsistent_leave": sum(1 for e in all_play_events if not e.get("is_challenged") and not e.get("leave_valid")),
        "play_turns_board_inconsistent": sum(1 for e in all_play_events if not e.get("is_challenged") and e.get("board_consistent") is False),
        "structured_clock_fields_in_gcg": 0,
        "games_with_notes": sum(1 for g in all_games if g.get("notes", 0) > 0),
        "games_with_incomplete_flag": sum(1 for g in all_games if g.get("incomplete_flag")),
        "games_with_parse_warnings": sum(1 for g in all_games if g.get("warnings")),
        "total_parse_warnings": sum(len(g.get("warnings", [])) for g in all_games),
        "endgame_adjustment_styles": dict(Counter(g.get("endgame_adjustment_style", "") for g in all_games)),
        "coordinate_transposed_games": sum(1 for g in all_games if g.get("coordinate_transposed")),
        "raw_first_play_orientations": dict(Counter(g.get("raw_first_play_orientation") for g in all_games)),
        "raw_opening_orientations": dict(Counter(g.get("raw_opening_orientation") for g in all_games if g.get("raw_opening_orientation"))),
        "warning_examples": [w for g in all_games for w in g.get("warnings", [])][:20],
    }
    summary["coverage_identity"] = {
        "cross_tables_list_counts_by_player": plan.get("counts"),
        "selected_unique_games": plan.get("selected_unique"),
        "selected_lexicons": plan.get("selected_lexicons"),
        "control_pool_pages": plan.get("control_pool_pages"),
        "control_total_pages": plan.get("control_total_pages"),
    }
    prov = build_provenance(cache, plan, all_games, metas, verification_stats(cache))
    summary["provenance"] = prov
    summary["design"] = {
        "players": ELITE,
        "nigel_filter": "Exact full-name match 'Nigel Richards' on annotated game metadata; all available pages (6 pages, 580 exact games).",
        "other_elite_sampling": "Deterministic systematic sample of up to 120 games per player across id-sorted lists (seed 20261228); all selected unique games retained.",
        "control_sampling": "10 evenly spaced catalogue pages among 513, excluding focal elite names, deterministic systematic sample of up to 250 games.",
        "group_definition": "nigel = turns by Nigel Richards in selected games; elite_other = turns by the five other focal elite players in selected games (includes games against Nigel); control = turns by either non-focal player in selected control games; engine_m1476_search = Mitsake Search turns from local M1476 main-control export (not strength evidence).",
        "matched_sensitivities": "All lexicons; CSW-family; modern CSW15+ subset; phase-stratified tables; note annotated-corpus selection bias and lexicon-family mismatch.",
        "uncertainty": "95% game-cluster bootstrap percentile intervals (2000 replicates, seed 20261228); descriptive, not confirmatory.",
        "public_information_boundary": "Rack and leave fields are retrospective archival descriptors; no proposed engine feature may use historical opponent racks or hidden tiles.",
        "retrospective_vs_production": "Descriptive archival study only; no engine code/default/seeds/active queue changed; no official strength claim.",
    }
    write_derived(all_games, all_events, engine_events, cache, summary)
    print(json.dumps({
        "games": len(all_games),
        "native_unverified_games": native_games,
        "valid_turns": len(context_turns),
        "play_turns": len(all_play_events),
        "groups": {g: summary["groups"][g]["turns"] for g in summary["groups"]},
        "parse_errors": len(parse_errors),
        "warnings": summary["gate_coverage"]["total_parse_warnings"],
        "warning_examples": summary["gate_coverage"]["warning_examples"][:5],
        "endgame_styles": summary["gate_coverage"]["endgame_adjustment_styles"],
        "derived": str(STUDY_DIR / "derived"),
    }, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
