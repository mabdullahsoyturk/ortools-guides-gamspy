"""Model with x != y and x, y, z in 0..2 shared by the samples that demonstrate solver calls."""

import gamspy as gp


def build():
    m = gp.Container()
    i = gp.Set(m, "i", records=["x", "y", "z"], description="variables")
    v = gp.Set(m, "v", records=range(3), description="values")
    val = gp.Parameter(m, "val", domain=v, records=[(k, k) for k in range(3)])
    is_value = gp.Variable(m, "is_value", type="binary", domain=[i, v], description="variable i takes value v")
    one_value = gp.Equation(m, "one_value", domain=i)
    one_value[i] = gp.Sum(v, is_value[i, v]) == 1
    different = gp.Equation(m, "different", domain=v, description="x != y")
    different[v] = is_value["x", v] + is_value["y", v] <= 1
    return m, i, v, val, is_value, [one_value, different]
