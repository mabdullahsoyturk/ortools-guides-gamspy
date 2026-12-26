"""Volsay production planning: two gases, three components (volsay3.py)."""

import gamspy as gp

PROFIT = {"Gas": 30, "Chloride": 40}
STOCK = {"nitrogen": 50, "hydrogen": 180, "chlorine": 40}
USE = [("Gas", "nitrogen", 1), ("Gas", "hydrogen", 3)]
USE += [("Chloride", "nitrogen", 1), ("Chloride", "hydrogen", 4), ("Chloride", "chlorine", 1)]


def solve():
    m = gp.Container()
    p = gp.Set(m, "p", records=list(PROFIT), description="products")
    c = gp.Set(m, "c", records=list(STOCK), description="components")
    profit = gp.Parameter(m, "profit", domain=p, records=list(PROFIT.items()))
    stock = gp.Parameter(m, "stock", domain=c, records=list(STOCK.items()))
    use = gp.Parameter(m, "use", domain=[p, c], records=USE)
    x = gp.Variable(m, "x", type="positive", domain=p, description="production")
    x.up[p] = 100000
    limit = gp.Equation(m, "limit", domain=c)
    limit[c] = gp.Sum(p, use[p, c] * x[p]) <= stock[c]
    model = gp.Model(m, "volsay3", equations=[limit], problem="LP", sense="max", objective=gp.Sum(p, profit[p] * x[p]))
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "production": x.toDict(), "reduced_cost": x.toDict("marginal")}


if __name__ == "__main__":
    print(solve())
