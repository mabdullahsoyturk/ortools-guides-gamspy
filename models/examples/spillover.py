"""Buy machines of several types to run virtual machines (spillover_sat.py).

VM demand arrives evenly over the time horizon and uses the compatible machine types in a given order: the next type is
used once the previous ones have run out. The instance was drawn with the upstream generator and seed 13: 60 machine
types, 250 VM types and 5 machine types per VM. CP-SAT does not prove the optimum of the default size (100, 500, 10).
"""

import csv
import math
from pathlib import Path

import gamspy as gp

DATA = Path(__file__).resolve().parents[2] / "data"
SERVICE_LEVEL, HORIZON = 0.95, 100


def solve():
    with (DATA / "spillover_machines.csv").open() as file:
        costs = [(row["machine"], float(row["cost"])) for row in csv.DictReader(file)]
    with (DATA / "spillover_vms.csv").open() as file:
        uses = [{key: int(value) for key, value in row.items()} for row in csv.DictReader(file)]
    demands = {use["vm"]: use["demand"] for use in uses}
    m = gp.Container()
    v = gp.Set(m, "v", records=list(demands), description="types of virtual machines")
    k = gp.Set(m, "k", records=[name for name, _ in costs], description="machine types")
    cost = gp.Parameter(m, "cost", domain=k, records=costs)
    demand = gp.Parameter(m, "demand", domain=v, records=list(demands.items()))
    fits = gp.Set(m, "fits", domain=[v, k], records=[(u["vm"], u["machine"]) for u in uses])
    needed = gp.Parameter(
        m,
        "needed",
        domain=[v, k],
        records=[(u["vm"], u["machine"], math.ceil(u["demand"] / u["copies"])) for u in uses],
        description="machines of type k that run all VMs of type v",
    )
    q = gp.Alias(m, "q", k)
    earlier = [(a["vm"], a["machine"], b["machine"]) for n, a in enumerate(uses) for b in uses[n - a["rank"] : n]]
    after = gp.Set(m, "after", domain=[v, k, k], records=earlier, description="v prefers q to k")

    bought = gp.Variable(m, "bought", type="integer", domain=k)
    bought.up[k] = sum(demands.values())
    runs_out = gp.Variable(m, "runs_out", type="integer", domain=k, description="time when type k is used up")
    runs_out.up[k] = HORIZON
    starts = gp.Variable(m, "starts", type="integer", domain=[v, k], description="time when v starts to use k")
    starts.up[v, k] = HORIZON
    met = gp.Variable(m, "met", type="integer", domain=v, description="VMs of type v that get a machine")
    met.up[v] = demand[v]

    served = gp.Sum(fits[v, k], runs_out[k] - starts[v, k])
    service = gp.Equation(m, "service")
    service[...] = gp.Sum(v, met[v]) >= math.ceil(SERVICE_LEVEL * sum(demands.values()))
    meet = gp.Equation(m, "meet", domain=v)
    meet[v] = HORIZON * met[v] <= demand[v] * served
    within = gp.Equation(m, "within", domain=v, description="v is served at most the whole time")
    within[v] = served <= HORIZON
    order = gp.Equation(m, "order", domain=[v, k, k])
    order[after[v, k, q]] = starts[v, k] >= runs_out[q]
    before_end = gp.Equation(m, "before_end", domain=[v, k])
    before_end[fits[v, k]] = starts[v, k] <= runs_out[k]
    enough = gp.Equation(m, "enough", domain=k)
    enough[k] = gp.Sum(fits[v, k], needed[v, k] * (runs_out[k] - starts[v, k])) <= HORIZON * bought[k]
    model = gp.Model(
        m,
        "spillover",
        equations=[service, meet, within, order, before_end, enough],
        problem="MIP",
        sense="min",
        objective=gp.Sum(k, cost[k] * bought[k]),
    )
    model.solve(solver="cplex", options=gp.Options(relative_optimality_gap=1e-7, threads=4))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
