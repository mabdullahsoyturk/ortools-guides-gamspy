"""Consistent states of the vehicle and pedestrian lights of a four way junction (traffic_lights.py).

The table constraint on the four lights of two neighbouring roads becomes a choice of one allowed row per road.
"""

import _b_solutions
import gamspy as gp

ROADS = 4
ALLOWED = [("r", "r", "g", "g"), ("ry", "r", "y", "r"), ("g", "g", "r", "r"), ("y", "r", "ry", "r")]
LIGHTS = ["vehicle", "pedestrian", "next_vehicle", "next_pedestrian"]


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=[f"i{k}" for k in range(1, ROADS + 1)], description="roads, cyclic")
    k = gp.Set(m, "k", records=["vehicle", "pedestrian"], description="kinds of light")
    s = gp.Set(m, "s", records=["r", "ry", "g", "y"], description="states of a light")
    a = gp.Set(m, "a", records=[f"a{n}" for n in range(1, len(ALLOWED) + 1)], description="allowed combinations")
    here = [(f"a{n}", light, row[p]) for n, row in enumerate(ALLOWED, 1) for p, light in enumerate(LIGHTS[:2])]
    there = [(f"a{n}", light, row[p + 2]) for n, row in enumerate(ALLOWED, 1) for p, light in enumerate(LIGHTS[:2])]
    this_road = gp.Set(m, "this_road", domain=[a, k, s], records=here)
    next_road = gp.Set(m, "next_road", domain=[a, k, s], records=there)
    shows = gp.Variable(m, "shows", type="binary", domain=[i, k, s], description="light k of road i shows s")
    use = gp.Variable(m, "use", type="binary", domain=[i, a], description="combination of road i and the next road")

    one_state = gp.Equation(m, "one_state", domain=[i, k])
    one_state[i, k] = gp.Sum(s, shows[i, k, s]) == 1
    one_row = gp.Equation(m, "one_row", domain=i)
    one_row[i] = gp.Sum(a, use[i, a]) == 1
    own = gp.Equation(m, "own", domain=[i, k, s])
    own[i, k, s] = shows[i, k, s] == gp.Sum(this_road[a, k, s], use[i, a])
    following = gp.Equation(m, "following", domain=[i, k, s])
    following[i, k, s] = shows[i.lead(1, "circular"), k, s] == gp.Sum(next_road[a, k, s], use[i, a])
    equations = [one_state, one_row, own, following]
    model = gp.Model(m, "traffic", equations=equations, problem="MIP", sense="feasibility")
    out = []
    for (levels,) in _b_solutions.enumerate_solutions(model, shows):
        state = {(road, light): colour for road, light, colour in levels}
        out.append([state[f"i{n}", light] for n in range(1, ROADS + 1) for light in LIGHTS[:2]])
    return {"n_solutions": len(out), "states": sorted(out)}


if __name__ == "__main__":
    print(solve())
