"""Bin packing with identical bins (bin_packing_mb.py, bin_packing_mip.py, bin_packing_sat.py).

`bin_packing_mip.py` offers one bin per item (11), the other two offer 7 bins. The 7 bins are used here;
the optimum needs 4.
"""

import gamspy as gp

WEIGHTS = {
    "i1": 48,
    "i2": 30,
    "i3": 19,
    "i4": 36,
    "i5": 36,
    "i6": 27,
    "i7": 42,
    "i8": 42,
    "i9": 36,
    "i10": 24,
    "i11": 30,
}
CAPACITY = 100


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=list(WEIGHTS), description="items")
    b = gp.Set(m, "b", records=[f"b{n}" for n in range(1, 8)], description="bins")
    weight = gp.Parameter(m, "weight", domain=i, records=list(WEIGHTS.items()))

    x = gp.Variable(m, "x", type="binary", domain=[i, b], description="item i is packed in bin b")
    y = gp.Variable(m, "y", type="binary", domain=b, description="bin b is used")
    packed_once = gp.Equation(m, "packed_once", domain=i)
    packed_once[i] = gp.Sum(b, x[i, b]) == 1
    capacity = gp.Equation(m, "capacity", domain=b)
    capacity[b] = gp.Sum(i, weight[i] * x[i, b]) <= CAPACITY * y[b]

    model = gp.Model(
        m, "packing", equations=[packed_once, capacity], problem="MIP", sense="min", objective=gp.Sum(b, y[b])
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    bins = {}
    for (item, name), level in x.toDict().items():
        if level > 0.5:
            bins.setdefault(name, []).append(item)
    return {"objective": model.objective_value, "bins": bins}


if __name__ == "__main__":
    print(solve())
