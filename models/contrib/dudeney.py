"""Numbers with up to six digits that are the cube of the sum of their digits (dudeney.py)."""

import _a_pool
import gamspy as gp

N = 6


def solve():
    m = gp.Container()
    s = gp.Set(m, "s", records=range(1, 9 * N + 1), description="possible sums of the digits")
    i = gp.Set(m, "i", records=[f"i{k}" for k in range(N)], description="places, starting with the ones")
    x = gp.Variable(m, "x", type="integer", domain=i, description="digits")
    x.up[i] = 9
    is_sum = gp.Variable(m, "is_sum", type="binary", domain=s)
    is_sum.fx["1"] = 0  # the number is at least 3

    one_sum = gp.Equation(m, "one_sum")
    one_sum[...] = gp.Sum(s, is_sum[s]) == 1
    digit_sum = gp.Equation(m, "digit_sum")
    digit_sum[...] = gp.Sum(i, x[i]) == gp.Sum(s, s.val * is_sum[s])
    cube = gp.Equation(m, "cube")
    cube[...] = gp.Sum(i, 10 ** (gp.Ord(i) - 1) * x[i]) == gp.Sum(s, gp.math.power(s.val, 3) * is_sum[s])
    model = gp.Model(m, "dudeney", equations=[one_sum, digit_sum, cube], problem="MIP", sense="feasibility")
    sums = [int(v) for (levels,) in _a_pool.enumerate_solutions(model, is_sum) for (v,) in levels]
    return {"numbers": sorted(v**3 for v in sums)}


if __name__ == "__main__":
    print(solve())
