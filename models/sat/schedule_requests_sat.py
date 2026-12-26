"""Weekly nurse schedule that fulfils as many shift requests as possible (schedule_requests_sat.py)."""

import _nurses
import gamspy as gp

REQUESTS = [  # nurse, day, shift
    *((0, 0, 2), (0, 4, 2), (0, 5, 1), (0, 6, 2)),
    *((1, 2, 1), (1, 3, 1), (1, 4, 0), (1, 6, 2)),
    *((2, 0, 1), (2, 1, 1), (2, 3, 0), (2, 5, 1)),
    *((3, 0, 2), (3, 2, 0), (3, 3, 1), (3, 5, 0)),
    *((4, 1, 2), (4, 2, 1), (4, 4, 0), (4, 5, 1)),
]


def solve():
    m, n, d, s, works, equations = _nurses.build(num_nurses=5, num_days=7, num_shifts=3)
    request = gp.Set(m, "request", domain=[n, d, s], records=REQUESTS)
    model = gp.Model(
        m,
        "requests",
        equations=equations,
        problem="MIP",
        sense="max",
        objective=gp.Sum(request[n, d, s], works[n, d, s]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
