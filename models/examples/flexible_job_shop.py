"""Job shop where every task can run on each of three machines (flexible_job_shop_sat.py)."""

import gamspy as gp

JOBS = [  # job: tasks: duration on machine 0, 1, 2
    [(3, 1, 5), (2, 4, 6), (2, 3, 1)],
    [(2, 3, 4), (1, 5, 4), (2, 1, 4)],
    [(2, 1, 4), (2, 3, 4), (3, 1, 5)],
]


def solve():
    tasks = {f"j{a}t{b}": task for a, job in enumerate(JOBS) for b, task in enumerate(job)}
    horizon = sum(max(task) for task in tasks.values())
    m = gp.Container()
    t = gp.Set(m, "t", records=list(tasks), description="tasks")
    i, j = gp.Alias(m, "i", t), gp.Alias(m, "j", t)
    r = gp.Set(m, "r", records=range(3), description="machines")
    names = list(tasks)
    consecutive = [(p, q) for p, q in zip(names, names[1:]) if p[:2] == q[:2]]
    follows = gp.Set(m, "follows", domain=[t, t], records=consecutive, description="consecutive tasks of a job")
    records = [(name, k, d) for name, task in tasks.items() for k, d in enumerate(task)]
    duration = gp.Parameter(m, "duration", domain=[t, r], records=records)
    on = gp.Variable(m, "on", type="binary", domain=[t, r], description="task t runs on machine r")
    start = gp.Variable(m, "start", type="positive", domain=t)
    start.up[t] = horizon
    before = gp.Variable(m, "before", type="binary", domain=[t, t], description="i runs before j")
    makespan = gp.Variable(m, "makespan", type="positive")

    once = gp.Equation(m, "once", domain=t)
    once[t] = gp.Sum(r, on[t, r]) == 1
    length = gp.Sum(r, duration[i, r] * on[i, r])
    chain = gp.Equation(m, "chain", domain=[t, t])
    chain[follows[i, j]] = start[j] >= start[i] + length
    order = gp.Equation(m, "order", domain=[t, t])
    order[i, j].where[~i.sameAs(j)] = start[j] >= start[i] + length - 2 * horizon * (1 - before[i, j])
    same_machine = gp.Equation(m, "same_machine", domain=[t, t, r])
    same_machine[i, j, r].where[gp.Ord(i) < gp.Ord(j)] = before[i, j] + before[j, i] >= on[i, r] + on[j, r] - 1
    end = gp.Equation(m, "end", domain=t)
    end[i] = makespan >= start[i] + length
    model = gp.Model(
        m,
        "flexible",
        equations=[once, chain, order, same_machine, end],
        problem="MIP",
        sense="min",
        objective=makespan,
    )
    options = gp.Options(relative_optimality_gap=0, absolute_optimality_gap=0.99, threads=4)
    model.solve(solver="cplex", options=options)
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"objective": round(model.objective_value, 6)}


if __name__ == "__main__":
    print(solve())
