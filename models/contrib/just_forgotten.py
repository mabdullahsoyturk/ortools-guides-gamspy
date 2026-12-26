"""Account number with the digits 0 to 9, four of them at the right place in each of four tries (just_forgotten.py)."""

import _a_pool
import gamspy as gp

TRIES = ["9462157830", "8604391257", "1640297853", "6824319075"]


def solve():
    m = gp.Container()
    j = gp.Set(m, "j", records=[f"j{k}" for k in range(10)], description="positions")
    d = gp.Set(m, "d", records=range(10), description="digits")
    r = gp.Set(m, "r", records=[f"r{k}" for k in range(len(TRIES))], description="tries")
    tried = gp.Set(m, "tried", domain=[r, j, d], description="digit d was at position j of try r")
    tried.setRecords([(f"r{a}", f"j{b}", digit) for a, number in enumerate(TRIES) for b, digit in enumerate(number)])
    x = gp.Variable(m, "x", type="binary", domain=[j, d], description="digit d is at position j")

    one_digit = gp.Equation(m, "one_digit", domain=j)
    one_digit[j] = gp.Sum(d, x[j, d]) == 1
    different = gp.Equation(m, "different", domain=d)
    different[d] = gp.Sum(j, x[j, d]) == 1
    four_correct = gp.Equation(m, "four_correct", domain=r)
    four_correct[r] = gp.Sum(tried[r, j, d], x[j, d]) == 4
    model = gp.Model(m, "account", equations=m.getEquations(), problem="MIP", sense="feasibility")
    numbers = []
    for (levels,) in _a_pool.enumerate_solutions(model, x):
        digit = _a_pool.chosen(levels)
        numbers.append("".join(str(digit[f"j{k}"]) for k in range(10)))
    return {"n_solutions": len(numbers), "numbers": numbers}


if __name__ == "__main__":
    print(solve())
