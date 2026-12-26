"""Latin square of order n, the common part of several number puzzles."""

import gamspy as gp


def build(m, n, given=()):
    """Return the sets r, c, v, the binary variable is_value[r, c, v] and the equations.

    `given` lists fixed cells as (row, column, value), counted from 1.
    """
    r = gp.Set(m, "r", records=[f"r{k}" for k in range(1, n + 1)], description="rows")
    c = gp.Set(m, "c", records=[f"c{k}" for k in range(1, n + 1)], description="columns")
    v = gp.Set(m, "v", records=range(1, n + 1), description="values")
    is_value = gp.Variable(m, "is_value", type="binary", domain=[r, c, v], description="cell has value v")
    for i, j, value in given:
        is_value.lo[f"r{i}", f"c{j}", str(value)] = 1
    one_value = gp.Equation(m, "one_value", domain=[r, c])
    one_value[r, c] = gp.Sum(v, is_value[r, c, v]) == 1
    once_per_row = gp.Equation(m, "once_per_row", domain=[r, v])
    once_per_row[r, v] = gp.Sum(c, is_value[r, c, v]) == 1
    once_per_column = gp.Equation(m, "once_per_column", domain=[c, v])
    once_per_column[c, v] = gp.Sum(r, is_value[r, c, v]) == 1
    return r, c, v, is_value, [one_value, once_per_row, once_per_column]


def given_cells(puzzle):
    """The nonzero cells of a grid as (row, column, value), counted from 1."""
    return [(i, j, x) for i, row in enumerate(puzzle, 1) for j, x in enumerate(row, 1) if x]
