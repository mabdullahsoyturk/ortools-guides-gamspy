"""The Stigler diet with prices and yearly quantities (stigler_contrib.py).

Same LP as models/linear_solver/stigler_diet.py, but four nutrient contents in the data of this script differ, a year
has 365.25 days, and the result also gives the quantity of each food in its own unit.
"""

import csv
from pathlib import Path

import gamspy as gp

DATA = Path(__file__).resolve().parents[2] / "data" / "contrib" / "stigler_contrib.csv"
DAYS = 365.25
ALLOWANCE = {
    "calories": 3.0,
    "protein": 70.0,
    "calcium": 0.8,
    "iron": 12.0,
    "vitaminA": 5.0,
    "thiamine": 1.8,
    "riboflavin": 2.7,
    "niacin": 18.0,
    "ascorbicAcid": 75.0,
}


def solve():
    with DATA.open() as file:
        rows = list(csv.DictReader(file))
    m = gp.Container()
    f = gp.Set(m, "f", records=[row["commodity"] for row in rows], description="foods")
    n = gp.Set(m, "n", records=list(ALLOWANCE), description="nutrients")
    price = gp.Parameter(m, "price", domain=f, records=[(row["commodity"], float(row["price"])) for row in rows])
    content = gp.Parameter(
        m,
        "content",
        domain=[f, n],
        description="nutrients per dollar",
        records=[(row["commodity"], k, float(row[k])) for row in rows for k in ALLOWANCE],
    )
    allowance = gp.Parameter(m, "allowance", domain=n, records=list(ALLOWANCE.items()))
    x = gp.Variable(m, "x", type="positive", domain=f, description="dollars spent per day")
    x.up[f] = 1000
    balance = gp.Equation(m, "balance", domain=n)
    balance[n] = gp.Sum(f, content[f, n] * x[f]) >= allowance[n]
    model = gp.Model(m, "stigler", equations=[balance], problem="LP", sense="min", objective=gp.Sum(f, x[f]))
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal

    annual_cost = gp.Parameter(m, "annual_cost", domain=f)
    annual_cost[f] = DAYS * x.l[f]
    quantity = gp.Parameter(m, "quantity", domain=f, description="units per year; prices are in cents")
    quantity[f] = 100 * annual_cost[f] / price[f]
    return {
        "objective": model.objective_value,
        "total_cost": DAYS * model.objective_value,
        "annual_cost": annual_cost.toDict(),
        "quantity": quantity.toDict(),
    }


if __name__ == "__main__":
    print(solve())
