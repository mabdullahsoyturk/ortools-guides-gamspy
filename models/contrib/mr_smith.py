"""Which members of the Smith family come to visit under five logical conditions (mr_smith.py)."""

import _a_pool
import gamspy as gp

FAMILY = ["Mr_Smith", "Mrs_Smith", "Matt", "John", "Tim"]


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=FAMILY, description="family members")
    x = gp.Variable(m, "x", type="binary", domain=i, description="i comes")

    with_wife = gp.Equation(m, "with_wife", description="if Mr Smith comes, his wife comes too")
    with_wife[...] = x["Mr_Smith"] <= x["Mrs_Smith"]
    a_son = gp.Equation(m, "a_son", description="Matt or John comes")
    a_son[...] = x["Matt"] + x["John"] >= 1
    either = gp.Equation(m, "either", description="either Mrs Smith or Tim comes")
    either[...] = x["Mrs_Smith"] + x["Tim"] == 1
    together = gp.Equation(m, "together", description="Tim and John come together or not at all")
    together[...] = x["Tim"] == x["John"]
    matt = gp.Equation(m, "matt", domain=i, description="if Matt comes, then John and his father come")
    matt[i].where[gp.math.same_as(i, "John") | gp.math.same_as(i, "Mr_Smith")] = x["Matt"] <= x[i]
    model = gp.Model(m, "smith", equations=m.getEquations(), problem="MIP", sense="feasibility")
    solutions = _a_pool.enumerate_solutions(model, x)
    return {"n_solutions": len(solutions), "visitors": [[i for i in FAMILY if (i,) in s] for (s,) in solutions]}


if __name__ == "__main__":
    print(solve())
