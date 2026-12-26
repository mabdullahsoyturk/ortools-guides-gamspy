"""Place eight robots in a square room with the largest minimal distance (spread_robots_sat.py).

Upstream maximizes the squared distance with products of coordinates. Here the robots are placed on grid cells for a
given squared distance: two cells closer than that cannot both be used. The largest feasible value is found by bisection
over the possible squared distances. Upstream lets robot 0 have the smallest x and the smallest y, so the whole pattern
can be moved until robot 0 stands in the corner.
"""

import gamspy as gp

ROBOTS, ROOM = 8, 20


def place(square_distance):
    """Whether all robots fit with pairwise squared distance of at least `square_distance`."""
    m = gp.Container()
    g = gp.Set(m, "g", records=range(1, ROOM + 1), description="grid lines")
    a, b, p, q = (gp.Alias(m, name, g) for name in "abpq")
    used = gp.Variable(m, "used", type="binary", domain=[g, g])
    used.fx["1", "1"] = 1
    everyone = gp.Equation(m, "everyone")
    everyone[...] = gp.Sum([a, b], used[a, b]) == ROBOTS
    # In a rectangle whose diagonal is shorter than the distance there is at most one robot.
    boxes = []
    for width in range(ROOM):
        heights = [h for h in range(ROOM) if width**2 + h**2 < square_distance]
        if heights and (not boxes or boxes[-1][1] != heights[-1]):
            boxes.append((width, heights[-1]))
        elif heights:
            boxes[-1] = (width, heights[-1])
    k = gp.Set(m, "k", records=range(len(boxes)), description="shapes of the rectangles")
    wide = gp.Parameter(m, "wide", domain=k, records=[(n, w) for n, (w, _) in enumerate(boxes)])
    high = gp.Parameter(m, "high", domain=k, records=[(n, h) for n, (_, h) in enumerate(boxes)])
    near = (gp.Ord(p) >= gp.Ord(a)) & (gp.Ord(p) <= gp.Ord(a) + wide[k])
    near = near & (gp.Ord(q) >= gp.Ord(b)) & (gp.Ord(q) <= gp.Ord(b) + high[k])
    inside = (gp.Ord(a) + wide[k] <= ROOM) & (gp.Ord(b) + high[k] <= ROOM)
    one = gp.Equation(m, "one", domain=[k, g, g])
    one[k, a, b].where[inside] = gp.Sum(gp.Domain(p, q).where[near], used[p, q]) <= 1
    model = gp.Model(m, "room", equations=m.getEquations(), problem="MIP", sense="feasibility")
    model.solve(solver="cplex", options=gp.Options(threads=4))
    if model.status in (gp.ModelStatus.InfeasibleGlobal, gp.ModelStatus.IntegerInfeasible):
        return False
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer), model.status
    return True


def solve():
    values = sorted({x * x + y * y for x in range(ROOM) for y in range(ROOM)} - {0})
    low, high = 0, len(values)  # values[low] is feasible, values[high] is not
    while high - low > 1:
        middle = (low + high) // 2
        if place(values[middle]):
            low = middle
        else:
            high = middle
    return {"square_distance": values[low]}


if __name__ == "__main__":
    print(solve())
