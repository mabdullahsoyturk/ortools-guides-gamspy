"""All sequences of ten cars that respect the capacities of the five option stations (car.py).

At most `limit` cars in any `window` consecutive slots may need the same option. The upstream loop builds these windows
one slot too short, which admits sequences that violate the capacities (its solutions include three cars with option 2
in a row, although 2 out of 3 are allowed). `solve` enumerates the sequences of the stated problem and counts those of
the model exactly as upstream wrote it (`shortfall=1`).
"""

import _c_pool
import gamspy as gp

DEMAND = [1, 1, 2, 2, 2, 2]
OPTIONS = [  # limit, window, car classes that need the option
    (1, 2, [0, 4, 5]),
    (2, 3, [2, 3, 5]),
    (1, 3, [0, 4]),
    (2, 5, [0, 1, 3]),
    (1, 5, [2]),
]
SLOTS = sum(DEMAND)


def build(shortfall):
    m = gp.Container()
    s = gp.Set(m, "s", records=range(1, SLOTS + 1), description="slots")
    v = gp.Alias(m, "v", s)
    c = gp.Set(m, "c", records=[f"class{k}" for k in range(len(DEMAND))], description="car classes")
    o = gp.Set(m, "o", records=[f"option{k}" for k in range(len(OPTIONS))], description="options")
    n = gp.Set(m, "n", records=[f"block{k}" for k in range(1, SLOTS + 1)], description="number of blocks at the end")
    needs = [(f"class{k}", f"option{r}") for r, (_, _, classes) in enumerate(OPTIONS) for k in classes]
    has = gp.Set(m, "has", domain=[c, o], records=needs)
    demand = gp.Parameter(m, "demand", domain=c, records=[(f"class{k}", d) for k, d in enumerate(DEMAND)])
    limit = gp.Parameter(m, "limit", domain=o, records=[(f"option{r}", x[0]) for r, x in enumerate(OPTIONS)])
    window = gp.Parameter(m, "window", domain=o, records=[(f"option{r}", x[1]) for r, x in enumerate(OPTIONS)])
    x = gp.Variable(m, "x", type="binary", domain=[c, s], description="slot s holds a car of class c")
    setup = gp.Variable(m, "setup", type="binary", domain=[o, s], description="slot s needs option o")

    one_car = gp.Equation(m, "one_car", domain=s)
    one_car[s] = gp.Sum(c, x[c, s]) == 1
    produce = gp.Equation(m, "produce", domain=c)
    produce[c] = gp.Sum(s, x[c, s]) == demand[c]
    link = gp.Equation(m, "link", domain=[o, s])
    link[o, s] = setup[o, s] == gp.Sum(has[c, o], x[c, s])
    capacity = gp.Equation(m, "capacity", domain=[o, s])
    inside = (v.val >= s.val) & (v.val < s.val + window[o] - shortfall)
    capacity[o, s].where[s.val <= SLOTS - window[o] + 1] = gp.Sum(v.where[inside], setup[o, v]) <= limit[o]
    # redundant: the last n windows hold at most n * limit cars, so the slots before them need the others
    required = gp.Sum(has[c, o], demand[c]) - gp.Ord(n) * limit[o]
    first_slots = v.val <= SLOTS - gp.Ord(n) * window[o]
    early = gp.Equation(m, "early", domain=[o, n])
    early[o, n].where[(required >= 0) & (gp.Ord(n) * window[o] < SLOTS)] = (
        gp.Sum(v.where[first_slots], setup[o, v]) >= required
    )
    model = gp.Model(m, "cars", equations=m.getEquations(), problem="MIP", sense="feasibility")
    return model, x


def sequence(cars):
    return [int(k.removeprefix("class")) for k, _ in sorted(cars, key=lambda pair: int(pair[1]))]


def solve():
    model, x = build(shortfall=0)
    solutions = sorted(sequence(cars) for (cars,) in _c_pool.enumerate_solutions(model, x))
    model, x = build(shortfall=1)
    return {
        "n_solutions": len(solutions),
        "solutions": solutions,
        "n_upstream_solutions": len(_c_pool.enumerate_solutions(model, x)),
    }


if __name__ == "__main__":
    print(solve())
