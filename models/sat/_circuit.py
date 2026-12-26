"""Successor arcs through a set of tasks: the MIP counterpart of a circuit constraint with a dummy node.

The path starts at the dummy node, visits every present task once and returns. Subtours are excluded by the timing
constraints, which the caller adds with `start_after`, because all durations are positive.
"""

import gamspy as gp


def build(m, tasks, presence=None):
    """Return first[t], last[t], follows[i, j] (j is the immediate successor of i) and the degree equations."""
    i, j = gp.Alias(m, "i", tasks), gp.Alias(m, "j", tasks)
    first = gp.Variable(m, "first", type="binary", domain=tasks)
    last = gp.Variable(m, "last", type="binary", domain=tasks)
    follows = gp.Variable(m, "follows", type="binary", domain=[tasks, tasks])
    follows.fx[tasks, tasks] = 0
    empty = gp.Variable(m, "empty", type="binary", description="no task is present")
    here = 1 if presence is None else presence[j]

    entered = gp.Equation(m, "entered", domain=tasks)
    entered[j] = first[j] + gp.Sum(i, follows[i, j]) == here
    left = gp.Equation(m, "left", domain=tasks)
    left[j] = last[j] + gp.Sum(i, follows[j, i]) == here
    one_first = gp.Equation(m, "one_first")
    one_first[...] = gp.Sum(tasks, first[tasks]) + empty == 1
    return i, j, first, last, follows, [entered, left, one_first]


def start_after(m, i, j, follows, start, duration, big_m, delay=None):
    """start[j] >= start[i] + duration[i] (+ delay[i, j]) if j follows i."""
    after = gp.Equation(m, "after", domain=[i, j])
    gap = duration[i] if delay is None else duration[i] + delay[i, j]
    after[i, j].where[~i.sameAs(j)] = start[j] >= start[i] + gap - (big_m + gap) * (1 - follows[i, j])
    return after
