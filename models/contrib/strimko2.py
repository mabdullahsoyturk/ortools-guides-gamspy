"""Strimko: a latin square in which every stream also contains each value once (strimko2.py)."""

import _b_latin
import _b_solutions
import gamspy as gp

STREAMS = ["1122222", "1123332", "1413355", "4431355", "4666775", "6464557", "6647777"]
GIVEN = [
    (2, 1, 1),
    (2, 3, 7),
    (2, 5, 6),
    (2, 7, 4),
    (3, 2, 7),
    (3, 6, 1),
    (4, 1, 4),
    (4, 7, 5),
    (5, 2, 2),
    (5, 6, 6),
]


def solve():
    size = len(STREAMS)
    m = gp.Container()
    r, c, v, is_value, equations = _b_latin.build(m, size, GIVEN)
    s = gp.Set(m, "s", records=[f"s{k}" for k in range(1, size + 1)], description="streams")
    cells = [(f"s{x}", f"r{i}", f"c{j}") for i, row in enumerate(STREAMS, 1) for j, x in enumerate(row, 1)]
    stream = gp.Set(m, "stream", domain=[s, r, c], records=cells)
    once_per_stream = gp.Equation(m, "once_per_stream", domain=[s, v])
    once_per_stream[s, v] = gp.Sum(stream[s, r, c], is_value[r, c, v]) == 1
    model = gp.Model(m, "strimko", equations=[*equations, once_per_stream], problem="MIP", sense="feasibility")
    solutions = _b_solutions.grids(model, is_value, size, size)
    return {"n_solutions": len(solutions), "grids": solutions}


if __name__ == "__main__":
    print(solve())
