"""The Stigler diet problem (stigler_diet.py).

The nutrient contents are per dollar spent, so x is the daily spending on a food in dollars.
"""

import csv
from pathlib import Path

import gamspy as gp

DATA = Path(__file__).resolve().parents[2] / "data" / "stigler_diet.csv"
MINIMUM = {
    "Calories (kcal)": 3,
    "Protein (g)": 70,
    "Calcium (g)": 0.8,
    "Iron (mg)": 12,
    "Vitamin A (KIU)": 5,
    "Vitamin B1 (mg)": 1.8,
    "Vitamin B2 (mg)": 2.7,
    "Niacin (mg)": 18,
    "Vitamin C (mg)": 75,
}


def solve():
    with DATA.open() as file:
        rows = list(csv.DictReader(file))
    m = gp.Container()
    f = gp.Set(m, "f", records=[row["commodity"] for row in rows], description="foods")
    n = gp.Set(m, "n", records=list(MINIMUM), description="nutrients")
    content = gp.Parameter(
        m, "content", domain=[f, n], records=[(row["commodity"], k, float(row[k])) for row in rows for k in MINIMUM]
    )
    minimum = gp.Parameter(m, "minimum", domain=n, records=list(MINIMUM.items()))
    x = gp.Variable(m, "x", type="positive", domain=f, description="dollars spent per day")
    nutrition = gp.Equation(m, "nutrition", domain=n)
    nutrition[n] = gp.Sum(f, content[f, n] * x[f]) >= minimum[n]
    model = gp.Model(m, "diet", equations=[nutrition], problem="LP", sense="min", objective=gp.Sum(f, x[f]))
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    spending = {food: 365 * level for food, level in x.toDict().items() if level > 1e-9}
    return {"objective": model.objective_value, "annual_cost": 365 * model.objective_value, "annual_spending": spending}


if __name__ == "__main__":
    print(solve())
