"""Optimal mixed strategies of a two-person zero-sum game (game_theory_taha.py).

As in the script, one LP is solved for each player. The two values are equal by LP duality.
"""

import gamspy as gp

PAYOFF = [[3, -1, -3], [-2, 4, -1], [-5, -6, 2]]  # what the row player receives


def solve():
    m = gp.Container()
    r = gp.Set(m, "r", records=["r1", "r2", "r3"], description="strategies of the row player")
    c = gp.Set(m, "c", records=["c1", "c2", "c3"], description="strategies of the column player")
    payoff = gp.Parameter(
        m,
        "payoff",
        domain=[r, c],
        records=[(f"r{i + 1}", f"c{j + 1}", PAYOFF[i][j]) for i in range(3) for j in range(3)],
    )
    p = gp.Variable(m, "p", type="positive", domain=r, description="probabilities of the row player")
    q = gp.Variable(m, "q", type="positive", domain=c, description="probabilities of the column player")
    p.up[r] = 1
    q.up[c] = 1
    v = gp.Variable(m, "v", type="free", description="value of the game")
    v.lo = -2
    v.up = 2

    at_least = gp.Equation(m, "at_least", domain=c, description="payoff against every column")
    at_least[c] = v <= gp.Sum(r, payoff[r, c] * p[r])
    total_p = gp.Equation(m, "total_p")
    total_p[...] = gp.Sum(r, p[r]) == 1
    at_most = gp.Equation(m, "at_most", domain=r, description="payoff against every row")
    at_most[r] = v >= gp.Sum(c, payoff[r, c] * q[c])
    total_q = gp.Equation(m, "total_q")
    total_q[...] = gp.Sum(c, q[c]) == 1

    row = gp.Model(m, "row_player", equations=[at_least, total_p], problem="LP", sense="max", objective=v)
    column = gp.Model(m, "column_player", equations=[at_most, total_q], problem="LP", sense="min", objective=v)
    for model in (row, column):
        model.solve()
        assert model.status == gp.ModelStatus.OptimalGlobal
    return {
        "objective": row.objective_value,
        "column_value": column.objective_value,
        "row_strategy": list(p.toDict().values()),
        "column_strategy": list(q.toDict().values()),
    }


if __name__ == "__main__":
    print(solve())
