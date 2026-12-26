"""Killer sudoku: latin square of order 9 with cages of different digits and given sums (killer_sudoku.py).

The upstream loop over the 3x3 blocks stops after two of the three block rows and columns, so only four of the nine
blocks are constrained. The model keeps this; the solution is still unique, and it satisfies all nine blocks.
"""

import _b_latin
import _b_solutions
import gamspy as gp

SIZE = 9
BLOCK_ROWS = BLOCK_COLUMNS = 2
CAGES = [
    (3, "11 12"),
    (15, "13 14 15"),
    (22, "16 25 26 35"),
    (4, "17 27"),
    (16, "18 28"),
    (15, "19 29 39 49"),
    (25, "21 22 31 32"),
    (17, "23 24"),
    (9, "33 34 44"),
    (8, "36 46 56"),
    (20, "37 38 47"),
    (6, "41 51"),
    (14, "42 43"),
    (17, "45 55 65"),
    (17, "48 57 58"),
    (13, "52 53 62"),
    (20, "54 64 74"),
    (12, "59 69"),
    (27, "61 71 81 91"),
    (6, "63 72 73"),
    (20, "66 76 77"),
    (6, "67 68"),
    (10, "75 84 85 94"),
    (14, "78 79 88 89"),
    (8, "82 92"),
    (16, "83 93"),
    (15, "86 87"),
    (13, "95 96 97"),
    (17, "98 99"),
]  # sum and cells (row and column)


def solve():
    m = gp.Container()
    r, c, v, is_value, equations = _b_latin.build(m, SIZE)
    b = gp.Set(m, "b", records=[f"b{i}{j}" for i in range(BLOCK_ROWS) for j in range(BLOCK_COLUMNS)])
    cells = [(i, j) for i in range(3 * BLOCK_ROWS) for j in range(3 * BLOCK_COLUMNS)]
    block = gp.Set(
        m, "block", domain=[b, r, c], records=[(f"b{i // 3}{j // 3}", f"r{i + 1}", f"c{j + 1}") for i, j in cells]
    )
    k = gp.Set(m, "k", records=[f"k{n}" for n in range(1, len(CAGES) + 1)], description="cages")
    records = [(f"k{n}", f"r{i}", f"c{j}") for n, (_, cage) in enumerate(CAGES, 1) for i, j in cage.split()]
    inside = gp.Set(m, "inside", domain=[k, r, c], records=records)
    total = gp.Parameter(m, "total", domain=k, records=[(f"k{n}", cage[0]) for n, cage in enumerate(CAGES, 1)])
    once_per_block = gp.Equation(m, "once_per_block", domain=[b, v])
    once_per_block[b, v] = gp.Sum(block[b, r, c], is_value[r, c, v]) == 1
    cage_sum = gp.Equation(m, "cage_sum", domain=k)
    cage_sum[k] = gp.Sum((inside[k, r, c], v), v.val * is_value[r, c, v]) == total[k]
    different = gp.Equation(m, "different", domain=[k, v])
    different[k, v] = gp.Sum(inside[k, r, c], is_value[r, c, v]) <= 1
    equations += [once_per_block, cage_sum, different]
    model = gp.Model(m, "killer", equations=equations, problem="MIP", sense="feasibility")
    solutions = _b_solutions.grids(model, is_value, SIZE, SIZE)
    return {"n_solutions": len(solutions), "grids": solutions}


if __name__ == "__main__":
    print(solve())
