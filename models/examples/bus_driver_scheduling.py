"""Assign bus shifts to drivers: fewest drivers, then least idle time (bus_driver_scheduling_sat.py).

Upstream gives every driver a circuit. Drivers are identical, so here an arc x[i, j] only says that one driver performs
shift j directly after shift i. Driving time, driving time since the last break and start of the working day are carried
along the arcs. The instance is the default one of the sample (27 shifts).
"""

import csv
from pathlib import Path

import gamspy as gp

DATA = Path(__file__).resolve().parents[2] / "data" / "bus_shifts_tiny.csv"
MAX_DRIVING, MAX_WITHOUT_BREAK, BREAK, MIN_DELAY = 540, 240, 30, 2
MIN_WORKING, MAX_WORKING, SETUP, CLEANUP = 390, 720, 10, 15


def solve():
    with DATA.open() as file:
        shifts = [(int(row["start"]), int(row["end"])) for row in csv.DictReader(file)]
    m = gp.Container()
    s = gp.Set(m, "s", records=range(len(shifts)), description="shifts")
    i, j = gp.Alias(m, "i", s), gp.Alias(m, "j", s)
    start = gp.Parameter(m, "start", domain=s, records=[(k, a) for k, (a, _) in enumerate(shifts)])
    end = gp.Parameter(m, "end", domain=s, records=[(k, b) for k, (_, b) in enumerate(shifts)])
    length = gp.Parameter(m, "length", domain=s)
    length[s] = end[s] - start[s]
    arc = gp.Set(m, "arc", domain=[s, s], description="shift j can follow shift i")
    arc[i, j] = start[j] - end[i] >= MIN_DELAY
    long_break = gp.Set(m, "long_break", domain=[s, s], description="the time between the shifts counts as break")
    long_break[arc[i, j]] = start[j] - end[i] >= BREAK

    x = gp.Variable(m, "x", type="binary", domain=[s, s])
    first = gp.Variable(m, "first", type="binary", domain=s, description="first shift of a driver")
    last = gp.Variable(m, "last", type="binary", domain=s, description="last shift of a driver")
    driving = gp.Variable(m, "driving", type="positive", domain=s, description="driving time of the driver up to s")
    since_break = gp.Variable(m, "since_break", type="positive", domain=s, description="driving time since the break")
    begin = gp.Variable(m, "begin", type="positive", domain=s, description="start of the day of the driver of s")
    driving.lo[s], driving.up[s] = length[s], MAX_DRIVING
    since_break.lo[s], since_break.up[s] = length[s], MAX_WITHOUT_BREAK
    begin.lo[s], begin.up[s] = start[s] - SETUP - MAX_WORKING, start[s] - SETUP
    for shift in "012":  # upstream lets three different drivers start with the first three shifts
        first.fx[shift] = 1

    enter = gp.Equation(m, "enter", domain=s)
    enter[s] = first[s] + gp.Sum(arc[i, s], x[i, s]) == 1
    leave = gp.Equation(m, "leave", domain=s)
    leave[s] = last[s] + gp.Sum(arc[s, j], x[s, j]) == 1
    add_driving = gp.Equation(m, "add_driving", domain=[s, s])
    add_driving[arc[i, j]] = driving[j] >= driving[i] + length[j] - MAX_DRIVING * (1 - x[i, j])
    no_break = gp.Equation(m, "no_break", domain=[s, s])
    no_break[arc[i, j]].where[~long_break[i, j]] = since_break[j] >= since_break[i] + length[j] - MAX_WITHOUT_BREAK * (
        1 - x[i, j]
    )
    begin_first = gp.Equation(m, "begin_first", domain=s)
    begin_first[s] = begin[s] >= start[s] - SETUP - MAX_WORKING * (1 - first[s])
    big = gp.Parameter(m, "big", domain=[s, s])
    big[i, j] = gp.math.Max(0, start[j] - start[i] + MAX_WORKING)
    same_day = gp.Equation(m, "same_day", domain=[s, s])
    same_day[arc[i, j]] = begin[j] <= begin[i] + big[i, j] * (1 - x[i, j])
    same_day_too = gp.Equation(m, "same_day_too", domain=[s, s])
    same_day_too[arc[i, j]] = begin[j] >= begin[i] - MAX_WORKING * (1 - x[i, j])
    longest = gp.Equation(m, "longest", domain=s)
    longest[s] = end[s] + CLEANUP - begin[s] <= MAX_WORKING
    shortest = gp.Equation(m, "shortest", domain=s)
    shortest[s] = end[s] + CLEANUP - begin[s] >= MIN_WORKING * last[s]

    drivers = gp.Sum(s, first[s])
    options = gp.Options(relative_optimality_gap=0, absolute_optimality_gap=0.99, threads=4)
    equations = m.getEquations()
    fewest = gp.Model(m, "fewest", equations=equations, problem="MIP", sense="min", objective=drivers)
    fewest.solve(options=options)
    assert fewest.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    n_drivers = round(fewest.objective_value)

    team = gp.Equation(m, "team")
    team[...] = drivers == n_drivers
    idle = gp.Sum(arc[i, j], (start[j] - end[i]) * x[i, j])
    delay = gp.Model(m, "delay", equations=[*equations, team], problem="MIP", sense="min", objective=idle)
    delay.solve(options=options)
    assert delay.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"n_drivers": n_drivers, "objective": round(delay.objective_value)}


if __name__ == "__main__":
    print(solve())
