"""Products a * b = c that contain each digit 1 to 9 exactly once (pandigital_numbers.py).

One model is solved for each pair of lengths of a and b. As upstream, all numbers are at most 9999 and a < b. Lengths
of zero or more than four digits, which upstream also tries, cannot have a solution and are skipped. The product is
linearized with part[i, d, j] = digit j if digit i of the first number is d, and 0 otherwise.
"""

import _a_pool
import gamspy as gp


def products(len1, len2):
    digits = 9
    m = gp.Container()
    d = gp.Set(m, "d", records=range(1, digits + 1), description="digits")
    i = gp.Set(m, "i", records=[f"p{n}" for n in range(digits)], description="positions in a, b and c")
    j = gp.Alias(m, "j", i)
    lengths = {"a": len1, "b": len2, "c": digits - len1 - len2}
    n = gp.Set(m, "n", records=list(lengths), description="numbers")
    labels = [(k, length - 1 - p) for k, length in lengths.items() for p in range(length)]
    belongs = gp.Set(m, "belongs", domain=[n, i], records=[(k, f"p{at}") for at, (k, _) in enumerate(labels)])
    place = gp.Parameter(m, "place", domain=i, records=[(f"p{at}", 10**p) for at, (_, p) in enumerate(labels)])
    x = gp.Variable(m, "x", type="binary", domain=[i, d], description="digit d is at position i")
    part = gp.Variable(m, "part", type="positive", domain=[i, d, j])

    one_digit = gp.Equation(m, "one_digit", domain=i)
    one_digit[i] = gp.Sum(d, x[i, d]) == 1
    different = gp.Equation(m, "different", domain=d)
    different[d] = gp.Sum(i, x[i, d]) == 1
    only_if = gp.Equation(m, "only_if", domain=[i, d, j])
    only_if[i, d, j].where[belongs["a", i] & belongs["b", j]] = part[i, d, j] <= digits * x[i, d]
    complete = gp.Equation(m, "complete", domain=[i, j])
    complete[i, j].where[belongs["a", i] & belongs["b", j]] = gp.Sum(d, part[i, d, j]) == gp.Sum(d, d.val * x[j, d])

    def value(name):
        return gp.Sum([belongs[name, i], d], place[i] * d.val * x[i, d])

    product = gp.Equation(m, "product")
    pairs = gp.Domain(i, d, j).where[belongs["a", i] & belongs["b", j]]
    product[...] = gp.Sum(pairs, place[i] * d.val * place[j] * part[i, d, j]) == value("c")
    smaller = gp.Equation(m, "smaller")
    smaller[...] = value("a") <= value("b") - 1
    model = gp.Model(m, "pandigital", equations=m.getEquations(), problem="MIP", sense="feasibility")
    found = []
    for (levels,) in _a_pool.enumerate_solutions(model, x):
        digit = _a_pool.chosen(levels)
        text = "".join(str(digit[f"p{at}"]) for at in range(digits))
        a, b, c = int(text[:len1]), int(text[len1 : len1 + len2]), int(text[len1 + len2 :])
        assert a * b == c
        found.append([a, b, c])
    return found


def solve():
    lengths = [(a, b) for a in range(1, 5) for b in range(1, 5) if 1 <= 9 - a - b <= 4]
    solutions = sorted(solution for pair in lengths for solution in products(*pair))
    return {"n_solutions": len(solutions), "solutions": solutions}


if __name__ == "__main__":
    print(solve())
