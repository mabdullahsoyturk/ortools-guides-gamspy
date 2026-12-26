"""Shift roster with hard and soft rules on sequences and weekly totals (shift_scheduling_sat.py).

Upstream adds one penalized clause for every window in which a sequence of equal shifts is too short or too long; the
same clauses are linear constraints here. The sample plans three weeks and does not prove optimality within ten minutes,
so the default is two weeks.
"""

import gamspy as gp

SHIFTS = "OMAN"  # off, morning, afternoon, night
FIXED = [  # employee, shift, day
    *((0, "O", 0), (1, "O", 0), (2, "M", 0), (3, "M", 0), (4, "A", 0), (5, "A", 0), (6, "A", 3), (7, "N", 0)),
    *((0, "M", 1), (1, "M", 1), (2, "A", 1), (3, "A", 1), (4, "A", 1), (5, "O", 1), (6, "O", 1), (7, "N", 1)),
]
REQUESTS = [(3, "O", 5, -2), (5, "N", 10, -2), (2, "N", 4, 4)]
# hard minimum, soft minimum, penalty, soft maximum, hard maximum, penalty
SEQUENCES = {"O": (1, 1, 0, 2, 2, 0), "N": (1, 2, 20, 3, 4, 5)}
WEEKLY_TOTALS = {"O": (1, 2, 7, 2, 3, 4), "N": (0, 1, 3, 4, 4, 0)}
TRANSITIONS = {("A", "N"): 4}
FORBIDDEN_TRANSITIONS = [("N", "M")]
DEMAND = {"M": [2, 2, 2, 2, 2, 1, 1], "A": [3, 3, 2, 3, 2, 2, 3], "N": [1, 1, 2, 1, 2, 3, 1]}
EXCESS_COST = {"M": 2, "A": 2, "N": 5}


def windows(horizon):
    """(name, shift, first day, length, penalty) of the sequences that are too short, too long or forbidden."""
    for shift, (hard_min, soft_min, min_cost, soft_max, hard_max, max_cost) in SEQUENCES.items():
        for length in range(1, horizon + 1):
            if length < hard_min:
                cost = None
            elif length < soft_min and min_cost:
                cost = min_cost * (soft_min - length)
            elif soft_max < length <= hard_max and max_cost:
                cost = max_cost * (length - soft_max)
            else:
                continue
            for first in range(horizon - length + 1):
                yield f"{shift}{length}_{first}", shift, first, length, cost


def solve(weeks=2, employees=8):
    horizon = 7 * weeks
    rows = list(windows(horizon))
    m = gp.Container()
    d = gp.Set(m, "d", records=range(horizon), description="days")
    e = gp.Set(m, "e", records=[f"e{k}" for k in range(employees)], description="employees")
    s = gp.Set(m, "s", records=list(SHIFTS), description="shifts")
    k = gp.Set(m, "k", records=[row[0] for row in rows], description="sequences with a penalty")
    w = gp.Set(m, "w", records=[f"week{n}" for n in range(weeks)])
    in_week = gp.Set(m, "in_week", domain=[w, d], records=[(f"week{n // 7}", n) for n in range(horizon)])
    of_shift = gp.Set(m, "of_shift", domain=[k, s], records=[row[:2] for row in rows])
    inside = [(name, day) for name, _, first, length, _ in rows for day in range(first, first + length)]
    beside = [
        (name, day) for name, _, first, length, _ in rows for day in (first - 1, first + length) if 0 <= day < horizon
    ]
    inside = gp.Set(m, "inside", domain=[k, d], records=inside, description="days of the sequence")
    beside = gp.Set(m, "beside", domain=[k, d], records=beside, description="day before and after the sequence")
    penalty = gp.Parameter(m, "penalty", domain=k, records=[(row[0], row[4]) for row in rows if row[4]])

    work = gp.Variable(m, "work", type="binary", domain=[e, s, d])
    for employee, shift, day in FIXED:
        work.fx[f"e{employee}", shift, str(day)] = 1
    one_shift = gp.Equation(m, "one_shift", domain=[e, d])
    one_shift[e, d] = gp.Sum(s, work[e, s, d]) == 1

    sequence = gp.Variable(m, "sequence", type="binary", domain=[e, k], description="penalized sequence occurs")
    sequence.fx[e, k].where[penalty[k] == 0] = 0
    occurs = gp.Equation(m, "occurs", domain=[e, k])
    occurs[e, k] = (
        gp.Sum(gp.Domain(of_shift[k, s], inside[k, d]), 1 - work[e, s, d])
        + gp.Sum(gp.Domain(of_shift[k, s], beside[k, d]), work[e, s, d])
        + sequence[e, k]
        >= 1
    )
    equations = [one_shift, occurs]
    cost = gp.Sum([e, k], penalty[k] * sequence[e, k])

    for shift, (*_, hard_max, _) in SEQUENCES.items():
        d2 = gp.Alias(m, f"d_{shift}", d)
        too_long = gp.Equation(m, f"too_long_{shift}", domain=[e, d])
        next_days = (d2.val >= d.val) & (d2.val <= d.val + hard_max)
        too_long[e, d].where[gp.Ord(d) + hard_max <= horizon] = (
            gp.Sum(d2.where[next_days], work[e, shift, d2]) <= hard_max
        )
        equations.append(too_long)

    for shift, (hard_min, soft_min, min_cost, soft_max, hard_max, max_cost) in WEEKLY_TOTALS.items():
        under = gp.Variable(m, f"under_{shift}", type="positive", domain=[e, w])
        over = gp.Variable(m, f"over_{shift}", type="positive", domain=[e, w])
        total = gp.Sum(in_week[w, d], work[e, shift, d])
        for name, rule in {
            "least": total >= hard_min,
            "most": total <= hard_max,
            "few": under[e, w] >= soft_min - total,
            "many": over[e, w] >= total - soft_max,
        }.items():
            equation = gp.Equation(m, f"{name}_{shift}", domain=[e, w])
            equation[e, w] = rule
            equations.append(equation)
        cost += gp.Sum([e, w], min_cost * under[e, w] + max_cost * over[e, w])

    for (before, after), price in TRANSITIONS.items():
        change = gp.Variable(m, f"change_{before}{after}", type="positive", domain=[e, d])
        changes = gp.Equation(m, f"changes_{before}{after}", domain=[e, d])
        changes[e, d].where[gp.Ord(d) < horizon] = work[e, before, d] + work[e, after, d.lead(1)] <= 1 + change[e, d]
        equations.append(changes)
        cost += price * gp.Sum([e, d], change[e, d])
    for before, after in FORBIDDEN_TRANSITIONS:
        never = gp.Equation(m, f"never_{before}{after}", domain=[e, d])
        never[e, d].where[gp.Ord(d) < horizon] = work[e, before, d] + work[e, after, d.lead(1)] <= 1
        equations.append(never)

    demand_records = [(shift, day, demand[day % 7]) for shift, demand in DEMAND.items() for day in range(horizon)]
    demand = gp.Parameter(m, "demand", domain=[s, d], records=demand_records)
    excess_cost = gp.Parameter(m, "excess_cost", domain=s, records=list(EXCESS_COST.items()))
    cover = gp.Equation(m, "cover", domain=[s, d])
    cover[s, d] = gp.Sum(e, work[e, s, d]) >= demand[s, d]
    cost += gp.Sum([s, d], excess_cost[s] * (gp.Sum(e, work[e, s, d]) - demand[s, d]))
    for employee, shift, day, weight in REQUESTS:
        cost += weight * work[f"e{employee}", shift, str(day)]

    model = gp.Model(m, "roster", equations=[*equations, cover], problem="MIP", sense="min", objective=cost)
    options = gp.Options(relative_optimality_gap=0, absolute_optimality_gap=0.99, threads=4)
    model.solve(solver="cplex", options=options)
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    assert abs(model.objective_value - model.objective_estimation) < 1
    return {"objective": round(model.objective_value)}


if __name__ == "__main__":
    print(solve())
