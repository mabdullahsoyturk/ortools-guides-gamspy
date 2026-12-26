"""20 heads and 56 legs: how many rabbits and pheasants? (rabbits_and_pheasants_sat.py)"""

import gamspy as gp


def solve():
    m = gp.Container()
    r = gp.Variable(m, "r", type="integer", description="rabbits")
    p = gp.Variable(m, "p", type="integer", description="pheasants")
    r.up = 100
    p.up = 100
    heads = gp.Equation(m, "heads")
    heads[...] = r + p == 20
    legs = gp.Equation(m, "legs")
    legs[...] = 4 * r + 2 * p == 56
    model = gp.Model(m, "quiz", equations=[heads, legs], problem="MIP", sense="feasibility")
    model.solve()
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"rabbits": float(r.toValue()), "pheasants": float(p.toValue())}


if __name__ == "__main__":
    print(solve())
