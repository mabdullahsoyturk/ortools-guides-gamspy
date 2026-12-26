"""Two-index routing model shared by the routing samples.

Vehicles are identical, so x[i, j] only says that some vehicle drives from i to j. Quantities that accumulate along a
route (distance, load, time) are flows on the arcs: the flow on a used arc is the amount accumulated by its vehicle.
With a positive amount per arc or node these flows also exclude subtours.
"""

import gamspy as gp


class Routing:
    def __init__(self, cost, vehicles, source=0, sink=0, forbidden=()):
        """`source` is a node, or a list of nodes from which one vehicle each may leave."""
        n = len(cost)
        self.vehicles = vehicles
        sources = source if isinstance(source, list) else [source]
        inner = [k for k in range(n) if k not in sources and k != sink]
        self.m = m = gp.Container()
        self.n = nodes = gp.Set(m, "n", records=range(n), description="nodes")
        self.c = gp.Set(m, "c", domain=nodes, records=inner, description="customers")
        self.s = gp.Set(m, "s", domain=nodes, records=sources, description="nodes where vehicles start")
        self.sink = str(sink)
        self.i, self.j = gp.Alias(m, "i", nodes), gp.Alias(m, "j", nodes)
        i, j, c = self.i, self.j, self.c
        arcs = [(a, b) for a in sources + inner for b in inner + [sink] if a != b and (a in inner or b in inner)]
        arcs = [arc for arc in arcs if arc not in set(forbidden)]
        self.arc = arc = gp.Set(m, "arc", domain=[nodes, nodes], records=arcs)
        self.cost = self.matrix("cost", cost)
        self.x = x = gp.Variable(m, "x", type="binary", domain=[nodes, nodes])
        self.visit = gp.Variable(m, "visit", type="binary", domain=nodes, description="customer is served")
        self.visit.lo[c] = 1

        enter = gp.Equation(m, "enter", domain=nodes)
        enter[c] = gp.Sum(arc[i, c], x[i, c]) == self.visit[c]
        leave = gp.Equation(m, "leave", domain=nodes)
        leave[c] = gp.Sum(arc[c, j], x[c, j]) == self.visit[c]
        fleet = gp.Equation(m, "fleet", domain=nodes)
        fleet[self.s] = gp.Sum(arc[self.s, j], x[self.s, j]) <= (1 if len(sources) > 1 else vehicles)
        self.equations = [enter, leave, fleet]
        self.travel_cost = gp.Sum(arc[i, j], self.cost[i, j] * x[i, j])

    def matrix(self, name, values):
        records = [(a, b, v) for a, row in enumerate(values) for b, v in enumerate(row)]
        return gp.Parameter(self.m, name, domain=[self.n, self.n], records=records)

    def vector(self, name, values):
        return gp.Parameter(self.m, name, domain=self.n, records=list(enumerate(values)))

    def equation(self, name, domain=None):
        """Create an equation and add it to the model."""
        self.equations.append(gp.Equation(self.m, name, domain=domain))
        return self.equations[-1]

    def accumulate(self, name, amount, limit):
        """Flow f[i, j]: amount collected on the route up to and including arc (i, j)."""
        i, j, c, s, arc, x = self.i, self.j, self.c, self.s, self.arc, self.x
        f = gp.Variable(self.m, name, type="positive", domain=[self.n, self.n])
        first = self.equation(f"{name}_first", [self.n, self.n])
        first[arc[s, j]] = f[s, j] == amount[s, j] * x[s, j]
        balance = self.equation(f"{name}_balance", self.n)
        balance[c] = gp.Sum(arc[c, j], f[c, j]) == gp.Sum(arc[i, c], f[i, c]) + gp.Sum(
            arc[c, j], amount[c, j] * x[c, j]
        )
        below = self.equation(f"{name}_limit", [self.n, self.n])
        below[arc[i, j]] = f[i, j] <= limit * x[i, j]
        return f

    def load(self, name, demand, capacity):
        """Vehicle load after leaving i; the demands may be negative."""
        i, j = self.i, self.j
        amount = gp.Parameter(self.m, f"{name}_amount", domain=[self.n, self.n])
        amount[i, j].where[self.arc[i, j]] = demand[i]
        return self.accumulate(name, amount, capacity)

    def shorten(self, f, amount, limit):
        """Valid bounds on a distance flow: the way from the depot to i and the way back from j are never shorter."""
        i, j, arc, x = self.i, self.j, self.arc, self.x
        back = self.equation("way_back", [self.n, self.n])
        back[arc[i, self.c[j]]] = f[i, j] <= (limit - amount[j, self.sink]) * x[i, j]
        there = self.equation("way_there", [self.n, self.n])
        there[arc[self.c[i], j]] = f[i, j] >= (amount["0", i] + amount[i, j]) * x[i, j]

    def longest(self, f, amount, name="longest"):
        """Variable that is at least the amount accumulated on every route."""
        c, j, x = self.c, self.j, self.x
        span = gp.Variable(self.m, name, type="positive")
        last = self.equation(f"{name}_route", self.n)
        # f[c, j] plus the direct way from j to the sink is a lower bound on the length of the route through c.
        last[c] = span >= gp.Sum(self.arc[c, j], f[c, j] + amount[j, self.sink].where[~j.sameAs(self.sink)] * x[c, j])
        # Valid: the vehicles together travel at most `vehicles` times the longest route.
        together = self.equation(f"{name}_together")
        together[...] = self.vehicles * span >= gp.Sum(self.arc[c, self.sink], f[c, self.sink])
        return span

    def time_windows(self, amount, earliest, latest):
        """Flow t[i, j]: time at which the service at i starts, on the arc by which i is left. Waiting is allowed."""
        i, j, c, arc, x = self.i, self.j, self.c, self.arc, self.x
        t = gp.Variable(self.m, "t", type="positive", domain=[self.n, self.n])
        after = self.equation("after", self.n)
        after[c] = gp.Sum(arc[c, j], t[c, j]) >= gp.Sum(arc[i, c], t[i, c] + amount[i, c] * x[i, c])
        opens = self.equation("opens", [self.n, self.n])
        opens[arc[i, j]] = t[i, j] >= earliest[i] * x[i, j]
        closes = self.equation("closes", [self.n, self.n])
        closes[arc[i, j]] = t[i, j] <= latest[i] * x[i, j]
        return t

    def minimize(self, objective, **options):
        """Solve to proven optimality. All costs are integers, so an absolute gap below 1 is enough."""
        model = gp.Model(self.m, "routing", equations=self.equations, problem="MIP", sense="min", objective=objective)
        settings = {"relative_optimality_gap": 0, "absolute_optimality_gap": 0.99, "threads": 4} | options
        model.solve(solver="cplex", options=gp.Options(**settings))
        assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer), model.status
        assert abs(model.objective_value - model.objective_estimation) < 1
        level = self.x.toDense()
        self.used = [(a, b) for a, b in zip(*(level > 0.5).nonzero())]
        return round(model.objective_value)

    def routes(self):
        """Node sequences of the vehicles, sorted."""
        successor = {int(a): int(b) for a, b in self.used if str(a) not in self.s.toList()}
        routes = []
        for a, b in self.used:
            if str(a) in self.s.toList():
                route = [int(a), int(b)]
                while route[-1] in successor and str(route[-1]) != self.sink:
                    route.append(successor[route[-1]])
                routes.append(route)
        return sorted(routes)


class BreakRouting(Routing):
    """Routing where each vehicle takes one break, which may interrupt driving and waiting but not a service.

    A break that lies after the end of the route is allowed as well. t[i, j] is the time at which the service at i
    starts, on the arc by which i is left; pause[i, j] = 1 if the break is taken between i and j.
    """

    def drive(self, amount, service, pause_length, max_wait=None, start=None):
        """`start[i, j]` is the departure time on the arcs that leave the depot (default 0)."""
        i, j, c, s, arc, x = self.i, self.j, self.c, self.s, self.arc, self.x
        m, two = self.m, [self.n, self.n]
        self.t = t = gp.Variable(m, "t", type="positive", domain=two)
        self.wait = wait = gp.Variable(m, "wait", type="positive", domain=two)
        self.pause = pause = gp.Variable(m, "pause", type="binary", domain=two)
        self.paused = paused = gp.Variable(m, "paused", type="positive", domain=two, description="break was before i")
        depart = self.equation("depart", two)
        depart[arc[s, j]] = t[s, j] == (0 if start is None else start[s, j])
        arrive = self.equation("arrive", self.n)
        arrive[c] = gp.Sum(arc[c, j], t[c, j]) == gp.Sum(arc[i, c], t[i, c] + amount[i, c] * x[i, c] + wait[i, c])
        # On an arc with the break the service at i needs extra time if the travel time does not cover it.
        self.extra = extra = gp.Parameter(m, "extra", domain=two)
        extra[arc[i, j]] = gp.math.Max(0, service[i] - amount[i, j])
        long_enough = self.equation("long_enough", two)
        long_enough[arc[i, j]] = wait[i, j] >= (pause_length + extra[i, j]) * pause[i, j]
        if max_wait is not None:
            short_enough = self.equation("short_enough", two)
            short_enough[arc[i, j]] = wait[i, j] <= max_wait * x[i, j]
        only_used = self.equation("only_used", two)
        only_used[arc[i, j]] = pause[i, j] + paused[i, j] <= x[i, j]
        none_yet = self.equation("none_yet", two)
        none_yet[arc[s, j]] = paused[s, j] == 0
        remember = self.equation("remember", self.n)
        remember[c] = gp.Sum(arc[c, j], paused[c, j]) == gp.Sum(arc[i, c], paused[i, c] + pause[i, c])

    def end_time(self, amount, c):
        """Arrival at the depot if c is the last customer, else 0."""
        sink = self.sink
        return self.t[c, sink] + amount[c, sink] * self.x[c, sink] + self.wait[c, sink]
