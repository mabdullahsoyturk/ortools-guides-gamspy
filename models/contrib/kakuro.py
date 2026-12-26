"""Kakuro: runs of different digits with given sums (kakuro.py)."""

import _b_solutions
import gamspy as gp

SIZE = 7
RUNS = [
    (16, "11 12"),
    (24, "15 16 17"),
    (17, "21 22"),
    (29, "24 25 26 27"),
    (35, "31 32 33 34 35"),
    (7, "42 43"),
    (8, "45 46"),
    (16, "53 54 55 56 57"),
    (21, "61 62 63 64"),
    (5, "66 67"),
    (6, "71 72 73"),
    (3, "76 77"),
    (23, "11 21 31"),
    (30, "12 22 32 42"),
    (27, "15 25 35 45 55"),
    (12, "16 26"),
    (16, "17 27"),
    (17, "24 34"),
    (15, "33 43 53 63 73"),
    (12, "46 56 66 76"),
    (7, "54 64"),
    (7, "57 67 77"),
    (11, "61 71"),
    (10, "62 72"),
]  # sum and cells (row and column)


def solve():
    m = gp.Container()
    r = gp.Set(m, "r", records=[f"r{k}" for k in range(1, SIZE + 1)], description="rows")
    c = gp.Set(m, "c", records=[f"c{k}" for k in range(1, SIZE + 1)], description="columns")
    v = gp.Set(m, "v", records=range(1, 10), description="digits")
    k = gp.Set(m, "k", records=[f"k{n}" for n in range(1, len(RUNS) + 1)], description="runs")
    cells = [(f"k{n}", f"r{i}", f"c{j}") for n, (_, run) in enumerate(RUNS, 1) for i, j in run.split()]
    inside = gp.Set(m, "inside", domain=[k, r, c], records=cells)
    white = gp.Set(
        m, "white", domain=[r, c], records=sorted({cell[1:] for cell in cells}), description="cells in a run"
    )
    total = gp.Parameter(m, "total", domain=k, records=[(f"k{n}", run[0]) for n, run in enumerate(RUNS, 1)])
    is_value = gp.Variable(m, "is_value", type="binary", domain=[r, c, v])
    one_value = gp.Equation(m, "one_value", domain=[r, c])
    one_value[white[r, c]] = gp.Sum(v, is_value[r, c, v]) == 1
    run_sum = gp.Equation(m, "run_sum", domain=k)
    run_sum[k] = gp.Sum((inside[k, r, c], v), v.val * is_value[r, c, v]) == total[k]
    different = gp.Equation(m, "different", domain=[k, v])
    different[k, v] = gp.Sum(inside[k, r, c], is_value[r, c, v]) <= 1
    model = gp.Model(m, "kakuro", equations=[one_value, run_sum, different], problem="MIP", sense="feasibility")
    solutions = _b_solutions.grids(model, is_value, SIZE, SIZE)
    return {"n_solutions": len(solutions), "grids": solutions}


if __name__ == "__main__":
    print(solve())
