"""All solutions of several word sums with one digit per letter (alphametic.py).

PROBLEMS holds the default problem and the test problems of the script. As upstream, the last word is the sum of the
other words, also when the problem has no equals sign.
"""

import re

import _a_pool
import gamspy as gp

PROBLEMS = [
    "SEND+MORE=MONEY",
    "SEND+MOST=MONEY",
    "VINGT+CINQ+CINQ=TRENTE",
    "EIN+EIN+EIN+EIN=VIER",
    "DONALD+GERALD=ROBERT",
    "SATURN+URANUS+NEPTUNE+PLUTO+PLANETS",
    "WRONG+WRONG=RIGHT",
]


def solutions(problem, base=10):
    """Digits of the letters in alphabetical order for each solution."""
    words = re.split(r"[\s+=]", problem)
    letters = sorted(set("".join(words)))
    weight = dict.fromkeys(letters, 0)
    for n, word in enumerate(words):
        for power, letter in enumerate(reversed(word)):
            weight[letter] += base**power * (-1 if n == len(words) - 1 else 1)

    m = gp.Container()
    a = gp.Set(m, "a", records=letters, description="letters")
    d = gp.Set(m, "d", records=range(base), description="digits")
    w = gp.Parameter(m, "w", domain=a, records=list(weight.items()), description="net place value")
    x = gp.Variable(m, "x", type="binary", domain=[a, d], description="letter a stands for digit d")
    for word in words:
        x.fx[word[0], "0"] = 0

    one_digit = gp.Equation(m, "one_digit", domain=a)
    one_digit[a] = gp.Sum(d, x[a, d]) == 1
    different = gp.Equation(m, "different", domain=d)
    different[d] = gp.Sum(a, x[a, d]) <= 1
    addition = gp.Equation(m, "addition")
    addition[...] = gp.Sum([a, d], w[a] * d.val * x[a, d]) == 0
    model = gp.Model(m, "alphametic", equations=[one_digit, different, addition], problem="MIP", sense="feasibility")
    found = []
    for (levels,) in _a_pool.enumerate_solutions(model, x):
        digit = _a_pool.chosen(levels)
        *terms, total = (sum(digit[c] * base**p for p, c in enumerate(reversed(word))) for word in words)
        assert sum(terms) == total, (problem, digit)
        found.append(" ".join(str(digit[c]) for c in letters))
    return sorted(found)


def solve():
    return {problem: solutions(problem) for problem in PROBLEMS}


if __name__ == "__main__":
    print({problem: len(found) for problem, found in solve().items()})
