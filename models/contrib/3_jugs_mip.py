"""Shortest path between the states of the 8, 5 and 3 litre jugs (3_jugs_mip.py)."""

import gamspy as gp

# Each state gives the content of the three jugs and the states that can be reached by one pour.
MOVES = {
    "8,0,0": ["5,0,3", "3,5,0"],
    "5,0,3": ["5,3,0"],
    "5,3,0": ["2,3,3", "3,5,0"],
    "2,3,3": ["2,5,1"],
    "2,5,1": ["7,0,1", "3,5,0"],
    "7,0,1": ["7,1,0"],
    "7,1,0": ["4,1,3", "3,5,0"],
    "4,1,3": ["4,4,0"],
    "3,5,0": ["3,2,3"],
    "3,2,3": ["5,0,3", "6,2,0"],
    "6,2,0": ["6,0,2"],
    "6,0,2": ["5,0,3", "1,5,2"],
    "1,5,2": ["1,4,3"],
    "1,4,3": ["5,0,3", "4,4,0"],
    "4,4,0": [],
}
START, GOAL = "8,0,0", "4,4,0"


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=list(MOVES), description="states")
    j = gp.Alias(m, "j", i)
    arc = gp.Set(m, "arc", domain=[i, j], records=[(a, b) for a in MOVES for b in MOVES[a]], description="moves")
    rhs = gp.Parameter(m, "rhs", domain=i, records=[(START, 1), (GOAL, -1)], description="net outflow")
    x = gp.Variable(m, "x", type="binary", domain=[i, j], description="the path uses the move")

    out_flow = gp.Sum(arc[i, j], x[i, j])
    in_flow = gp.Sum(arc[j, i], x[j, i])
    balance = gp.Equation(m, "balance", domain=i)
    balance[i] = out_flow - in_flow == rhs[i]
    once = gp.Equation(m, "once", domain=i, description="leave every state at most once")
    once[i] = out_flow <= 1
    model = gp.Model(
        m, "jugs", equations=[balance, once], problem="MIP", sense="min", objective=gp.Sum(arc[i, j], x[i, j])
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    successor = {a: b for a, b, level in x.records[["i", "j", "level"]].itertuples(index=False) if level > 0.5}
    path = [START]
    while path[-1] != GOAL:
        path.append(successor[path[-1]])
    return {"objective": model.objective_value, "path": path}


if __name__ == "__main__":
    print(solve())
