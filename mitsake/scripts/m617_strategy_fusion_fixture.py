"""Exact finite fixture for clairvoyant determinization versus information sets."""

from fractions import Fraction


HIDDEN_STATES = (0, 1)
PRIOR = {0: Fraction(1, 2), 1: Fraction(1, 2)}
PAYOFF_X = {
    0: {"A": Fraction(1), "B": Fraction(0)},
    1: {"A": Fraction(0), "B": Fraction(1)},
}
PAYOFF_SAFE = {0: Fraction(3, 4), 1: Fraction(3, 4)}


def expected(values):
    return sum((PRIOR[h] * values[h] for h in HIDDEN_STATES), Fraction(0))


def main():
    clairvoyant_x = expected({h: max(PAYOFF_X[h].values()) for h in HIDDEN_STATES})
    information_set_x_by_action = {
        action: expected({h: PAYOFF_X[h][action] for h in HIDDEN_STATES})
        for action in ("A", "B")
    }
    information_set_x = max(information_set_x_by_action.values())
    safe = expected(PAYOFF_SAFE)

    assert clairvoyant_x == Fraction(1)
    assert information_set_x_by_action == {"A": Fraction(1, 2), "B": Fraction(1, 2)}
    assert information_set_x == Fraction(1, 2)
    assert safe == Fraction(3, 4)
    assert clairvoyant_x > safe > information_set_x

    print({
        "clairvoyant_X": str(clairvoyant_x),
        "information_set_X": str(information_set_x),
        "information_set_action_values": {k: str(v) for k, v in information_set_x_by_action.items()},
        "safe": str(safe),
        "clairvoyant_choice": "X",
        "information_set_choice": "SAFE",
        "mechanism": "PASS",
        "scope": "abstract fixture only; no Scrabble strength inference",
    })


if __name__ == "__main__":
    main()
