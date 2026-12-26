"""Cut 111 coloured orders from steel slabs with the least loss (steel.py, steel_lns.py).

A slab holds orders of at most two colours; its loss is the smallest capacity that holds the load, minus the load.
Upstream assigns orders to 111 numbered slabs with a packing constraint and searches with a time limit, once with a
dedicated branching rule and once with large neighbourhood search. The slabs are identical and most colours have only
one or two orders, so this model selects slabs from the list of all possible fillings (set partitioning). Orders of the
same weight and colour are counted, not distinguished. Like upstream, a load is at most one unit below the largest
capacity.
"""

from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path

import gamspy as gp

DATA = Path(__file__).resolve().parents[2] / "data" / "contrib" / "steel.txt"


def read_data(path):
    lines = [[int(v) for v in line.split()] for line in path.read_text().splitlines()]
    n_orders = lines[2][0]
    return lines[0][1:], [tuple(row) for row in lines[3 : 3 + n_orders]]


def fillings(kinds, max_load):
    """All ways to fill a slab with orders of one or two colours, as {(weight, colour): number}."""
    by_color = defaultdict(list)
    for kind in kinds:
        by_color[kind[1]].append(kind)
    single = {}
    for color, members in by_color.items():
        counts = product(*(range(kinds[kind] + 1) for kind in members))
        options = [{kind: n for kind, n in zip(members, row) if n} for row in counts]
        single[color] = [(load, held) for held in options if held and (load := weight_of(held)) <= max_load]
    yield from (held for options in single.values() for _, held in options)
    for first, second in combinations(single.values(), 2):
        yield from (a | b for (v, a), (w, b) in product(first, second) if v + w <= max_load)


def weight_of(held):
    return sum(weight * n for (weight, _), n in held.items())


def solve():
    capacities, orders = read_data(DATA)
    kinds = Counter(orders)
    slabs = [(f"filling{k}", held) for k, held in enumerate(fillings(kinds, max(capacities) - 1))]
    losses = [(name, min(c for c in capacities if c >= weight_of(held)) - weight_of(held)) for name, held in slabs]

    m = gp.Container()
    f = gp.Set(m, "f", records=[name for name, _ in slabs], description="possible fillings of a slab")
    o = gp.Set(m, "o", records=[f"w{w}_c{c}" for w, c in kinds], description="kinds of orders")
    loss = gp.Parameter(m, "loss", domain=f, records=losses)
    number = gp.Parameter(m, "number", domain=o, records=[(f"w{w}_c{c}", n) for (w, c), n in kinds.items()])
    contents = [(name, f"w{w}_c{c}", n) for name, held in slabs for (w, c), n in held.items()]
    holds = gp.Parameter(m, "holds", domain=[f, o], records=contents)
    x = gp.Variable(m, "x", type="integer", domain=f, description="slabs with filling f")
    all_orders = gp.Equation(m, "all_orders", domain=o)
    all_orders[o] = gp.Sum(f.where[holds[f, o]], holds[f, o] * x[f]) == number[o]
    enough_slabs = gp.Equation(m, "enough_slabs")
    enough_slabs[...] = gp.Sum(f, x[f]) <= len(orders)
    total = gp.Sum(f, loss[f] * x[f])
    model = gp.Model(m, "steel", equations=[all_orders, enough_slabs], problem="MIP", sense="min", objective=total)
    model.solve(solver="cplex", options=gp.Options(relative_optimality_gap=0, absolute_optimality_gap=0.99, threads=4))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"objective": round(model.objective_value), "n_fillings": len(slabs)}


if __name__ == "__main__":
    print(solve())
