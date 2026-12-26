"""Which bags of coins make up a loss of 100 coins, all solutions (subset_sum.py)."""

import gamspy as gp
from _d_pool import enumerate_solutions

COINS = [16, 17, 23, 24, 39, 40]
TOTAL = 100


def solve():
    m = gp.Container()
    b = gp.Set(m, "b", records=COINS, description="kinds of bags, named by the number of coins")
    x = gp.Variable(m, "x", type="integer", domain=b, description="number of stolen bags")
    x.up[b] = len(COINS)  # bounds of the script
    bags = gp.Equation(m, "bags")
    bags[...] = gp.Sum(b, x[b]) <= len(COINS)
    lost = gp.Equation(m, "lost")
    lost[...] = gp.Sum(b, b.val * x[b]) == TOTAL
    model = gp.Model(m, "subset_sum", equations=[bags, lost], problem="MIP", sense="feasibility")
    solutions = sorted(
        [round(chosen.get(str(coins), 0)) for coins in COINS] for (chosen,) in enumerate_solutions(model, x)
    )
    return {"n_solutions": len(solutions), "solutions": solutions, "n_bags": [sum(row) for row in solutions]}


if __name__ == "__main__":
    print(solve())
