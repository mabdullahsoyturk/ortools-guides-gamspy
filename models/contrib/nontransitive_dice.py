"""Three dice of which each one beats the next more often than it loses (nontransitive_dice.py).

Upstream lists all solutions, which are too many to compare, or with the argument minimize_val = 1 minimizes the
largest number on the dice. This model is the minimization. ge[d, f, k] = 1 if face f of die d shows at least k.
"""

import gamspy as gp

DICE, FACES = 3, 6


def solve():
    m = gp.Container()
    k = gp.Set(m, "k", records=range(1, 2 * FACES + 1), description="numbers")
    d = gp.Set(m, "d", records=[f"d{n}" for n in range(DICE)], description="dice")
    f = gp.Set(m, "f", records=[f"f{n}" for n in range(FACES)], description="faces")
    g = gp.Alias(m, "g", f)
    ge = gp.Variable(m, "ge", type="binary", domain=[d, f, k])
    ge.fx[d, f, "1"] = 1
    win = gp.Variable(m, "win", type="binary", domain=[d, f, g], description="face f of die d beats face g of the next")
    lose = gp.Variable(m, "lose", type="binary", domain=[d, f, g], description="face f of die d loses against face g")
    largest = gp.Variable(m, "largest", description="largest number on the dice")
    following = d.lead(1, "circular")

    ordered = gp.Equation(m, "ordered", domain=[d, f, k])
    ordered[d, f, k].where[~k.last] = ge[d, f, k.lead(1)] <= ge[d, f, k]
    sorted_faces = gp.Equation(m, "sorted_faces", domain=[d, f, k])
    sorted_faces[d, f, k].where[~f.last] = ge[d, f, k] <= ge[d, f.lead(1), k]
    win_if = gp.Equation(m, "win_if", domain=[d, f, g, k], description="d shows at least k, the next die less than k")
    win_if[d, f, g, k] = win[d, f, g] >= ge[d, f, k] - ge[following, g, k]
    win_only_if = gp.Equation(m, "win_only_if", domain=[d, f, g, k])
    win_only_if[d, f, g, k] = ge[d, f, k.lead(1)] >= ge[following, g, k] + win[d, f, g] - 1
    lose_if = gp.Equation(m, "lose_if", domain=[d, f, g, k])
    lose_if[d, f, g, k] = lose[d, f, g] >= ge[following, g, k] - ge[d, f, k]
    lose_only_if = gp.Equation(m, "lose_only_if", domain=[d, f, g, k])
    lose_only_if[d, f, g, k] = ge[following, g, k.lead(1)] >= ge[d, f, k] + lose[d, f, g] - 1
    beats = gp.Equation(m, "beats", domain=d)
    beats[d] = gp.Sum([f, g], win[d, f, g] - lose[d, f, g]) >= 1
    define_largest = gp.Equation(m, "define_largest", domain=[d, f])
    define_largest[d, f] = largest >= gp.Sum(k, ge[d, f, k])
    model = gp.Model(m, "dice", equations=m.getEquations(), problem="MIP", sense="min", objective=largest)
    model.solve(solver="cplex", options=gp.Options(relative_optimality_gap=0, threads=4, time_limit=300))
    assert model.status == gp.ModelStatus.OptimalGlobal
    dice = ge.toDense().round().astype(int).sum(axis=2).tolist()
    for n in range(DICE):
        mine, other = dice[n], dice[(n + 1) % DICE]
        assert sum(a > b for a in mine for b in other) > sum(a < b for a in mine for b in other)
    return {"objective": model.objective_value, "dice": dice}


if __name__ == "__main__":
    print(solve())
