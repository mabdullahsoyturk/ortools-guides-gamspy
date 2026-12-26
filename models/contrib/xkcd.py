"""Orders of appetizers that cost exactly 15.05, from the xkcd comic about NP-complete problems (xkcd.py)."""

import _a_pool
import gamspy as gp

PRICES = {  # in cents
    "mixed fruit": 215,
    "french fries": 275,
    "side salad": 335,
    "host wings": 355,
    "mozzarella sticks": 420,
    "samples place": 580,
}
TOTAL = 1505


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=list(PRICES), description="appetizers")
    price = gp.Parameter(m, "price", domain=i, records=list(PRICES.items()))
    x = gp.Variable(m, "x", type="integer", domain=i, description="ordered quantity")
    x.up[i] = 10
    exact = gp.Equation(m, "exact")
    exact[...] = gp.Sum(i, price[i] * x[i]) == TOTAL
    model = gp.Model(m, "xkcd", equations=[exact], problem="MIP", sense="feasibility")
    solutions = [[round(s.get((k,), 0)) for k in PRICES] for (s,) in _a_pool.enumerate_solutions(model, x)]
    return {"n_solutions": len(solutions), "solutions": sorted(solutions)}


if __name__ == "__main__":
    print(solve())
