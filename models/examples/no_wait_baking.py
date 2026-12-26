"""No-wait scheduling of batches in a bakery with minimal tardiness (no_wait_baking_scheduling_sat.py).

A batch goes through the steps of its recipe without interruption; proofing and display have flexible durations. All
data are multiples of 5 minutes, so slots of 5 minutes are enough. The batches of an order are identical: the integer
`started[o, k, t]` counts the batches of order o that have started step k by the end of slot t. The batches in a step
are then the difference of two such counts, and batches that enter a step first also leave it first.

The sample (9 orders with 44 batches, two bakers) stops without a proof. The default is a smaller instance with four
orders and one baker; `solve(tuple(ORDERS), bakers=2)` is the full one.
"""

import gamspy as gp

SLOT, OPEN, CLOSE = 5, 4 * 60, 22 * 60
RECIPES = {  # steps with minimum and maximum minutes
    "croissant": [("baking", 15, 15), ("proofing", 60, 90), ("cooking", 20, 20), ("display", 5, 300)],
    "apple_pie": [
        *(("baking", 25, 25), ("proofing", 15, 60), ("cooking", 30, 30), ("decorating", 5, 5)),
        ("display", 5, 300),
    ],
    "brioche": [("baking", 20, 20), ("proofing", 60, 90), ("cooking", 30, 30), ("display", 5, 300)],
    "chocolate": [("baking", 15, 15), ("cooking", 25, 25), ("decorating", 15, 15), ("display", 5, 300)],
}
CAPACITY = {"baking": 2, "decorating": 1, "proofing": 4, "cooking": 4, "display": 12}
ORDERS = {  # recipe, due hour, number of batches
    "croissant_7am": ("croissant", 7, 3),
    "croissant_8am": ("croissant", 8, 3),
    "croissant_9am": ("croissant", 9, 2),
    "croissant_10am": ("croissant", 10, 1),
    "croissant_11am": ("croissant", 11, 1),
    "brioche_10am": ("brioche", 10, 8),
    "brioche_12pm": ("brioche", 12, 8),
    "apple_pie_1pm": ("apple_pie", 13, 10),
    "chocolate_4pm": ("chocolate", 16, 10),
}


SMALL = ("croissant_7am", "croissant_8am", "croissant_9am", "brioche_10am")


def solve(names=SMALL, bakers=1):
    orders = {name: ORDERS[name] for name in names}
    capacity_of = CAPACITY | {"baking": bakers}
    steps = [(o, k, *step) for o, (recipe, _, _) in orders.items() for k, step in enumerate(RECIPES[recipe])]
    m = gp.Container()
    o = gp.Set(m, "o", records=list(orders), description="orders")
    k = gp.Set(m, "k", records=range(6), description="steps; the one after the last step is the end")
    n = gp.Alias(m, "n", k)
    r = gp.Set(m, "r", records=list(capacity_of), description="skills")
    t = gp.Set(m, "t", records=range((CLOSE - OPEN) // SLOT + 1), description="slots")
    does = gp.Set(m, "does", domain=[o, k, r], records=[(a, b, skill) for a, b, skill, _, _ in steps])
    following = gp.Set(m, "following", domain=[o, k, k], records=[(a, b, b + 1) for a, b, *_ in steps])
    final = gp.Set(m, "final", domain=[o, k], records=[(a, len(RECIPES[v[0]])) for a, v in orders.items()])
    shortest = gp.Parameter(m, "shortest", domain=[o, k], records=[(a, b, lo // SLOT) for a, b, _, lo, _ in steps])
    longest = gp.Parameter(m, "longest", domain=[o, k], records=[(a, b, hi // SLOT) for a, b, _, _, hi in steps])
    batches = gp.Parameter(m, "batches", domain=o, records=[(a, v[2]) for a, v in orders.items()])
    due = gp.Parameter(m, "due", domain=o, records=[(a, (v[1] * 60 - OPEN) // SLOT) for a, v in orders.items()])
    capacity = gp.Parameter(m, "capacity", domain=r, records=list(capacity_of.items()))

    started = gp.Variable(m, "started", type="integer", domain=[o, k, t])
    started.up[o, k, t] = batches[o]
    started.fx[o, k, t].where[gp.Ord(t) == gp.Card(t)] = batches[o]
    # The last step ends at the due time or later.
    started.fx[final[o, k], t].where[t.val < due[o]] = 0

    grow = gp.Equation(m, "grow", domain=[o, k, t])
    grow[o, k, t].where[gp.Ord(t) > 1] = started[o, k, t] >= started[o, k, t.lag(1)]
    # Shifts beyond the first slot give no term, that is, no batch.
    at_least = gp.Equation(m, "at_least", domain=[o, k, k, t])
    at_least[following[o, k, n], t] = started[o, n, t] <= started[o, k, t.lag(shortest[o, k])]
    at_most = gp.Equation(m, "at_most", domain=[o, k, k, t])
    at_most[following[o, k, n], t] = started[o, n, t] >= started[o, k, t.lag(longest[o, k])]
    room = gp.Equation(m, "room", domain=[r, t])
    room[r, t] = (
        gp.Sum([does[o, k, r], n], (started[o, k, t] - started[o, n, t]).where[following[o, k, n]]) <= capacity[r]
    )
    # Sum of (end - due) over the batches, in slots.
    late = gp.Sum([final[o, k], t], (batches[o] - started[o, k, t]).where[t.val >= due[o]])
    model = gp.Model(
        m, "bakery", equations=[grow, at_least, at_most, room], problem="MIP", sense="min", objective=SLOT * late
    )
    options = gp.Options(relative_optimality_gap=0, absolute_optimality_gap=4.99, threads=4)
    model.solve(solver="cplex", options=options)
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
