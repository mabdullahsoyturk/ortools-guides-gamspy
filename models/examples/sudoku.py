"""Sudoku (sudoku_sat.py)."""

import gamspy as gp

GRID = [
    [0, 6, 0, 0, 5, 0, 0, 2, 0],
    [0, 0, 0, 3, 0, 0, 0, 9, 0],
    [7, 0, 0, 6, 0, 0, 0, 1, 0],
    [0, 0, 6, 0, 3, 0, 4, 0, 0],
    [0, 0, 4, 0, 7, 0, 1, 0, 0],
    [0, 0, 5, 0, 9, 0, 8, 0, 0],
    [0, 4, 0, 0, 0, 1, 0, 0, 6],
    [0, 3, 0, 0, 0, 8, 0, 0, 0],
    [0, 2, 0, 0, 4, 0, 0, 5, 0],
]


def solve():
    line = range(9)
    m = gp.Container()
    r = gp.Set(m, "r", records=[f"r{k}" for k in line], description="rows")
    c = gp.Set(m, "c", records=[f"c{k}" for k in line], description="columns")
    b = gp.Set(m, "b", records=[f"b{k}" for k in line], description="blocks")
    d = gp.Set(m, "d", records=range(1, 10), description="digits")
    block = [(f"b{3 * (i // 3) + j // 3}", f"r{i}", f"c{j}") for i in line for j in line]
    inside = gp.Set(m, "inside", domain=[b, r, c], records=block)
    x = gp.Variable(m, "x", type="binary", domain=[r, c, d])
    given = [(f"r{i}", f"c{j}", GRID[i][j]) for i in line for j in line if GRID[i][j]]
    x.lo[gp.Set(m, "given", domain=[r, c, d], records=given)[r, c, d]] = 1

    cell = gp.Equation(m, "cell", domain=[r, c])
    cell[r, c] = gp.Sum(d, x[r, c, d]) == 1
    row = gp.Equation(m, "row", domain=[r, d])
    row[r, d] = gp.Sum(c, x[r, c, d]) == 1
    column = gp.Equation(m, "column", domain=[c, d])
    column[c, d] = gp.Sum(r, x[r, c, d]) == 1
    box = gp.Equation(m, "box", domain=[b, d])
    box[b, d] = gp.Sum(inside[b, r, c], x[r, c, d]) == 1
    model = gp.Model(m, "sudoku", equations=[cell, row, column, box], problem="MIP", sense="feasibility")
    model.solve()
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"grid": (x.toDense().argmax(axis=2) + 1).tolist()}


if __name__ == "__main__":
    print(solve())
