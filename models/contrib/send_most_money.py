"""Largest MONEY with SEND + MOST = MONEY, and all solutions with that value (send_most_money.py)."""

import _a_pool
import gamspy as gp

LETTERS = "SENDMOTY"


def solve():
    m = gp.Container()
    a = gp.Set(m, "a", records=list(LETTERS), description="letters")
    d = gp.Set(m, "d", records=range(10), description="digits")
    word = gp.Set(m, "word", records=["SEND", "MOST", "MONEY"])
    place = gp.Parameter(m, "place", domain=[word, a], description="place value of the letter in the word")
    place.setRecords([(w, c, 10 ** (len(w) - 1 - k)) for w in ("SEND", "MOST", "MONEY") for k, c in enumerate(w)])
    x = gp.Variable(m, "x", type="binary", domain=[a, d], description="letter a stands for digit d")
    x.fx["S", "0"] = 0
    x.fx["M", "0"] = 0

    def value(name):
        return gp.Sum([a, d], place[name, a] * d.val * x[a, d])

    one_digit = gp.Equation(m, "one_digit", domain=a)
    one_digit[a] = gp.Sum(d, x[a, d]) == 1
    different = gp.Equation(m, "different", domain=d)
    different[d] = gp.Sum(a, x[a, d]) <= 1
    addition = gp.Equation(m, "addition")
    addition[...] = value("SEND") + value("MOST") == value("MONEY")
    equations = [one_digit, different, addition]
    best = gp.Model(m, "best", equations=equations, problem="MIP", sense="max", objective=value("MONEY"))
    best.solve(solver="cplex", options=gp.Options(relative_optimality_gap=0), solver_options={"epint": 0})
    assert best.status == gp.ModelStatus.OptimalGlobal
    money = round(best.objective_value)

    fixed = gp.Equation(m, "fixed")
    fixed[...] = value("MONEY") == money
    every = gp.Model(m, "every", equations=[*equations, fixed], problem="MIP", sense="feasibility")
    solutions = []
    for (levels,) in _a_pool.enumerate_solutions(every, x):
        digit = _a_pool.chosen(levels)
        solutions.append([digit[c] for c in LETTERS])
    return {"objective": money, "n_solutions": len(solutions), "solutions": sorted(solutions)}


if __name__ == "__main__":
    print(solve())
