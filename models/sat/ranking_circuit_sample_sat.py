"""Rank optional tasks on one machine with successor arcs (ranking_circuit_sample_sat.py)."""

import _circuit
import _ranking
import gamspy as gp


def solve():
    m, t, duration, start, presence, rank, makespan, equations = _ranking.build()
    i, j, first, _, follows, degree = _circuit.build(m, t, presence)
    after = _circuit.start_after(m, i, j, follows, start, duration, _ranking.HORIZON)
    n = _ranking.NUM_TASKS

    first_starts = gp.Equation(m, "first_starts", domain=t, description="the first task starts at 0")
    first_starts[t] = start[t] <= _ranking.HORIZON * (1 - first[t])
    first_rank = gp.Equation(m, "first_rank", domain=t)
    first_rank[t] = rank[t] <= n * (1 - first[t])
    absent_rank = gp.Equation(m, "absent_rank", domain=t)
    absent_rank[t] = rank[t] <= n * presence[t] - 1
    present_rank = gp.Equation(m, "present_rank", domain=t)
    present_rank[t] = rank[t] >= presence[t] - 1
    next_rank_lower = gp.Equation(m, "next_rank_lower", domain=[t, t])
    next_rank_lower[i, j].where[~i.sameAs(j)] = rank[j] >= rank[i] + 1 - (n + 1) * (1 - follows[i, j])
    next_rank_upper = gp.Equation(m, "next_rank_upper", domain=[t, t])
    next_rank_upper[i, j].where[~i.sameAs(j)] = rank[j] <= rank[i] + 1 + (n + 1) * (1 - follows[i, j])

    equations += [*degree, after, first_starts, first_rank, absent_rank, present_rank, next_rank_lower, next_rank_upper]
    return _ranking.solve(m, t, presence, rank, makespan, equations)


if __name__ == "__main__":
    print(solve())
