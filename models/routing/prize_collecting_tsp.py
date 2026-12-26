"""Round trip of limited length with a prize for each visited city (prize_collecting_tsp_sat.py).

The CP-SAT sample maximizes the prizes minus the distance. The routing sample (prize_collecting_tsp.py) minimizes
the distance plus the prizes
that are not collected, which differs by the constant sum of all prizes. Upstream uses a circuit with optional nodes;
here the edges are undirected and violated subtour cuts are added: a visited city needs two edges out of every set of
cities that contains it but not the depot. The default holds the first cities only.
"""

import _data
import _tsp
import gamspy as gp

MAX_DISTANCE = 80000
PRIZES = [0, *([60000, 50000, 40000, 30000] * 10)[1:]]


def solve(size=24, max_cuts=5000):
    distance = [row[:size] for row in _data.city_distances()[:size]]
    m = gp.Container()
    v = gp.Set(m, "v", records=range(size), description="cities, 0 is the depot")
    i, j = gp.Alias(m, "i", v), gp.Alias(m, "j", v)
    edge = gp.Set(m, "edge", domain=[v, v], description="undirected edges, i < j")
    edge[i, j] = gp.Ord(i) < gp.Ord(j)
    records = [(a, b, distance[a][b]) for a in range(size) for b in range(a + 1, size)]
    d = gp.Parameter(m, "d", domain=[v, v], records=records)
    prize = gp.Parameter(m, "prize", domain=v, records=list(enumerate(PRIZES[:size])))
    x = gp.Variable(m, "x", type="binary", domain=[v, v], description="edge is in the tour")
    visit = gp.Variable(m, "visit", type="binary", domain=v)
    visit.fx["0"] = 1

    degree = gp.Equation(m, "degree", domain=v)
    degree[v] = gp.Sum(edge[v, j], x[v, j]) + gp.Sum(edge[i, v], x[i, v]) == 2 * visit[v]
    both_visited = gp.Equation(m, "both_visited", domain=[v, v], description="valid, strengthens the relaxation")
    both_visited[edge[i, j]] = x[i, j] <= visit[j]
    length = gp.Sum(edge[i, j], d[i, j] * x[i, j])
    max_length = gp.Equation(m, "max_length")
    max_length[...] = length <= MAX_DISTANCE

    c = gp.Set(m, "c", records=[f"cut{k}" for k in range(max_cuts)], description="subtour cuts")
    member = gp.Set(m, "member", domain=[c, v], description="cities of the subtour")
    witness = gp.Set(m, "witness", domain=[c, v], description="city of the subtour that is visited")
    active = gp.Set(m, "active", domain=c)
    subtour = gp.Equation(m, "subtour", domain=c)
    leaving = gp.Sum(edge[i, j].where[member[c, i] ^ member[c, j]], x[i, j])
    subtour[active[c]] = leaving >= 2 * gp.Sum(witness[c, v], visit[v])

    objective = gp.Sum(v, prize[v] * visit[v]) - length
    cuts = []
    while True:
        equations = [degree, both_visited, max_length, *([subtour] if cuts else [])]
        model = gp.Model(m, "prize_tour", equations=equations, problem="MIP", sense="max", objective=objective)
        options = gp.Options(relative_optimality_gap=0, absolute_optimality_gap=0.99, threads=4)
        model.solve(solver="cplex", options=options)
        assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
        level = x.toDense()
        used = [(a, b) for a in range(size) for b in range(a + 1, size) if level[a, b] > 0.5]
        subtours = [group for group in _tsp.components(size, used) if len(group) > 1 and 0 not in group]
        if not subtours:
            return {"objective": round(model.objective_value), "n_visited": round(visit.toDense().sum())}
        cuts += [(group, city) for group in subtours for city in group]
        member.setRecords([(f"cut{k}", city) for k, (group, _) in enumerate(cuts) for city in group])
        witness.setRecords([(f"cut{k}", city) for k, (_, city) in enumerate(cuts)])
        active.setRecords([f"cut{k}" for k in range(len(cuts))])


if __name__ == "__main__":
    print(solve())
