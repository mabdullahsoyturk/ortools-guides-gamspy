"""Single closed loop along the edges of a grid graph, with subtours cut off after each solve."""

import gamspy as gp

MAX_CUTS = 400


class Loop:
    """Binary variables use[n, k] for the undirected edges and visit[n] for the nodes, each with degree 0 or 2."""

    def __init__(self, m, nodes):
        def name(node):
            return f"r{node[0] + 1}c{node[1] + 1}"

        self.m = m
        self.names = {name(node): node for node in nodes}
        near = [((i, j), k) for i, j in nodes for k in ((i, j + 1), (i + 1, j)) if k in nodes]
        n = self.n = gp.Set(m, "n", records=list(self.names), description="nodes")
        k = self.k = gp.Alias(m, "k", n)
        self.edge = gp.Set(m, "edge", domain=[n, n], records=[(name(a), name(b)) for a, b in near])
        edge = self.edge
        self.use = gp.Variable(m, "use", type="binary", domain=[n, n], description="edge is part of the loop")
        self.visit = gp.Variable(m, "visit", type="binary", domain=n, description="node is on the loop")
        degree = gp.Equation(m, "degree", domain=n)
        degree[n] = gp.Sum(edge[n, k], self.use[n, k]) + gp.Sum(edge[k, n], self.use[k, n]) == 2 * self.visit[n]

        # the loop crosses the border of a node set at least twice if it has one edge inside and one outside
        q = gp.Set(m, "q", records=[f"q{i}" for i in range(1, MAX_CUTS + 1)], description="cuts")
        self.border = gp.Set(m, "border", domain=[q, n, n], description="edges between the node set and the rest")
        self.pair = gp.Set(m, "pair", domain=[q, n, n], description="an edge inside and an edge outside the node set")
        connect = gp.Equation(m, "connect", domain=q)
        connect[q].where[gp.Sum(self.pair[q, n, k], 1)] = gp.Sum(self.border[q, n, k], self.use[n, k]) >= 2 * (
            gp.Sum(self.pair[q, n, k], self.use[n, k]) - 1
        )
        # loops that were found already
        self.known = gp.Set(m, "known", domain=[q, n, n], description="edges of the loops found so far")
        other = gp.Equation(m, "other", domain=q)
        other[q].where[gp.Sum(self.known[q, n, k], 1)] = (
            gp.Sum(self.known[q, n, k], self.use[n, k]) <= gp.Sum(self.known[q, n, k], 1) - 1
        )
        self.degree, self.connect, self.other = degree, connect, other
        self.edges = [(name(a), name(b)) for a, b in near]
        self.borders, self.pairs, self.found = [], [], []
        self.cuts = 0

    def components(self):
        records = self.use.records
        used = [(a, b) for a, b, level in zip(records.iloc[:, 0], records.iloc[:, 1], records["level"]) if level > 0.5]
        parts = []
        for a, b in used:
            touching = [part for part in parts if a in part[0] or b in part[0]]
            merged = ({a, b}.union(*(p[0] for p in touching)), [(a, b)] + [e for p in touching for e in p[1]])
            parts = [part for part in parts if part not in touching] + [merged]
        return parts

    def solve(self, equations, **options):
        """Solve with the given further equations until the solution is one loop; `options` go to gp.Model.

        Returns the model and the edges as pairs of (row, column), or None instead of the edges if it is infeasible.
        """
        while True:
            active = [self.degree, *equations]
            active += [self.connect] * bool(self.pairs) + [self.other] * bool(self.found)
            model = gp.Model(self.m, "single_loop", equations=active, problem="MIP", **options)
            model.solve(solver="cplex", options=gp.Options(relative_optimality_gap=0, threads=4))
            if model.status in (gp.ModelStatus.IntegerInfeasible, gp.ModelStatus.InfeasibleGlobal):
                return model, None
            assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer), model.status
            parts = self.components()
            if len(parts) == 1:
                return model, sorted((self.names[a], self.names[b]) for a, b in parts[0][1])
            for position, (nodes, edges) in enumerate(parts):
                self.cuts += 1
                q = f"q{self.cuts}"
                self.borders += [(q, a, b) for a, b in self.edges if (a in nodes) != (b in nodes)]
                self.pairs += [(q, *edges[0]), (q, *parts[position - 1][1][0])]
            self.border.setRecords(self.borders)
            self.pair.setRecords(self.pairs)

    def forbid(self, loop):
        """Exclude one loop; every other loop stays feasible because no loop contains another one."""
        label = {node: name for name, node in self.names.items()}
        q = f"q{len({k for k, _, _ in self.found}) + 1}"
        self.found += [(q, label[a], label[b]) for a, b in loop]
        self.known.setRecords(self.found)
