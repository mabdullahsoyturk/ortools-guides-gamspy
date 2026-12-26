"""All solutions of SEND + MORE = MONEY in the number bases 8 to 16 (send_more_money_any_base.py).

The digits are listed in the order of the letters S, E, N, D, M, O, R, Y.
"""

import _a_pool
import gamspy as gp

LETTERS = "SENDMORY"
WORDS = {"SEND": 1, "MORE": 1, "MONEY": -1}
BASES = range(8, 17)


def solutions(base):
    weight = dict.fromkeys(LETTERS, 0)
    for word, sign in WORDS.items():
        for power, letter in enumerate(reversed(word)):
            weight[letter] += sign * base**power

    m = gp.Container()
    a = gp.Set(m, "a", records=list(LETTERS), description="letters")
    d = gp.Set(m, "d", records=range(base), description="digits")
    w = gp.Parameter(m, "w", domain=a, records=list(weight.items()), description="net place value")
    x = gp.Variable(m, "x", type="binary", domain=[a, d], description="letter a stands for digit d")
    x.fx["S", "0"] = 0
    x.fx["M", "0"] = 0

    one_digit = gp.Equation(m, "one_digit", domain=a)
    one_digit[a] = gp.Sum(d, x[a, d]) == 1
    different = gp.Equation(m, "different", domain=d)
    different[d] = gp.Sum(a, x[a, d]) <= 1
    addition = gp.Equation(m, "addition")
    addition[...] = gp.Sum([a, d], w[a] * d.val * x[a, d]) == 0
    model = gp.Model(m, "money", equations=[one_digit, different, addition], problem="MIP", sense="feasibility")
    found = []
    for (levels,) in _a_pool.enumerate_solutions(model, x):
        digit = _a_pool.chosen(levels)
        assert sum(weight[c] * digit[c] for c in LETTERS) == 0
        found.append(" ".join(str(digit[c]) for c in LETTERS))
    return sorted(found)


def solve():
    return {f"base_{base}": solutions(base) for base in BASES}


if __name__ == "__main__":
    print(solve())
