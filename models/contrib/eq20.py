"""Twenty linear equations in seven integers between 0 and 10 (eq20.py)."""

import _a_pool
import gamspy as gp

# Coefficients of the seven variables and right-hand side; all variables are moved to the left side.
EQUATIONS = [
    ([-76706, 98205, 23445, 67921, 24111, -48614, -41906], 821228),
    ([87059, -29101, -5513, -21219, 22128, 7276, 57308], 22167),
    ([-60113, 29475, 34421, -76870, 62646, 29278, -15212], 251591),
    ([49149, 52871, -7132, 56728, -33576, -49530, -62089], 146074),
    ([-10343, 87758, -11782, 19346, 70072, -36991, 44529], 740061),
    ([85176, -95332, -1268, 57898, 15883, 50547, 83287], 373854),
    ([-85698, 29958, 57308, 48789, -78219, 4657, 34539], 249912),
    ([-67456, 84750, -51553, 21239, 81675, -99395, -4254], 277271),
    ([94016, -82071, 35961, 66597, -30705, -44404, -38304], 25334),
    ([-60301, 31227, 93951, 73889, 81526, -72702, 68026], 1410723),
    ([-16835, 47385, 97715, -12640, 69028, 76212, -81102], 1244857),
    ([-43277, 43525, 92298, 58630, 92590, -9372, -60227], 1503588),
    ([-64919, 80460, 90840, -59624, -75542, 25145, -47935], 18465),
    ([-45086, 51830, -4578, 96120, 21231, 97919, 65651], 1198280),
    ([85268, 54180, -18810, -48219, 6013, 78169, -79785], 90614),
    ([8874, -58412, 73947, 17147, 62335, 16005, 8632], 752447),
    ([71202, -11119, 73017, -38875, -14413, -29234, 72370], 129768),
    ([1671, -34121, 10763, 80609, 42532, 93520, -33488], 915683),
    ([51637, 67761, 95951, 3834, -96722, 59190, 15280], 533909),
    ([-16105, 62397, -6704, 43340, 95100, -68610, 58301], 876370),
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
    model = gp.Model(m, "eq20", equations=[equal], problem="MIP", sense="feasibility")
    solutions = []
    for (levels,) in _a_pool.enumerate_solutions(model, x):
        solutions.append([round(levels.get((f"i{k}",), 0)) for k in range(7)])
    return {"n_solutions": len(solutions), "solutions": solutions}


if __name__ == "__main__":
    print(solve())
