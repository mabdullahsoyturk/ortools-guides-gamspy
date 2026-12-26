"""Minimize the prediction of a small gradient-boosted tree ensemble (tree_ensemble_optimization_sat.py).

One binary per feature value and one per leaf. A leaf is only possible if every split on its path is satisfied.
"""

import gamspy as gp

VALUES = {"a": [10, 20, 30], "b": [1, 2, 3, 4], "c": [0, 1, 2]}
TREES = [  # split: (feature, threshold, subtree if below, subtree otherwise)
    ("a", 25, ("b", 2.5, -4.5, 2.0), ("b", 3.5, -1.0, -3.0)),
    ("c", 1.5, ("a", 15, -3.0, 1.0), ("a", 25, -2.0, -1.5)),
]


def leaves(node, path=()):
    """Yield (value, path); a path is a list of (feature, threshold, below)."""
    if not isinstance(node, tuple):
        yield node, path
        return
    feature, threshold, below, otherwise = node
    yield from leaves(below, (*path, (feature, threshold, True)))
    yield from leaves(otherwise, (*path, (feature, threshold, False)))


def solve():
    all_leaves = [(f"tree{n}", value, path) for n, tree in enumerate(TREES) for value, path in leaves(tree)]
    options = [(f, v) for f, values in VALUES.items() for v in values]
    allowed = [
        (k, f"split{q}", f, v)
        for k, (_, _, path) in enumerate(all_leaves)
        for q, (feature, threshold, below) in enumerate(path)
        for f, v in options
        if f == feature and (v < threshold) == below
    ]
    m = gp.Container()
    leaf = gp.Set(m, "leaf", records=range(len(all_leaves)), description="leaves of all trees")
    tree = gp.Set(m, "tree", records=[f"tree{n}" for n in range(len(TREES))])
    q = gp.Set(m, "q", records=["split0", "split1"], description="splits on the path to a leaf")
    f = gp.Set(m, "f", records=list(VALUES), description="features")
    v = gp.Set(m, "v", domain=None, records=sorted({value for _, value in options}), description="values")
    candidate = gp.Set(m, "candidate", domain=[f, v], records=options)
    part = gp.Set(m, "part", domain=[leaf, tree], records=[(k, name) for k, (name, _, _) in enumerate(all_leaves)])
    ok = gp.Set(m, "ok", domain=[leaf, q, f, v], records=allowed, description="value satisfies a split of the leaf")
    score = gp.Parameter(m, "score", domain=leaf, records=[(k, value) for k, (_, value, _) in enumerate(all_leaves)])
    z = gp.Variable(m, "z", type="binary", domain=[f, v], description="feature f has value v")
    y = gp.Variable(m, "y", type="binary", domain=leaf, description="leaf that is reached")

    one_value = gp.Equation(m, "one_value", domain=f)
    one_value[f] = gp.Sum(candidate[f, v], z[f, v]) == 1
    one_leaf = gp.Equation(m, "one_leaf", domain=tree)
    one_leaf[tree] = gp.Sum(part[leaf, tree], y[leaf]) == 1
    split = gp.Equation(m, "split", domain=[leaf, q])
    split[leaf, q] = y[leaf] <= gp.Sum(ok[leaf, q, f, v], z[f, v])
    model = gp.Model(
        m,
        "ensemble",
        equations=[one_value, one_leaf, split],
        problem="MIP",
        sense="min",
        objective=gp.Sum(leaf, score[leaf] * y[leaf]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
