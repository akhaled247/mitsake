"""Small independent English-rules oracle. No engine imports.

Cells are (row, column) pairs. Capitals are face tiles, lower case denotes
designated blanks, '?' unplayed blanks. Actions are sorted tuples of
(cell, character) pairs. The empty tuple means pass in the bagless solver.
"""

from collections import Counter
from functools import cache
from itertools import combinations, product
from math import prod

POINTS = {
    letter: value
    for value, group in (
        (1, "AEILNORSTU"), (2, "DG"), (3, "BCMP"), (4, "FHVWY"),
        (5, "K"), (8, "JX"), (10, "QZ"),
    )
    for letter in group
}


def premium(cell):
    # Entries in one eighth of the board, reflected about both axes.
    r, c = sorted(min(x, 14 - x) for x in cell)
    if (r, c) in {(0, 0), (0, 7)}:
        return 1, 3
    if r == c and r in (1, 2, 3, 4, 7):
        return 1, 2
    if (r, c) in {(1, 5), (5, 5)}:
        return 3, 1
    if (r, c) in {(0, 3), (2, 6), (3, 7), (6, 6)}:
        return 2, 1
    return 1, 1


def value(letters):
    return sum(POINTS.get(x, 0) for x in letters)


def physical(face):
    return "?" if face.islower() else face


def _assign(need, rack):
    # Enumerate *positions* occupied by blanks, including voluntary blanks.
    for count in range(min(len(need), rack.count("?")) + 1):
        for blanks in combinations(range(len(need)), count):
            play = tuple((sq, ch.lower() if i in blanks else ch)
                         for i, (sq, ch) in enumerate(need))
            if not (Counter(physical(ch) for _, ch in play) - Counter(rack)):
                yield play


def _line(board, cell, direction):
    r, c = cell
    i, j = direction
    while (r - i, c - j) in board:
        r, c = r - i, c - j
    run = []
    while (r, c) in board:
        run.append((r, c))
        r, c = r + i, c + j
    return tuple(run)


def _score(board, play, words):
    combined = dict(board)
    combined.update(play)
    new = dict(play)
    # A one-tile move can make two words. A long main word only counts once.
    lines = {_line(combined, sq, axis) for sq in new for axis in ((0, 1), (1, 0))}
    connected = (7, 7) in new and not board
    total = 50 if len(new) == 7 else 0
    for line in lines:
        if len(line) == 1:
            continue
        if "".join(combined[sq].upper() for sq in line) not in words:
            return None
        connected |= any(sq in board for sq in line)
        base = sum(POINTS.get(combined[sq], 0) * (premium(sq)[0] if sq in new else 1)
                   for sq in line)
        total += base * prod(premium(sq)[1] for sq in line if sq in new)
    return total if connected else None


def plays(board, rack, words):
    """Place each entire dictionary word at every offset, without anchors."""
    found = {}
    for word in words:
        if len(word) < 2 or len(word) > 15:
            continue
        for dr, dc in ((0, 1), (1, 0)):
            for r, c in product(range(15 - dr * (len(word) - 1)),
                                range(15 - dc * (len(word) - 1))):
                if (r - dr, c - dc) in board or (r + dr * len(word), c + dc * len(word)) in board:
                    continue
                holes = []
                for k, letter in enumerate(word):
                    cell = (r + dr * k, c + dc * k)
                    if cell in board:
                        if board[cell].upper() != letter:
                            break
                    else:
                        holes.append((cell, letter))
                else:
                    if not holes or len(holes) > len(rack):
                        continue
                    if not board and not any(sq == (7, 7) for sq, _ in holes):
                        continue
                    for action in _assign(holes, rack):
                        score = _score(board, action, words)
                        if score is not None:
                            found[action] = score
    return found


def exchanges(rack, bag_size):
    return {tuple(sorted(group)) for n in range(1, len(rack) + 1)
            for group in combinations(rack, n)} if bag_size >= 7 else set()


def endgame(board, rack, other, words, zeroes=0):
    """Every root action's future spread increment, for the player to move.

    Enumerate the complete game tree, including passes. Only memoize identical
    subgames and word fits. No windows, pruning, or greedy evaluations.
    """
    @cache
    def moves(cells, hand):
        return {(): 0, **plays(dict(cells), hand, words)}

    @cache
    def solve(cells, hand, opponent, streak):
        values = {}
        for action, score in moves(cells, hand).items():
            left = hand
            for _, letter in action:
                left = left.replace(physical(letter), "", 1)
            next_streak = streak + 1 if score == 0 else 0
            if not left:
                gain = 2 * value(opponent)
            elif next_streak == 6:
                gain = value(opponent) - value(left)
            else:
                after = tuple(sorted(cells + action))
                gain = -max(solve(after, opponent, left, next_streak).values())
            values[action] = score + gain
        return values

    return solve(tuple(sorted(board.items())), "".join(sorted(rack)), "".join(sorted(other)), zeroes)
