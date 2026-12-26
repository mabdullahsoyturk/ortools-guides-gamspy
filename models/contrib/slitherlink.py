"""Slitherlink: a closed loop along the grid lines, each clue counts the loop edges around its cell (slitherlink.py).

Three puzzles. Every node has degree 0 or 2; the single path constraint of upstream becomes connectivity cuts, which are
added until the solution is one loop. The parity of the edges in a row or column of cells is implied and left out. Each
loop found is excluded and the model solved again, so that all solutions are counted.
"""

import _b_loop
import gamspy as gp

PUZZLES = {
    "small": [
        "32.3",
        "...2",
        "3...",
        "3.31",
    ],
    "medium": [
        ".0.1..1.",
        ".3..23.2",
        "..0....0",
        ".3..0...",
        "...3..0.",
        "1....3..",
        "3.13..3.",
        ".0..3.3.",
    ],
    "big": [
        "3...2.1.12",
        "1.0.3.20..",
        ".3......3.",
        "20.3.23...",
        "...111..33",
        "23..223...",
        "...12.2.33",
        ".2......2.",
        "..11.2.1.3",
        "33.1.2...2",
    ],
}


def solve_puzzle(clues):
    rows, columns = len(clues), len(clues[0])
    m = gp.Container()
    loop = _b_loop.Loop(m, {(i, j) for i in range(rows + 1) for j in range(columns + 1)})
    n, k = loop.n, loop.k
    given = [(i, j, x) for i, row in enumerate(clues) for j, x in enumerate(row) if x != "."]
    label = {node: name for name, node in loop.names.items()}
    around = []
    for i, j, _ in given:
        corners = [
            ((i, j), (i, j + 1)),
            ((i + 1, j), (i + 1, j + 1)),
            ((i, j), (i + 1, j)),
            ((i, j + 1), (i + 1, j + 1)),
        ]
        around += [(f"cell{i + 1}_{j + 1}", label[a], label[b]) for a, b in corners]
    cell = gp.Set(m, "cell", records=[f"cell{i + 1}_{j + 1}" for i, j, _ in given], description="cells with a clue")
    side = gp.Set(m, "side", domain=[cell, n, n], records=around, description="edges around a cell")
    clue = gp.Parameter(m, "clue", domain=cell, records=[(f"cell{i + 1}_{j + 1}", int(x)) for i, j, x in given])
    count = gp.Equation(m, "count", domain=cell)
    count[cell] = gp.Sum(side[cell, n, k], loop.use[n, k]) == clue[cell]
    solutions = []
    while (edges := loop.solve([count], sense="feasibility")[1]) is not None:
        solutions.append([[*a, *b] for a, b in edges])
        loop.forbid(edges)
    return {"n_solutions": len(solutions), "loops": sorted(solutions)}


def solve():
    return {name: solve_puzzle(clues) for name, clues in PUZZLES.items()}


if __name__ == "__main__":
    print({name: (result["n_solutions"], len(result["loops"][0])) for name, result in solve().items()})
