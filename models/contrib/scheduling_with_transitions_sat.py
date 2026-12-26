"""Order ten jobs on two machines with setup time and cost between job types (scheduling_with_transitions_sat.py).

A job runs on either machine with different durations. A change of the job type takes 3 time units and costs 5. As in
the upstream circuit constraints, each machine starts at 0 and jobs follow each other without idle time, so the
makespan of a machine is the sum of its durations and setup times. This is instance 0, the default of the sample.
"""

import gamspy as gp

DURATION = [(100, 2), (2, 100), (100, 16), (1, 38), (14, 10), (16, 17), (14, 14), (14, 15), (14, 13), (100, 38)]
TYPE = ["R6", "R3", "R1", "R1", "R1", "R3", "R3", "R3", "R3", "R1"]
SETUP_TIME, SETUP_COST = 3, 5


def solve():
    n = len(DURATION)
    m = gp.Container()
    v = gp.Set(m, "v", records=["depot", *(f"job{k}" for k in range(n))], description="jobs and start of the sequence")
    w = gp.Alias(m, "w", v)
    j = gp.Set(m, "j", domain=v, records=[f"job{k}" for k in range(n)], description="jobs")
    k = gp.Set(m, "k", records=["machine0", "machine1"], description="machines")
    records = [(f"job{a}", f"machine{b}", d) for a, row in enumerate(DURATION) for b, d in enumerate(row)]
    duration = gp.Parameter(m, "duration", domain=[v, k], records=records)
    changes = [(f"job{a}", f"job{b}") for a in range(n) for b in range(n) if TYPE[a] != TYPE[b]]
    change = gp.Set(m, "change", domain=[v, w], records=changes, description="pairs of jobs of different type")
    arc = gp.Variable(m, "arc", type="binary", domain=[v, w, k], description="w follows v on machine k")
    arc.fx[v, v, k] = 0
    present = gp.Variable(m, "present", type="binary", domain=[v, k], description="job runs on machine k")
    rank = gp.Variable(m, "rank", type="positive", domain=v)
    rank.up[v] = n - 1
    makespan = gp.Variable(m, "makespan", type="positive")

    one_machine = gp.Equation(m, "one_machine", domain=v)
    one_machine[j[v]] = gp.Sum(k, present[v, k]) == 1
    enter = gp.Equation(m, "enter", domain=[v, k])
    enter[v, k] = gp.Sum(w, arc[w, v, k]) == present[v, k]
    leave = gp.Equation(m, "leave", domain=[v, k])
    leave[v, k] = gp.Sum(w, arc[v, w, k]) == present[v, k]
    ranks = gp.Equation(m, "ranks", domain=[v, w])
    ranks[v, w].where[j[v] & j[w] & ~gp.math.same_as(v, w)] = rank[w] >= rank[v] + 1 - n * (1 - gp.Sum(k, arc[v, w, k]))
    finish = gp.Equation(m, "finish", domain=k)
    finish[k] = makespan >= (
        gp.Sum(j[v], duration[v, k] * present[v, k]) + SETUP_TIME * gp.Sum(change[v, w], arc[v, w, k])
    )
    setups = gp.Sum([change[v, w], k], arc[v, w, k])
    model = gp.Model(
        m,
        "transitions",
        equations=m.getEquations(),
        problem="MIP",
        sense="min",
        objective=makespan + SETUP_COST * setups,
    )
    model.solve(solver="cplex", options=gp.Options(relative_optimality_gap=0, absolute_optimality_gap=0.99, threads=4))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"objective": round(model.objective_value)}


if __name__ == "__main__":
    print(solve())
