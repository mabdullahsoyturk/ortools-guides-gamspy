"""Choose whole servings of four foods that meet four nutrient requirements (diet1.py, diet1_b.py, diet1_mip.py).

The three scripts have the same data, but only diet1_mip.py links the cost to the servings. In diet1.py and
diet1_b.py the cost is a separate variable without a constraint, so they report a cost of 0 for an arbitrary
feasible diet. Both forms are solved here: `objective` is the cost of the cheapest diet, and
`objective_cost_not_linked` the value of the model without the link.
"""

import gamspy as gp

FOODS = ["cake", "ice_cream", "cola", "cheesecake"]
PRICE = [50, 20, 30, 80]  # cents
REQUIRED = {"calories": 500, "chocolate": 6, "sugar": 10, "fat": 8}
CONTENT = {"calories": [400, 200, 150, 500], "chocolate": [3, 2, 0, 0], "sugar": [2, 2, 4, 4], "fat": [2, 4, 1, 5]}


def solve():
    m = gp.Container()
    f = gp.Set(m, "f", records=FOODS, description="foods")
    n = gp.Set(m, "n", records=list(REQUIRED), description="nutrients")
    price = gp.Parameter(m, "price", domain=f, records=list(zip(FOODS, PRICE)))
    required = gp.Parameter(m, "required", domain=n, records=list(REQUIRED.items()))
    content = gp.Parameter(
        m, "content", domain=[n, f], records=[(k, food, v) for k, row in CONTENT.items() for food, v in zip(FOODS, row)]
    )
    x = gp.Variable(m, "x", type="integer", domain=f, description="servings")
    x.up[f] = 100
    cost = gp.Variable(m, "cost", type="positive")
    cost.up = 10000
    nutrition = gp.Equation(m, "nutrition", domain=n)
    nutrition[n] = gp.Sum(f, content[n, f] * x[f]) >= required[n]
    link = gp.Equation(m, "link")
    link[...] = cost == gp.Sum(f, price[f] * x[f])

    values = []
    for name, equations in (("not_linked", [nutrition]), ("diet", [nutrition, link])):
        model = gp.Model(m, name, equations=equations, problem="MIP", sense="min", objective=cost)
        model.solve(options=gp.Options(relative_optimality_gap=0))
        assert model.status == gp.ModelStatus.OptimalGlobal
        values.append(model.objective_value)
    return {
        "objective": values[1],
        "servings": [round(x.toDict()[food]) for food in FOODS],
        "objective_cost_not_linked": values[0],
    }


if __name__ == "__main__":
    print(solve())
