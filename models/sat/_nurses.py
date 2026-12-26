"""Assignment of nurses to daily shifts with an even distribution, shared by both nurse samples."""

import gamspy as gp


def build(num_nurses, num_days, num_shifts):
    m = gp.Container()
    n = gp.Set(m, "n", records=range(num_nurses), description="nurses")
    d = gp.Set(m, "d", records=range(num_days), description="days")
    s = gp.Set(m, "s", records=range(num_shifts), description="shifts")
    works = gp.Variable(m, "works", type="binary", domain=[n, d, s])

    covered = gp.Equation(m, "covered", domain=[d, s], description="each shift is assigned to exactly one nurse")
    covered[d, s] = gp.Sum(n, works[n, d, s]) == 1
    one_shift = gp.Equation(m, "one_shift", domain=[n, d], description="at most one shift per nurse and day")
    one_shift[n, d] = gp.Sum(s, works[n, d, s]) <= 1
    fewest, rest = divmod(num_shifts * num_days, num_nurses)
    at_least = gp.Equation(m, "at_least", domain=n)
    at_least[n] = gp.Sum([d, s], works[n, d, s]) >= fewest
    at_most = gp.Equation(m, "at_most", domain=n)
    at_most[n] = gp.Sum([d, s], works[n, d, s]) <= fewest + (1 if rest else 0)
    return m, n, d, s, works, [covered, one_shift, at_least, at_most]
