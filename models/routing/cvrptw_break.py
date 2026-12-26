"""Capacitated vehicle routing with time windows and a short break per vehicle (cvrptw_break.py).

A break of 2 minutes starts between minute 15 and 100. The travelled distance is minimized.
"""

import _data
from _routing import BreakRouting

DEMANDS = [0, 1, 1, 2, 4, 2, 4, 8, 8, 1, 2, 1, 2, 4, 4, 8, 8]
EARLIEST = [0, 75, 75, 60, 45, 0, 50, 0, 10, 0, 75, 85, 5, 15, 10, 45, 30]
LATEST = [0, 85, 85, 70, 55, 8, 60, 10, 20, 10, 85, 95, 15, 25, 20, 55, 40]
SERVICE = [5 * d for d in DEMANDS]
SPEED = 83  # metres per minute
HORIZON = 120
FIRST_BREAK, LAST_BREAK, LENGTH = 15, 100, 2


def solve():
    amount = [
        [SERVICE[a] + int(d / SPEED) if a != b else 0 for b, d in enumerate(row)]
        for a, row in enumerate(_data.DISTANCE)
    ]
    r = BreakRouting(_data.DISTANCE, vehicles=4)
    r.load("load", r.vector("demand", DEMANDS), capacity=15)
    time, service = r.matrix("time", amount), r.vector("service", SERVICE)
    earliest, latest = r.vector("earliest", EARLIEST), r.vector("latest", LATEST)
    r.drive(time, service, LENGTH)
    c, i, j, arc, x = r.c, r.i, r.j, r.arc, r.x

    opens = r.equation("opens", [r.n, r.n])
    opens[arc[i, j]] = r.t[i, j] >= earliest[i] * x[i, j]
    closes = r.equation("closes", [r.n, r.n])
    closes[arc[i, j]] = r.t[i, j] <= latest[i] * x[i, j]

    before = r.equation("before", [r.n, r.n])
    before[arc[i, j]] = r.t[i, j] + service[i] * x[i, j] <= LAST_BREAK * x[i, j] + HORIZON * r.paused[i, j]
    after = r.equation("after", [r.n, r.n])
    after[arc[i, j]] = r.t[i, j] + time[i, j] * x[i, j] + r.wait[i, j] >= (FIRST_BREAK + LENGTH) * r.pause[i, j]
    at_depot = r.equation("at_depot", r.n)
    taken = r.paused[c, r.sink] + r.pause[c, r.sink]
    at_depot[c] = r.end_time(time, c) <= LAST_BREAK * (x[c, r.sink] - taken) + HORIZON * taken
    return {"objective": r.minimize(r.travel_cost), "routes": r.routes()}


if __name__ == "__main__":
    print(solve())
