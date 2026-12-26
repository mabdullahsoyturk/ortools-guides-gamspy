"""All solutions of x != y with x, y, z in 0..2 (search_for_all_solutions_sample_sat.py).

The same model is used by simple_sat_program.py, solve_with_time_limit_sample_sat.py and
constraint_solver/samples/simple_cp_program.py. Solutions are returned as [x, y, z].
"""

import _not_equal
import _pool
import gamspy as gp


def solve():
    m, i, v, val, is_value, equations = _not_equal.build()
    level = gp.Variable(m, "level", type="positive", domain=i)
    define_level = gp.Equation(m, "define_level", domain=i)
    define_level[i] = level[i] == gp.Sum(v, val[v] * is_value[i, v])
    model = gp.Model(m, "all_solutions", equations=[*equations, define_level], problem="MIP", sense="feasibility")
    solutions = [[s.get(name, 0.0) for name in "xyz"] for (s,) in _pool.enumerate_solutions(model, level)]
    return {"n_solutions": len(solutions), "solutions": sorted(solutions)}


if __name__ == "__main__":
    print(solve())
