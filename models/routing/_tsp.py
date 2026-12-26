"""Symmetric TSP with degree constraints and subtour elimination constraints that are added when violated.

The LP relaxation is solved first. An edge whose reduced cost exceeds the distance between the optimum and the LP bound
is in no optimal tour, so the integer model only needs the other edges.
"""

import gamspy as gp


def components(n, edges):
    """Connected components of the graph on 0..n-1."""
    label = list(range(n))

    def root(v):
        while label[v] != v:
            v = label[v]
        return v

    for a, b in edges:
        label[root(a)] = root(b)
    groups = {}
    for v in range(n):
        groups.setdefault(root(v), []).append(v)
    return list(groups.values())


def solve(distance, max_cuts=2000):
    n = len(distance)
    m = gp.Container()
    v = gp.Set(m, "v", records=range(n), description="nodes")
    i, j = gp.Alias(m, "i", v), gp.Alias(m, "j", v)
    edge = gp.Set(m, "edge", domain=[v, v], description="undirected edges, i < j")
    edge[i, j] = gp.Ord(i) < gp.Ord(j)
    pairs = [(a, b) for a in range(n) for b in range(a + 1, n)]
    d = gp.Parameter(m, "d", domain=[v, v], records=[(a, b, distance[a][b]) for a, b in pairs])
    x = gp.Variable(m, "x", type="binary", domain=[v, v], description="edge is in the tour")

    degree = gp.Equation(m, "degree", domain=v)
    degree[v] = gp.Sum(edge[v, j], x[v, j]) + gp.Sum(edge[i, v], x[i, v]) == 2
    c = gp.Set(m, "c", records=range(max_cuts), description="subtour cuts")
    member = gp.Set(m, "member", domain=[c, v], description="nodes of the eliminated subtour")
    size = gp.Parameter(m, "size", domain=c, description="number of nodes of the subtour, 0 if the cut is unused")
    subtour = gp.Equation(m, "subtour", domain=c)
    inside = gp.Sum(edge[i, j].where[member[c, i] & member[c, j]], x[i, j])
    subtour[c].where[size[c] > 0] = inside <= size[c] - 1

    length = gp.Sum(edge[i, j], d[i, j] * x[i, j])
    cuts = []
    # Distances are integers, so a gap below 1 proves optimality.
    options = gp.Options(relative_optimality_gap=0, absolute_optimality_gap=0.99, threads=4)

    def solve_with_cuts(problem, edges):
        while True:
            equations = [degree, subtour] if cuts else [degree]
            model = gp.Model(m, "tsp", equations=equations, problem=problem, sense="min", objective=length)
            model.solve(solver="cplex", options=options)
            if model.status in (gp.ModelStatus.InfeasibleGlobal, gp.ModelStatus.IntegerInfeasible):
                return float("inf"), []  # too few edges
            assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer), model.status
            level = x.toDense()
            used = [(a, b) for a, b in edges if level[a, b] > 1e-6]
            tours = components(n, used)
            if len(tours) == 1:
                return model.objective_value, used
            # The complement of a subtour gives the same cut, so the largest component is left out.
            cuts.extend(sorted(tours, key=len)[:-1])
            member.setRecords([(k, node) for k, tour in enumerate(cuts) for node in tour])
            size.setRecords([(k, len(tour)) for k, tour in enumerate(cuts)])

    bound, _ = solve_with_cuts("RMIP", pairs)
    reduced_cost = x.toDense("marginal")
    allowance = max(1, 0.02 * bound)
    while True:
        kept = [(a, b) for a, b in pairs if reduced_cost[a, b] <= allowance]
        edge.setRecords(kept)
        objective, used = solve_with_cuts("MIP", kept)
        if objective <= bound + allowance:
            return {"objective": objective, "tour": order(used)}
        allowance *= 2


def order(edges):
    """Nodes of the tour in visiting order, starting at node 0."""
    neighbours = {}
    for a, b in edges:
        neighbours.setdefault(a, []).append(b)
        neighbours.setdefault(b, []).append(a)
    tour, previous = [0], None
    while len(tour) < len(neighbours):
        following = next(node for node in neighbours[tour[-1]] if node != previous)
        previous = tour[-1]
        tour.append(following)
    return tour
