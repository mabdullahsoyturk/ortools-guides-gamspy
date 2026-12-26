"""Match first names, last names, jobs and golf scores of four men (a_round_of_golf.py).

The score of the holder of a last name or a job is linked to the score of the man with big-M constraints.
"""

import _a_pool
import gamspy as gp

MEN = ["Jack", "Bill", "Paul", "Frank"]
NAMES = ["Green", "Clubb", "Sands", "Carter"]
JOBS = ["cook", "maintenance_man", "clerk", "caddy"]
LOW, HIGH = 70, 85


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=MEN, description="first names")
    r = gp.Set(m, "r", records=NAMES + JOBS, description="roles: last names and jobs")
    kind = gp.Set(m, "kind", records=["last_name", "job"])
    of_kind = gp.Set(m, "of_kind", domain=[kind, r])
    of_kind.setRecords([("last_name", k) for k in NAMES] + [("job", k) for k in JOBS])
    v = gp.Set(m, "v", records=range(LOW, HIGH + 1), description="scores")
    x = gp.Variable(m, "x", type="binary", domain=[r, i], description="role r belongs to man i")
    has_score = gp.Variable(m, "has_score", type="binary", domain=[i, v])
    role_score = gp.Variable(m, "role_score", domain=r, description="score of the man with role r")
    role_score.lo[r] = LOW
    role_score.up[r] = HIGH
    order = gp.Variable(m, "order", type="binary", description="0: Sands+4=Frank, caddy=Sands+7; 1: the reverse")

    one_man = gp.Equation(m, "one_man", domain=r)
    one_man[r] = gp.Sum(i, x[r, i]) == 1
    one_role = gp.Equation(m, "one_role", domain=[kind, i])
    one_role[kind, i] = gp.Sum(of_kind[kind, r], x[r, i]) == 1
    one_score = gp.Equation(m, "one_score", domain=i)
    one_score[i] = gp.Sum(v, has_score[i, v]) == 1
    different = gp.Equation(m, "different", domain=v)
    different[v] = gp.Sum(i, has_score[i, v]) <= 1

    def score(man):
        return gp.Sum(v, v.val * has_score[man, v])

    link_up = gp.Equation(m, "link_up", domain=[r, i])
    link_up[r, i] = role_score[r] - score(i) <= (HIGH - LOW) * (1 - x[r, i])
    link_down = gp.Equation(m, "link_down", domain=[r, i])
    link_down[r, i] = score(i) - role_score[r] <= (HIGH - LOW) * (1 - x[r, i])

    # Bill is not the maintenance man and has the lowest score.
    x.fx["maintenance_man", "Bill"] = 0
    lowest = gp.Equation(m, "lowest", domain=i)
    lowest[i].where[~gp.math.same_as(i, "Bill")] = score("Bill") <= score(i) - 1
    # Clubb is not Paul and has 10 strokes more than the clerk.
    x.fx["Clubb", "Paul"] = 0
    clubb = gp.Equation(m, "clubb")
    clubb[...] = role_score["Clubb"] == role_score["clerk"] + 10
    # Frank, the caddy and Sands are three men; two of them have 4 and 7 strokes more than Sands.
    x.fx["caddy", "Frank"] = 0
    x.fx["Sands", "Frank"] = 0
    not_caddy = gp.Equation(m, "not_caddy", domain=i)
    not_caddy[i] = x["caddy", i] + x["Sands", i] <= 1
    frank = gp.Equation(m, "frank")
    frank[...] = score("Frank") - role_score["Sands"] == 4 + 3 * order
    caddy = gp.Equation(m, "caddy")
    caddy[...] = role_score["caddy"] - role_score["Sands"] == 7 - 3 * order
    # Carter is not Frank and has 78 strokes, more than Frank. Nobody has 81 strokes.
    x.fx["Carter", "Frank"] = 0
    role_score.fx["Carter"] = 78
    less = gp.Equation(m, "less")
    less[...] = score("Frank") <= role_score["Carter"] - 1
    has_score.fx[i, "81"] = 0

    model = gp.Model(m, "golf", equations=m.getEquations(), problem="MIP", sense="feasibility")
    solutions = _a_pool.enumerate_solutions(model, x, has_score)
    roles, scores = solutions[0]
    man = dict(roles.keys())
    return {
        "n_solutions": len(solutions),
        "last_name": {k: man[k] for k in NAMES},
        "job": {k: man[k] for k in JOBS},
        "score": _a_pool.chosen(scores),
    }


if __name__ == "__main__":
    print(solve())
