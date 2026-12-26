"""Nine-digit number whose first k digits are divisible by k (divisible_by_9_through_1.py).

The place values 10^n are replaced by their remainders modulo k. This is equivalent and keeps the numbers small.
"""

import _a_pool
import gamspy as gp

BASE = 10


def solve():
    m = gp.Container()
    d = gp.Set(m, "d", records=range(1, BASE), description="digits, positions and divisors")
    j = gp.Alias(m, "j", d)
    k = gp.Alias(m, "k", d)
    rest = gp.Parameter(m, "rest", domain=[k, j], description="remainder of the place value of position j modulo k")
    rest.setRecords([(a, b, pow(BASE, a - b, a)) for a in range(1, BASE) for b in range(1, a + 1)])
    x = gp.Variable(m, "x", type="binary", domain=[j, d], description="position j has digit d")
    quotient = gp.Variable(m, "quotient", type="integer", domain=k)
    quotient.up[k] = BASE**2

    one_digit = gp.Equation(m, "one_digit", domain=j)
    one_digit[j] = gp.Sum(d, x[j, d]) == 1
    different = gp.Equation(m, "different", domain=d)
    different[d] = gp.Sum(j, x[j, d]) == 1
    divisible = gp.Equation(m, "divisible", domain=k)
    divisible[k] = gp.Sum([j, d], rest[k, j] * d.val * x[j, d]) == k.val * quotient[k]
    model = gp.Model(m, "nine_digits", equations=m.getEquations(), problem="MIP", sense="feasibility")
    # CPLEX 22.2.0.1 can return fractional quotients here and still report an optimal solution. One thread without
    # presolve avoids it for this model, but that is no general cure, so the digits are checked below.
    numbers = []
    for (levels,) in _a_pool.enumerate_solutions(model, x, presolve=False):
        digit = _a_pool.chosen(levels)
        number = "".join(str(digit[str(p)]) for p in range(1, BASE))
        assert all(int(number[:p]) % p == 0 for p in range(1, BASE)), number
        numbers.append(int(number))
    return {"n_solutions": len(numbers), "numbers": sorted(numbers)}


if __name__ == "__main__":
    print(solve())
