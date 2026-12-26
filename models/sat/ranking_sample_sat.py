"""Rank optional tasks on one machine with precedence binaries (ranking_sample_sat.py).

The no-overlap constraint and the link between starts and precedences are one big-M constraint here.
"""

import _ranking
import gamspy as gp


def solve():
    m, t, duration, start, presence, rank, makespan, equations = _ranking.build()
    i, j = gp.Alias(m, "i", t), gp.Alias(m, "j", t)
    before = gp.Variable(m, "before", type="binary", domain=[t, t], description="i precedes j")
    before.fx[t, t] = 0

    no_overlap = gp.Equation(m, "no_overlap", domain=[t, t])
    no_overlap[i, j].where[~i.sameAs(j)] = start[j] >= start[i] + duration[i] - (_ranking.HORIZON + duration[i]) * (
        1 - before[i, j]
    )
    some_order = gp.Equation(m, "some_order", domain=[t, t], description="two performed tasks are ordered")
    some_order[i, j].where[gp.Ord(i) < gp.Ord(j)] = before[i, j] + before[j, i] >= presence[i] + presence[j] - 1
    one_order = gp.Equation(m, "one_order", domain=[t, t])
    one_order[i, j].where[gp.Ord(i) < gp.Ord(j)] = before[i, j] + before[j, i] <= 1
    first_present = gp.Equation(m, "first_present", domain=[t, t])
    first_present[i, j] = before[i, j] <= presence[i]
    second_present = gp.Equation(m, "second_present", domain=[t, t])
    second_present[i, j] = before[i, j] <= presence[j]
    define_rank = gp.Equation(m, "define_rank", domain=t)
    define_rank[j] = rank[j] == gp.Sum(i, before[i, j]) + presence[j] - 1

    equations += [no_overlap, some_order, one_order, first_present, second_present, define_rank]
    return _ranking.solve(m, t, presence, rank, makespan, equations)


if __name__ == "__main__":
    print(solve())
