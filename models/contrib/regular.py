"""All 0/1 sequences of length 10 with blocks of 3, 2 and 1 ones (regular.py, regular_table.py, regular_table2.py).

The upstream scripts differ in the encoding of the regular constraint (element, table and transition constraint). Here
it is a unit flow through the layered graph of the automaton.
"""

import _b_automaton
import _b_solutions
import gamspy as gp

LENGTH = 10
PATTERN = [3, 2, 1]


def solve():
    m = gp.Container()
    _, _, one, equations = _b_automaton.build(m, {"l1": _b_automaton.blocks(PATTERN)}, {"l1": LENGTH})
    model = gp.Model(m, "regular", equations=equations, problem="MIP", sense="feasibility")
    words = [picture[0] for picture in _b_solutions.pictures(model, one, 1, LENGTH)]
    return {"n_solutions": len(words), "words": words}


if __name__ == "__main__":
    print(solve())
