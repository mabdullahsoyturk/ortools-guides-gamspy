"""All circuits through five nodes (circuit.py).

The circuit constraint is decomposed as upstream: x is a permutation of the nodes, z[k] = x[z[k-1]] is the orbit of
node 0, all z differ and only the last one is node 0.
"""

import _b_solutions
import gamspy as gp

N = 5


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=[f"n{k}" for k in range(1, N + 1)], description="nodes")
    v = gp.Set(m, "v", records=range(N), description="successor")
    t = gp.Set(m, "t", records=[f"t{k}" for k in range(1, N + 1)], description="steps of the orbit")
    same = gp.Set(m, "same", domain=[i, v], records=[(f"n{k + 1}", k) for k in range(N)])
    x = gp.Variable(m, "x", type="binary", domain=[i, v], description="node v follows node i")
    z = gp.Variable(m, "z", type="binary", domain=[t, v], description="node v is reached in step t")

    one_successor = gp.Equation(m, "one_successor", domain=i)
    one_successor[i] = gp.Sum(v, x[i, v]) == 1
    one_predecessor = gp.Equation(m, "one_predecessor", domain=v)
    one_predecessor[v] = gp.Sum(i, x[i, v]) == 1
    one_node = gp.Equation(m, "one_node", domain=t)
    one_node[t] = gp.Sum(v, z[t, v]) == 1
    one_step = gp.Equation(m, "one_step", domain=v)
    one_step[v] = gp.Sum(t, z[t, v]) == 1
    first = gp.Equation(m, "first", domain=v)
    first[v] = z["t1", v] == x["n1", v]
    w = gp.Alias(m, "w", v)
    follow = gp.Equation(m, "follow", domain=[t, i, v, w], description="z[t] = x[z[t-1]]")
    follow[t, i, w, v].where[same[i, w] & (gp.Ord(t) > 1)] = z[t, v] >= z[t.lag(1), w] + x[i, v] - 1
    z.fx[f"t{N}", "0"] = 1

    equations = [one_successor, one_predecessor, one_node, one_step, first, follow]
    model = gp.Model(m, "circuit", equations=equations, problem="MIP", sense="feasibility")
    solutions = _b_solutions.vectors(model, x, N)
    return {"n_solutions": len(solutions), "successors": solutions}


if __name__ == "__main__":
    print(solve())
