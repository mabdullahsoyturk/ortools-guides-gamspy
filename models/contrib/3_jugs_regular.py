"""Shortest sequence of pours for the 8, 5 and 3 litre jugs, written as an automaton (3_jugs_regular.py).

The regular constraint becomes a unit flow through a network with one layer of states per step. As upstream, the
number of steps is increased until the accepting state can be reached; all sequences of that length are enumerated.
"""

import _a_pool
import gamspy as gp

NODES = [
    "8,0,0", "5,0,3", "5,3,0", "2,3,3", "2,5,1", "7,0,1", "7,1,0", "4,1,3", "3,5,0", "3,2,3", "6,2,0", "6,0,2", "1,5,2",
    "1,4,3", "4,4,0",
]  # fmt: skip
SUCCESSORS = [[2, 9], [3], [4, 9], [5], [6, 9], [7], [8, 9], [15], [10], [11], [2, 12], [2, 13], [14], [2, 15]]
START, ACCEPTING, MAX_STEPS = 1, 15, 14


def sequences(steps):
    m = gp.Container()
    t = gp.Set(m, "t", records=[f"t{k}" for k in range(steps + 1)], description="points in time")
    q = gp.Set(m, "q", records=range(1, len(NODES) + 1), description="states")
    r = gp.Alias(m, "r", q)
    transition = gp.Set(m, "transition", domain=[q, r])
    transition.setRecords([(k + 1, state) for k, states in enumerate(SUCCESSORS) for state in states])
    a = gp.Variable(m, "a", type="binary", domain=[t, q], description="state of the automaton at time t")
    y = gp.Variable(m, "y", type="binary", domain=[t, q, r], description="transition from time t to t+1")
    a.fx["t0", q] = q.val == START
    a.fx[f"t{steps}", q] = q.val == ACCEPTING

    leave = gp.Equation(m, "leave", domain=[t, q])
    leave[t, q].where[~t.last] = gp.Sum(transition[q, r], y[t, q, r]) == a[t, q]
    enter = gp.Equation(m, "enter", domain=[t, r])
    enter[t, r].where[~t.last] = gp.Sum(transition[q, r], y[t, q, r]) == a[t.lead(1), r]
    model = gp.Model(m, "automaton", equations=[leave, enter], problem="MIP", sense="feasibility")
    found = []
    for (levels,) in _a_pool.enumerate_solutions(model, a):
        state = _a_pool.chosen(levels)
        found.append([state[f"t{k}"] for k in range(steps + 1)])
    return found


def solve():
    for steps in range(1, MAX_STEPS + 1):
        found = sequences(steps)
        if found:
            break
    return {
        "length": len(found[0]),
        "n_solutions": len(found),
        "states": found[0],
        "path": [NODES[state - 1] for state in found[0]],
    }


if __name__ == "__main__":
    print(solve())
