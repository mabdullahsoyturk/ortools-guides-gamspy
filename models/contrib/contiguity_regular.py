"""All 0/1 sequences of length 7 whose ones are contiguous (contiguity_regular.py).

The regular constraint is a unit flow through the layered graph of the automaton. The third state of the automaton is
reached with a zero behind the ones and allows only zeros.
"""

import _b_automaton
import _b_solutions
import gamspy as gp

LENGTH = 7
TRANSITIONS = [(1, 0, 1), (1, 1, 2), (2, 0, 3), (2, 1, 2), (3, 0, 3)]
ACCEPTING = [1, 2, 3]


def solve():
    m = gp.Container()
    _, _, one, equations = _b_automaton.build(m, {"l1": (TRANSITIONS, 1, ACCEPTING)}, {"l1": LENGTH})
    model = gp.Model(m, "contiguity", equations=equations, problem="MIP", sense="feasibility")
    words = [picture[0] for picture in _b_solutions.pictures(model, one, 1, LENGTH)]
    return {"n_solutions": len(words), "words": words}


if __name__ == "__main__":
    print(solve())
