"""All variables that are not zero take different values (all_different_except_zero_sample_sat.py)."""

import gamspy as gp


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=range(5), description="variables")
    v = gp.Set(m, "v", records=range(11), description="values")
    val = gp.Parameter(m, "val", domain=v, records=[(k, k) for k in range(11)])
    is_value = gp.Variable(m, "is_value", type="binary", domain=[i, v], description="variable i takes value v")

    one_value = gp.Equation(m, "one_value", domain=i)
    one_value[i] = gp.Sum(v, is_value[i, v]) == 1
    different = gp.Equation(m, "different", domain=v, description="a value other than 0 is used at most once")
    different[v].where[val[v] != 0] = gp.Sum(i, is_value[i, v]) <= 1
    is_value.fx["0", "0"] = 1
    is_value.fx["1", "0"] = 1

    model = gp.Model(
        m,
        "except_zero",
        equations=[one_value, different],
        problem="MIP",
        sense="max",
        objective=gp.Sum([i, v], val[v] * is_value[i, v]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
