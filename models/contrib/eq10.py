"""Ten linear equations in seven integers between 0 and 10 (eq10.py)."""

import _a_pool
import gamspy as gp

# Coefficients of the seven variables and right-hand side; all variables are moved to the left side.
EQUATIONS = [
    ([98527, 34588, 5872, -30704, 59422, -29649, 65159], 1547604),
    ([-93989, 98957, 83634, 69966, 62038, 37164, 85413], 1823553),
    ([10949, 77761, -80197, -61944, 67052, -92964, -44550], -900032),
    ([73947, -96253, 84391, -44247, 81310, -70582, -33054], 1164380),
    ([-60152, -21103, 13057, 42253, 77527, -97932, 96552], 1185471),
    ([66920, -64234, -65337, 55679, -45581, -67707, -98038], -1394152),
    ([68550, 27886, 31716, 73597, -88963, -76391, 38835], 279091),
    ([-48224, 76132, 71860, 22770, 68211, 78587, -82817], 480923),
    ([-71583, 94198, 87234, 37498, -25728, -25495, -70023], -519878),
    ([78693, -94129, -43188, -82528, 38592, 38478, -69025], -361921),
]


def solve():
    m = gp.Container()
    e = gp.Set(m, "e", records=[f"e{k}" for k in range(len(EQUATIONS))], description="equations")
    i = gp.Set(m, "i", records=[f"i{k}" for k in range(7)], description="variables")
    a = gp.Parameter(m, "a", domain=[e, i])
    a.setRecords([(f"e{r}", f"i{k}", value) for r, (row, _) in enumerate(EQUATIONS) for k, value in enumerate(row)])
    b = gp.Parameter(m, "b", domain=e, records=[(f"e{r}", rhs) for r, (_, rhs) in enumerate(EQUATIONS)])
    x = gp.Variable(m, "x", type="integer", domain=i)
    x.up[i] = 10

    equal = gp.Equation(m, "equal", domain=e)
    equal[e] = gp.Sum(i, a[e, i] * x[i]) == b[e]
    model = gp.Model(m, "eq10", equations=[equal], problem="MIP", sense="feasibility")
    solutions = []
    for (levels,) in _a_pool.enumerate_solutions(model, x):
        solutions.append([round(levels.get((f"i{k}",), 0)) for k in range(7)])
    return {"n_solutions": len(solutions), "solutions": solutions}


if __name__ == "__main__":
    print(solve())
