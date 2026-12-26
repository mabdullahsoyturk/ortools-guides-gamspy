"""Place as few fire stations as possible so that every city is within 15 minutes of one (set_covering.py)."""

import gamspy as gp

MAX_DISTANCE = 15
DISTANCE = [
    [0, 10, 20, 30, 30, 20],
    [10, 0, 25, 35, 20, 10],
    [20, 25, 0, 15, 30, 20],
    [30, 35, 15, 0, 15, 25],
    [30, 20, 30, 15, 0, 14],
    [20, 10, 20, 25, 14, 0],
]


def solve():
    cities = range(1, len(DISTANCE) + 1)
    m = gp.Container()
    i = gp.Set(m, "i", records=cities, description="cities")
    j = gp.Alias(m, "j", i)
    distance = gp.Parameter(
        m, "distance", domain=[i, i], records=[(a, b, DISTANCE[a - 1][b - 1]) for a in cities for b in cities]
    )
    x = gp.Variable(m, "x", type="binary", domain=i, description="1 if the city has a fire station")
    cover = gp.Equation(m, "cover", domain=i)
    cover[i] = gp.Sum(j.where[distance[i, j] <= MAX_DISTANCE], x[j]) >= 1
    model = gp.Model(m, "stations", equations=[cover], problem="MIP", sense="min", objective=gp.Sum(i, x[i]))
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    stations = [int(city) for city, level in x.toDict().items() if level > 0.5]
    assert all(min(DISTANCE[a - 1][b - 1] for b in stations) <= MAX_DISTANCE for a in cities)
    return {"objective": model.objective_value, "stations": stations}


if __name__ == "__main__":
    print(solve())
