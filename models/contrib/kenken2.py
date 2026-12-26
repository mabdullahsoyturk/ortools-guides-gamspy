"""KenKen: latin square of order 6 with arithmetic cages (kenken2.py).

The operation of a cage is not given: the result can be the sum or the product, and in a cage of two cells also the
difference or the quotient. All digit combinations that give the result are listed, and each cage selects one of them.
"""

from itertools import product
from math import prod

import _b_latin
import _b_solutions
import gamspy as gp

SIZE = 6
CAGES = [
    (11, "11 21"),
    (2, "12 13"),
    (20, "14 24"),
    (6, "15 16 26 36"),
    (3, "22 23"),
    (3, "25 35"),
    (240, "31 32 41 42"),
    (6, "33 34"),
    (6, "43 53"),
    (7, "44 54 55"),
    (30, "45 46"),
    (6, "51 52"),
    (9, "56 66"),
    (8, "61 62 63"),
    (2, "64 65"),
]  # result and cells (row and column)


def fits(digits, result):
    if len(digits) == 2:
        a, b = digits
        return result in (a + b, a * b, a - b, b - a) or a * result == b or b * result == a
    return result in (sum(digits), prod(digits))


def solve():
    m = gp.Container()
    r, c, v, is_value, equations = _b_latin.build(m, SIZE, [])
    options = {
        f"k{n}": [digits for digits in product(range(1, SIZE + 1), repeat=len(cage.split())) if fits(digits, result)]
        for n, (result, cage) in enumerate(CAGES, 1)
    }
    k = gp.Set(m, "k", records=list(options), description="cages")
    o = gp.Set(m, "o", records=[f"o{n}" for n in range(1, max(map(len, options.values())) + 1)], description="options")
    allowed = gp.Set(
        m,
        "allowed",
        domain=[k, o],
        records=[(cage, f"o{n + 1}") for cage in options for n in range(len(options[cage]))],
    )
    cells = {f"k{n}": [(f"r{i}", f"c{j}") for i, j in cage.split()] for n, (_, cage) in enumerate(CAGES, 1)}
    inside = gp.Set(m, "inside", domain=[k, r, c], records=[(cage, *cell) for cage in cells for cell in cells[cage]])
    records = [
        (cage, f"o{n}", *cell, digit)
        for cage in options
        for n, digits in enumerate(options[cage], 1)
        for cell, digit in zip(cells[cage], digits)
    ]
    digit_in = gp.Set(m, "digit_in", domain=[k, o, r, c, v], records=records, description="option o puts v in the cell")
    choose = gp.Variable(m, "choose", type="binary", domain=[k, o], description="cage k uses option o")
    one_option = gp.Equation(m, "one_option", domain=k)
    one_option[k] = gp.Sum(allowed[k, o], choose[k, o]) == 1
    link = gp.Equation(m, "link", domain=[k, r, c, v])
    link[k, r, c, v].where[inside[k, r, c]] = is_value[r, c, v] == gp.Sum(digit_in[k, o, r, c, v], choose[k, o])
    model = gp.Model(m, "kenken", equations=[*equations, one_option, link], problem="MIP", sense="feasibility")
    solutions = _b_solutions.grids(model, is_value, SIZE, SIZE)
    return {"n_solutions": len(solutions), "grids": solutions}


if __name__ == "__main__":
    print(solve())
