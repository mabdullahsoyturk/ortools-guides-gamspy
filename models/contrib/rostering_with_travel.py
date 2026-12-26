"""Give six jobs with time windows to three workers of different cost (rostering_with_travel.py).

Upstream also creates an optional travel interval per job and worker and a literal that compares two start times, but
no constraint ever forces them to be present or uses them. They cannot change the optimum and are left out here.
"""

import gamspy as gp

JOBS = [(3, 0, 6), (5, 0, 6), (1, 3, 7), (1, 3, 5), (3, 0, 3), (3, 0, 8)]  # duration, earliest start, latest end
WORKERS = 3


def solve():
    m = gp.Container()
    t = gp.Set(m, "t", records=range(max(end for *_, end in JOBS)), description="time")
    u = gp.Alias(m, "u", t)
    j = gp.Set(m, "j", records=[f"job{k}" for k in range(len(JOBS))], description="jobs")
    w = gp.Set(m, "w", records=[f"worker{k}" for k in range(WORKERS)], description="workers")
    duration = gp.Parameter(m, "duration", domain=j, records=[(f"job{k}", row[0]) for k, row in enumerate(JOBS)])
    earliest = gp.Parameter(m, "earliest", domain=j, records=[(f"job{k}", row[1]) for k, row in enumerate(JOBS)])
    latest = gp.Parameter(m, "latest", domain=j, records=[(f"job{k}", row[2]) for k, row in enumerate(JOBS)])
    x = gp.Variable(m, "x", type="binary", domain=[j, w, t], description="worker w starts job j at time t")
    x.fx[j, w, t].where[(t.val < earliest[j]) | (t.val + duration[j] > latest[j])] = 0

    done = gp.Equation(m, "done", domain=j)
    done[j] = gp.Sum([w, t], x[j, w, t]) == 1
    no_overlap = gp.Equation(m, "no_overlap", domain=[w, t])
    running = (u.val <= t.val) & (u.val > t.val - duration[j])
    no_overlap[w, t] = gp.Sum(gp.Domain(j, u).where[running], x[j, w, u]) <= 1
    cost = gp.Sum([j, w, t], 10 * gp.Ord(w) * x[j, w, t])
    model = gp.Model(m, "roster", equations=m.getEquations(), problem="MIP", sense="min", objective=cost)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
