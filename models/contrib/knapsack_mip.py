"""Integer knapsack with twelve items and seven resources (knapsack_mip.py)."""

import gamspy as gp
import numpy as np

CAPACITY = np.array([18209, 7692, 1333, 924, 26638, 61188, 13360])
VALUE = np.array([96, 76, 56, 11, 86, 10, 66, 86, 83, 12, 9, 81])
USE = np.array(
    [
        [19, 1, 10, 1, 1, 14, 152, 11, 1, 1, 1, 1],
        [0, 4, 53, 0, 0, 80, 0, 4, 5, 0, 0, 0],
        [4, 660, 3, 0, 30, 0, 3, 0, 4, 90, 0, 0],
        [7, 0, 18, 6, 770, 330, 7, 0, 0, 6, 0, 0],
        [0, 20, 0, 4, 52, 3, 0, 0, 0, 5, 4, 0],
        [0, 0, 40, 70, 4, 63, 0, 0, 60, 0, 4, 0],
        [0, 32, 0, 0, 0, 5, 0, 3, 0, 660, 0, 9],
    ]
)


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=[f"item{k}" for k in range(len(VALUE))], description="items")
    r = gp.Set(m, "r", records=[f"resource{k}" for k in range(len(CAPACITY))], description="resources")
    value = gp.Parameter(m, "value", domain=i, records=VALUE)
    capacity = gp.Parameter(m, "capacity", domain=r, records=CAPACITY)
    use = gp.Parameter(m, "use", domain=[r, i], records=USE)
    take = gp.Variable(m, "take", type="integer", domain=i, description="number of copies taken")
    take.up[i] = int(CAPACITY.max())
    limit = gp.Equation(m, "limit", domain=r)
    limit[r] = gp.Sum(i, use[r, i] * take[i]) <= capacity[r]
    model = gp.Model(
        m, "knapsack", equations=[limit], problem="MIP", sense="max", objective=gp.Sum(i, value[i] * take[i])
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "take": [round(level) for level in take.toDict().values()]}


if __name__ == "__main__":
    print(solve())
