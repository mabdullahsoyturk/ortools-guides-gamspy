"""Orderings of 1..12 whose neighbours have 11 different distances (all_interval.py).

The model is a flow over the positions: y[k, u, v] = 1 if value u at position k is followed by v.
"""

import _a_pool
import gamspy as gp

N = 12


def solve():
    m = gp.Container()
    k = gp.Set(m, "k", records=[f"k{n}" for n in range(1, N + 1)], description="positions")
    v = gp.Set(m, "v", records=range(1, N + 1), description="values")
    u = gp.Alias(m, "u", v)
    d = gp.Set(m, "d", records=[f"d{n}" for n in range(1, N)], description="distances")
    pair = gp.Set(m, "pair", domain=[d, u, v], description="pairs of values with distance d")
    pair[d, u, v] = gp.math.abs(u.val - v.val) == gp.Ord(d)
    x = gp.Variable(m, "x", type="binary", domain=[k, v], description="value v is at position k")
    y = gp.Variable(m, "y", type="positive", domain=[k, u, v])

    one_value = gp.Equation(m, "one_value", domain=k)
    one_value[k] = gp.Sum(v, x[k, v]) == 1
    one_position = gp.Equation(m, "one_position", domain=v)
    one_position[v] = gp.Sum(k, x[k, v]) == 1
    leave = gp.Equation(m, "leave", domain=[k, u])
    leave[k, u].where[~k.last] = gp.Sum(v.where[u.val != v.val], y[k, u, v]) == x[k, u]
    enter = gp.Equation(m, "enter", domain=[k, v])
    enter[k, v].where[~k.last] = gp.Sum(u.where[u.val != v.val], y[k, u, v]) == x[k.lead(1), v]
    one_distance = gp.Equation(m, "one_distance", domain=d)
    one_distance[d] = gp.Sum(k.where[~k.last], gp.Sum(pair[d, u, v], y[k, u, v])) == 1

    def distance(position):
        return gp.Sum(pair[d, u, v], gp.Ord(d) * y[position, u, v])

    not_reversed = gp.Equation(m, "not_reversed", description="the first value is less than the last")
    not_reversed[...] = gp.Sum(v, v.val * (x[f"k{N}", v] - x["k1", v])) >= 1
    first_distances = gp.Equation(m, "first_distances", description="the first distance is less than the second")
    first_distances[...] = distance("k2") - distance("k1") >= 1

    model = gp.Model(m, "all_interval", equations=m.getEquations(), problem="MIP", sense="feasibility")
    solutions = []
    for (levels,) in _a_pool.enumerate_solutions(model, x, threads=4):
        value = _a_pool.chosen(levels)
        solutions.append(" ".join(str(value[f"k{n}"]) for n in range(1, N + 1)))
    return {"n_solutions": len(solutions), "solutions": sorted(solutions)}


if __name__ == "__main__":
    print(solve()["n_solutions"])
