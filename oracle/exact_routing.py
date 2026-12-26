"""Exact CP-SAT models of the routing samples, whose own search is heuristic.

`Exact` mirrors the calls that the samples make on the routing library: one circuit per vehicle, one integer variable
per node for every dimension, slack on the arcs, and a global span cost over the vehicles in use. Two checks tie a model
to its sample: with the routes fixed to those that the sample found, it must reproduce the cost reported by the sample,
and its proven optimum must not be larger.
"""

import os

from ortools.linear_solver.python import model_builder
from ortools.sat.python import cp_model

TIME_LIMIT = 900.0
WORKERS = 4


class Exact:
    def __init__(self, cost, vehicles, starts=None, ends=None, identical=None):
        self.n, self.vehicles = len(cost), vehicles
        self.starts, self.ends = starts or [0] * vehicles, ends or [0] * vehicles
        self.identical = len(set(self.starts)) == 1 if identical is None else identical
        self.model = model = cp_model.CpModel()
        self.inner = [k for k in range(self.n) if k not in self.starts and k not in self.ends]
        self.visit = {k: model.new_bool_var(f"visit{k}") for k in self.inner}
        self.used = [model.new_bool_var(f"used{v}") for v in range(vehicles)]
        self.interchangeable = []  # optional nodes that differ only in their number
        self.next = {}
        self.at = {}
        self.cost = []
        for v in range(vehicles):
            circuit = [(0, 0, ~self.used[v])]
            for a in [None, *self.inner]:
                for b in [None, *self.inner]:
                    if a == b:
                        continue
                    arc = self.next[v, a, b] = model.new_bool_var("")
                    circuit.append((0 if a is None else a + 1, 0 if b is None else b + 1, arc))
                    self.cost.append(cost[self.starts[v] if a is None else a][self.ends[v] if b is None else b] * arc)
            for k in self.inner:
                self.at[v, k] = model.new_bool_var("")
                circuit.append((k + 1, k + 1, ~self.at[v, k]))
                model.add_implication(self.at[v, k], self.used[v])  # every tour contains the depot
            model.add_circuit(circuit)
        for k in self.inner:
            model.add(sum(self.at[v, k] for v in range(vehicles)) == self.visit[k])

    def required(self, nodes=None):
        for k in self.inner if nodes is None else nodes:
            self.model.add(self.visit[k] == 1)

    def dimension(self, transit, slack, capacity, start=(0, 0)):
        """Returns cumul(v, node); node None is the start and "end" the end of vehicle v."""
        model = self.model
        cumul = {k: model.new_int_var(0, capacity, "") for k in self.inner}
        first = [model.new_int_var(*start, "") for _ in range(self.vehicles)]
        last = [model.new_int_var(0, capacity, "") for _ in range(self.vehicles)]
        for (v, a, b), arc in self.next.items():
            i, j = self.starts[v] if a is None else a, self.ends[v] if b is None else b
            gap = (last[v] if b is None else cumul[b]) - (first[v] if a is None else cumul[a]) - transit[i][j]
            if slack:
                model.add(gap >= 0).only_enforce_if(arc)
                model.add(gap <= slack).only_enforce_if(arc)
            else:
                model.add(gap == 0).only_enforce_if(arc)
        return cumul, first, last

    def span(self, first, last, coefficient):
        """Global span cost: largest end minus smallest start over the vehicles in use."""
        high, low = self.model.new_int_var(0, 10**6, ""), self.model.new_int_var(0, 10**6, "")
        for v in range(self.vehicles):
            self.model.add(high >= last[v]).only_enforce_if(self.used[v])
            self.model.add(low <= first[v]).only_enforce_if(self.used[v])
        self.model.add(low <= high)

        self.cost.append(coefficient * (high - low))

    def solve(self, routes=None):
        """Proven optimum, or the best cost with the given routes (lists of nodes between start and end)."""
        model = self.model.clone()
        model.minimize(sum(self.cost))
        if routes is None and self.identical:
            # The first customers of the vehicles are in decreasing order, unused vehicles come last.
            first = [sum((k + 1) * self.next[v, None, k] for k in self.inner) for v in range(self.vehicles)]
            for v in range(self.vehicles - 1):
                model.add(first[v] >= first[v + 1])
        if routes is None:
            for a, b in zip(self.interchangeable, self.interchangeable[1:]):
                model.add_implication(self.visit[b], self.visit[a])
                for v in range(self.vehicles):  # the used ones are in order of the vehicles
                    for w in range(v):
                        model.add_bool_or(~self.at[v, a], ~self.at[w, b])
        if routes is not None:
            for v, route in enumerate(routes):
                stops = [None, *route, None]
                chosen = set(zip(stops, stops[1:])) if route else set()
                for (w, a, b), arc in self.next.items():
                    if w == v:
                        model.add(model.get_bool_var_from_proto_index(arc.index) == ((a, b) in chosen))
        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = TIME_LIMIT
        solver.parameters.num_workers = WORKERS
        solver.parameters.log_search_progress = bool(os.environ.get("LOG"))
        status = solver.solve(model)
        if status != cp_model.OPTIMAL:
            return solver.status_name(status), solver.best_objective_bound
        return round(solver.objective_value)


def symmetric_tsp(distance):
    """Proven optimal tour length: degree constraints and lazily added subtour cuts, solved with HiGHS."""
    n = len(distance)
    model = model_builder.Model()
    edges = [(a, b) for a in range(n) for b in range(a + 1, n)]
    x = {edge: model.new_bool_var(f"x{edge}") for edge in edges}
    incident = [[] for _ in range(n)]
    for (a, b), variable in x.items():
        incident[a].append(variable)
        incident[b].append(variable)
    for variables in incident:
        model.add(sum(variables) == 2)
    model.minimize(sum(distance[a][b] * variable for (a, b), variable in x.items()))
    solver = model_builder.Solver("highs")
    while True:
        assert solver.solve(model) == model_builder.SolveStatus.OPTIMAL
        neighbours = [[] for _ in range(n)]
        for (a, b), variable in x.items():
            if solver.value(variable) > 0.5:
                neighbours[a].append(b)
                neighbours[b].append(a)
        unseen, tours = set(range(n)), []
        while unseen:
            tour, stack = [], [unseen.pop()]
            while stack:
                tour.append(stack.pop())
                following = [b for b in neighbours[tour[-1]] if b in unseen]
                unseen.difference_update(following)
                stack += following
            tours.append(sorted(tour))
        if len(tours) == 1:
            return round(solver.objective_value)
        for tour in tours:
            if len(tour) <= n // 2:
                model.add(sum(x[a, b] for k, a in enumerate(tour) for b in tour[k + 1 :]) <= len(tour) - 1)
