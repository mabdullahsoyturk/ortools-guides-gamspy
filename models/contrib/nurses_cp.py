"""Count the weekly schedules of four nurses on three shifts (nurses_cp.py).

Every day one nurse is off (shift 0). A nurse works five or six days, shifts 1 to 3 are each served by at most two
nurses in the week, and whoever has shift 2 or 3 also has it the day before or after (the week is a circle). All rules
treat the nurses alike and they have different shifts on the first day, so the model fixes nurse k to shift k on that
day and every solution stands for 4! = 24 schedules.
"""

from math import factorial

import _c_pool
import gamspy as gp

NURSES, SHIFTS, DAYS = 4, 4, 7


def solve():
    m = gp.Container()
    d = gp.Set(m, "d", records=[f"day{k}" for k in range(DAYS)], description="days")
    n = gp.Set(m, "n", records=[f"nurse{k}" for k in range(NURSES)], description="nurses")
    s = gp.Set(m, "s", records=[f"shift{k}" for k in range(SHIFTS)], description="shifts; shift0 is a day off")
    on = gp.Set(m, "on", domain=s, records=["shift1", "shift2", "shift3"])
    block = gp.Set(m, "block", domain=s, records=["shift2", "shift3"], description="shifts that come in blocks")
    x = gp.Variable(m, "x", type="binary", domain=[n, d, s], description="nurse n has shift s on day d")
    works = gp.Variable(m, "works", type="binary", domain=[n, s], description="nurse n has shift s in the week")
    x.fx[n, "day0", s] = gp.Number(1).where[gp.Ord(n) == gp.Ord(s)]

    one_shift = gp.Equation(m, "one_shift", domain=[n, d])
    one_shift[n, d] = gp.Sum(s, x[n, d, s]) == 1
    one_nurse = gp.Equation(m, "one_nurse", domain=[d, s])
    one_nurse[d, s] = gp.Sum(n, x[n, d, s]) == 1
    workdays = gp.Sum(gp.Domain(on[s], d), x[n, d, s])
    least = gp.Equation(m, "least", domain=n)
    least[n] = workdays >= 5
    most = gp.Equation(m, "most", domain=n)
    most[n] = workdays <= 6
    has_shift = gp.Equation(m, "has_shift", domain=[n, d, s])
    has_shift[n, d, s] = x[n, d, s] <= works[n, s]
    never = gp.Equation(m, "never", domain=[n, s])
    never[n, s] = works[n, s] <= gp.Sum(d, x[n, d, s])
    two_nurses = gp.Equation(m, "two_nurses", domain=s)
    two_nurses[on[s]] = gp.Sum(n, works[n, s]) <= 2
    blocks = gp.Equation(m, "blocks", domain=[n, d, s])
    blocks[n, d, block[s]] = x[n, d, s] <= x[n, d.lag(1, "circular"), s] + x[n, d.lead(1, "circular"), s]
    model = gp.Model(m, "nurses", equations=m.getEquations(), problem="MIP", sense="feasibility")
    return {"n_solutions": len(_c_pool.enumerate_solutions(model, x)) * factorial(NURSES)}


if __name__ == "__main__":
    print(solve())
