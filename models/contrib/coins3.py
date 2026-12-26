"""Fewest coins that can pay every amount from 1 to 99 cents (coins3.py)."""

import gamspy as gp

COINS = [1, 2, 5, 10, 25, 50]


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=COINS, description="denominations")
    j = gp.Set(m, "j", records=[f"j{n}" for n in range(1, 100)], description="amounts")
    x = gp.Variable(m, "x", type="integer", domain=i, description="coins in the purse")
    x.up[i] = 99
    pay = gp.Variable(m, "pay", type="integer", domain=[j, i], description="coins used to pay amount j")
    pay.up[j, i] = 99

    amount = gp.Equation(m, "amount", domain=j)
    amount[j] = gp.Sum(i, i.val * pay[j, i]) == gp.Ord(j)
    available = gp.Equation(m, "available", domain=[j, i])
    available[j, i] = pay[j, i] <= x[i]
    model = gp.Model(m, "coins", equations=[amount, available], problem="MIP", sense="min", objective=gp.Sum(i, x[i]))
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "coins": dict(zip(COINS, x.toDense().round().astype(int).tolist()))}


if __name__ == "__main__":
    print(solve())
