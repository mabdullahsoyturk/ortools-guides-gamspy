"""Path that visits every cell of a grid once, moving to a neighbouring cell in each step."""

import gamspy as gp


def solve(cells, neighbours, positions, before=()):
    """Return the list of cells in visiting order.

    `neighbours` is a list of cell pairs, `positions` maps cells to a fixed step, and for each pair (a, b) in `before`
    cell a is visited before cell b.
    """
    m = gp.Container()
    c = gp.Set(m, "c", records=range(cells), description="cells")
    n = gp.Alias(m, "n", c)
    k = gp.Set(m, "k", records=range(cells), description="steps")
    near = gp.Set(m, "near", domain=[c, c], records=neighbours)
    at = gp.Variable(m, "at", type="binary", domain=[k, c], description="cell c is visited in step k")
    for cell, step in positions.items():
        at.lo[str(step), str(cell)] = 1

    one_cell = gp.Equation(m, "one_cell", domain=k)
    one_cell[k] = gp.Sum(c, at[k, c]) == 1
    one_step = gp.Equation(m, "one_step", domain=c)
    one_step[c] = gp.Sum(k, at[k, c]) == 1
    forward = gp.Equation(m, "forward", domain=[k, c])
    forward[k, c].where[gp.Ord(k) < gp.Card(k)] = at[k, c] <= gp.Sum(near[c, n], at[k.lead(1), n])
    backward = gp.Equation(m, "backward", domain=[k, c])
    backward[k, c].where[gp.Ord(k) > 1] = at[k, c] <= gp.Sum(near[c, n], at[k.lag(1), n])
    equations = [one_cell, one_step, forward, backward]
    if before:
        earlier = gp.Set(m, "earlier", domain=[c, c], records=list(before))
        order = gp.Equation(m, "order", domain=[c, c])
        order[earlier[c, n]] = gp.Sum(k, k.val * at[k, c]) + 1 <= gp.Sum(k, k.val * at[k, n])
        equations.append(order)
    model = gp.Model(m, "path", equations=equations, problem="MIP", sense="feasibility")
    model.solve(solver="cplex", options=gp.Options(threads=4))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return [int(row.argmax()) for row in at.toDense()]
