"""Give five skiers one of six pairs of skis with the least total difference in height (ski_assignment.py)."""

import gamspy as gp

SKIS = [1, 2, 5, 7, 13, 21]
SKIERS = [3, 4, 7, 11, 18]


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=[f"skier{k}" for k in range(len(SKIERS))], description="skiers")
    j = gp.Set(m, "j", records=[f"ski{k}" for k in range(len(SKIS))], description="pairs of skis")
    height = gp.Parameter(m, "height", domain=i, records=[(f"skier{k}", v) for k, v in enumerate(SKIERS)])
    length = gp.Parameter(m, "length", domain=j, records=[(f"ski{k}", v) for k, v in enumerate(SKIS)])
    x = gp.Variable(m, "x", type="binary", domain=[i, j], description="skier i gets skis j")
    one_pair = gp.Equation(m, "one_pair", domain=i)
    one_pair[i] = gp.Sum(j, x[i, j]) == 1
    one_skier = gp.Equation(m, "one_skier", domain=j)
    one_skier[j] = gp.Sum(i, x[i, j]) <= 1
    total = gp.Sum([i, j], gp.math.abs(length[j] - height[i]) * x[i, j])
    model = gp.Model(m, "ski", equations=m.getEquations(), problem="MIP", sense="min", objective=total)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
