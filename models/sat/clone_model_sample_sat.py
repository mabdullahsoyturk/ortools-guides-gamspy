"""Maximize x + 2 y + 3 z with x != y, then add x + y <= 1 to a copy of the model (clone_model_sample_sat.py).

The first model is also the one of solution_hinting_sample_sat.py and
solve_and_print_intermediate_solutions_sample_sat.py.
"""

import _not_equal
import gamspy as gp


def solve():
    m, i, v, val, is_value, equations = _not_equal.build()
    weight = gp.Parameter(m, "weight", domain=i, records=[("x", 1), ("y", 2), ("z", 3)])
    at_most_one = gp.Equation(m, "at_most_one", description="x + y <= 1")
    at_most_one[...] = gp.Sum(v, val[v] * (is_value["x", v] + is_value["y", v])) <= 1

    def optimize(name, constraints):
        objective = gp.Sum([i, v], weight[i] * val[v] * is_value[i, v])
        model = gp.Model(m, name, equations=constraints, problem="MIP", sense="max", objective=objective)
        model.solve(options=gp.Options(relative_optimality_gap=0))
        assert model.status == gp.ModelStatus.OptimalGlobal
        return model.objective_value

    return {
        "objective": optimize("original", equations),
        "clone_objective": optimize("clone", [*equations, at_most_one]),
    }


if __name__ == "__main__":
    print(solve())
