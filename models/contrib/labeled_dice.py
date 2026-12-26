"""Put 24 letters on four dice such that 13 words can be shown with one letter per die (labeled_dice.py)."""

import _a_pool
import gamspy as gp

WORDS = ["BUOY", "CAVE", "CELT", "FLUB", "FORK", "HEMP", "JUDY", "JUNK", "LIMN", "QUIP", "SWAG", "VISA", "WISH"]
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWY"


def solve():
    m = gp.Container()
    a = gp.Set(m, "a", records=list(LETTERS), description="letters")
    d = gp.Set(m, "d", records=range(4), description="dice")
    w = gp.Set(m, "w", records=WORDS, description="words")
    has = gp.Set(m, "has", domain=[w, a], records=[(word, c) for word in WORDS for c in word])
    x = gp.Variable(m, "x", type="binary", domain=[a, d], description="letter a is on die d")

    one_die = gp.Equation(m, "one_die", domain=a)
    one_die[a] = gp.Sum(d, x[a, d]) == 1
    six_letters = gp.Equation(m, "six_letters", domain=d)
    six_letters[d] = gp.Sum(a, x[a, d]) == 6
    different_dice = gp.Equation(m, "different_dice", domain=[w, d])
    different_dice[w, d] = gp.Sum(has[w, a], x[a, d]) == 1
    model = gp.Model(m, "dice", equations=m.getEquations(), problem="MIP", sense="feasibility")
    solutions = []
    for (levels,) in _a_pool.enumerate_solutions(model, x):
        die = _a_pool.chosen(levels)
        solutions.append(["".join(c for c in LETTERS if die[c] == k) for k in range(4)])
    return {"n_solutions": len(solutions), "solutions": sorted(solutions)}


if __name__ == "__main__":
    print(solve())
