"""Color a map of six countries with four colors and enumerate all solutions (map.py)."""

import gamspy as gp
from _d_pool import enumerate_solutions

COUNTRIES = ["Belgium", "Denmark", "France", "Germany", "Netherlands", "Luxembourg"]
BORDERS = [
    ("France", "Belgium"),
    ("France", "Luxembourg"),
    ("France", "Germany"),
    ("Luxembourg", "Germany"),
    ("Luxembourg", "Belgium"),
    ("Belgium", "Netherlands"),
    ("Belgium", "Germany"),
    ("Germany", "Netherlands"),
    ("Germany", "Denmark"),
]


def solve():
    m = gp.Container()
    n = gp.Set(m, "n", records=COUNTRIES, description="countries")
    k = gp.Alias(m, "k", n)
    c = gp.Set(m, "c", records=range(1, 5), description="colors")
    border = gp.Set(m, "border", domain=[n, n], records=BORDERS)
    x = gp.Variable(m, "x", type="binary", domain=[n, c], description="country n has color c")
    x.fx["Belgium", "1"] = 1  # as in the script, to remove some symmetric solutions
    one_color = gp.Equation(m, "one_color", domain=n)
    one_color[n] = gp.Sum(c, x[n, c]) == 1
    different = gp.Equation(m, "different", domain=[n, n, c])
    different[border[n, k], c] = x[n, c] + x[k, c] <= 1
    model = gp.Model(m, "map_coloring", equations=[one_color, different], problem="MIP", sense="feasibility")
    solutions = []
    for (chosen,) in enumerate_solutions(model, x):
        color = {country: int(name) for country, name in chosen}
        solutions.append([color[country] for country in COUNTRIES])
    return {"n_solutions": len(solutions), "solutions": sorted(solutions)}


if __name__ == "__main__":
    print(solve())
