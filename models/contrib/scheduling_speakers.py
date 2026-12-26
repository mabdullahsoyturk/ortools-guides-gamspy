"""All ways to give six speakers one slot each in which they are available (scheduling_speakers.py)."""

import _c_pool
import gamspy as gp

AVAILABLE = [[3, 4, 5, 6], [3, 4], [2, 3, 4, 5], [2, 3, 4], [3, 4], [1, 2, 3, 4, 5, 6]]


def solve():
    m = gp.Container()
    s = gp.Set(m, "s", records=range(1, len(AVAILABLE) + 1), description="slots")
    p = gp.Set(m, "p", records=[f"speaker{k}" for k in range(len(AVAILABLE))], description="speakers")
    pairs = [(f"speaker{k}", slot) for k, slots in enumerate(AVAILABLE) for slot in slots]
    can = gp.Set(m, "can", domain=[p, s], records=pairs, description="speaker p is available in slot s")
    x = gp.Variable(m, "x", type="binary", domain=[p, s])
    one_slot = gp.Equation(m, "one_slot", domain=p)
    one_slot[p] = gp.Sum(can[p, s], x[p, s]) == 1
    one_speaker = gp.Equation(m, "one_speaker", domain=s)
    one_speaker[s] = gp.Sum(can[p, s], x[p, s]) == 1
    model = gp.Model(m, "speakers", equations=m.getEquations(), problem="MIP", sense="feasibility")
    solutions = [{name: int(slot) for name, slot in found} for (found,) in _c_pool.enumerate_solutions(model, x)]
    return {"solutions": sorted([found[f"speaker{k}"] for k in range(len(AVAILABLE))] for found in solutions)}


if __name__ == "__main__":
    print(solve())
