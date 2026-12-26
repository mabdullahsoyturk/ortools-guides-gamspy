"""Setup times, release and due dates on one machine (single_machine_scheduling_with_setup_release_due_dates_sat.py).

Upstream uses interval variables and a circuit. Here x[i, j] = 1 if job j directly follows job i, and t[i, j] is the end
of job i, carried on the arc that is used. The machine may only wait before a job with a release date. Upstream also
shifts the smallest setup time of each job into its duration, which does not change the problem and is left out.
The full instance (15 jobs) does not close within minutes, so the default holds the first jobs only.
"""

import csv
from pathlib import Path

import gamspy as gp

DATA = Path(__file__).resolve().parents[2] / "data" / "setup_times.csv"
DURATION = [2546, 8589, 5953, 3710, 3630, 3016, 4148, 8706, 1604, 5502, 9983, 6209, 9920, 7860, 2176]
DUE = {2: 28569, 4: 98104, 5: 27644, 6: 55274, 7: 57364, 10: 60875, 11: 96637, 12: 77888}
RELEASE = {4: 19380, 7: 48657, 9: 27932, 12: 24876}
PRECEDENCES = [(0, 2), (1, 2)]
IDLE = "idle"  # before the first and after the last job


def solve(size=11):
    with DATA.open() as file:
        rows = [[int(v) for v in row] for row in csv.reader(file)]  # row 0: first job on the machine
    jobs = range(size)
    setup_rows = [row[:size] for row in rows[: size + 1]]
    released_jobs = [k for k in RELEASE if k < size]
    names = [IDLE, *jobs]
    horizon = sum(DURATION[:size]) + sum(max(row[k] for row in setup_rows) for k in jobs)
    m = gp.Container()
    n = gp.Set(m, "n", records=names, description="jobs and the idle machine")
    i, j = gp.Alias(m, "i", n), gp.Alias(m, "j", n)
    job = gp.Set(m, "job", domain=n, records=jobs)
    released = gp.Set(m, "released", domain=n, records=released_jobs, description="jobs with a release date")
    arc = gp.Set(m, "arc", domain=[n, n])
    before = gp.Set(m, "before", domain=[n, n], records=PRECEDENCES)
    records = [(a, k, row[k]) for a, row in zip(names, setup_rows) for k in jobs if a != k]
    setup = gp.Parameter(m, "setup", domain=[n, n], records=records)
    duration = gp.Parameter(m, "duration", domain=n, records=list(enumerate(DURATION[:size])))
    release = gp.Parameter(m, "release", domain=n, records=[(k, RELEASE[k]) for k in released_jobs])
    due = gp.Parameter(m, "due", domain=n, records=[(k, DUE.get(k, horizon)) for k in jobs])

    # Leave out the arcs on which j would end after its due date even if i ends as early as possible.
    earliest = gp.Parameter(m, "earliest", domain=n, description="earliest end")
    earliest[job] = gp.math.Max(release[job], setup[IDLE, job]) + duration[job]
    for _ in PRECEDENCES:
        earliest[job[j]] = gp.math.Max(earliest[j], gp.Smax(before[i, j], earliest[i]) + duration[j])
    arc[i, j] = ~i.sameAs(j) & ~before[j, i] & ((earliest[i] + setup[i, j] + duration[j] <= due[j]) | ~job[j])

    x = gp.Variable(m, "x", type="binary", domain=[n, n], description="j directly follows i")
    t = gp.Variable(m, "t", type="positive", domain=[n, n], description="end of job i on the used arc")
    wait = gp.Variable(m, "wait", type="positive", domain=n)
    wait.up[job[n]].where[~released[n]] = 0

    enter = gp.Equation(m, "enter", domain=n)
    enter[n] = gp.Sum(arc[i, n], x[i, n]) == 1
    leave = gp.Equation(m, "leave", domain=n)
    leave[n] = gp.Sum(arc[n, j], x[n, j]) == 1
    follow = gp.Equation(m, "follow", domain=n)
    follow[job] = gp.Sum(arc[job, j], t[job, j]) == wait[job] + duration[job] + gp.Sum(
        arc[i, job], t[i, job] + setup[i, job] * x[i, job]
    )
    late = gp.Equation(m, "late", domain=[n, n])
    late[arc[i, j]] = t[i, j] <= due[i] * x[i, j]
    early = gp.Equation(m, "early", domain=[n, n])
    early[arc[i, j]] = t[i, j] >= earliest[i] * x[i, j]
    precedence = gp.Equation(m, "precedence", domain=[n, n])
    precedence[before[i, j]] = gp.Sum(arc[i, n], t[i, n]) <= gp.Sum(arc[j, n], t[j, n]) - duration[j]

    makespan = gp.Sum(job, t[job, IDLE])
    model = gp.Model(m, "machine", equations=m.getEquations(), problem="MIP", sense="min", objective=makespan)
    options = gp.Options(relative_optimality_gap=0, absolute_optimality_gap=0.99, threads=4)
    model.solve(solver="cplex", options=options)
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    assert abs(model.objective_value - model.objective_estimation) < 1
    return {"objective": round(model.objective_value)}


if __name__ == "__main__":
    print(solve())
