"""Regular constraint as a unit flow through the layered graph of a finite automaton.

A word of length n is accepted if and only if one unit can flow from the initial state in front of the first letter to
an accepting state behind the last one. Transitions into a dead state are left out.
"""

import gamspy as gp


def blocks(pattern):
    """Automaton for 0/1 words whose blocks of ones have the lengths in `pattern`, in this order."""
    expected = [0]
    for length in pattern:
        expected += [1] * length + [0]
    if pattern:
        expected.pop()
    last = len(expected)
    arcs = []
    for state, letter in enumerate(expected, start=1):
        if letter == 0:
            arcs.append((state, 0, state))
            if state < last:
                arcs.append((state, 1, state + 1))
        elif state < last:
            arcs.append((state, expected[state], state + 1))
        else:
            arcs.append((state, 0, state))
    return arcs, 1, [last]


def build(m, automata, lengths):
    """Words over 0/1 for several automata.

    `automata` maps a line to (transitions, initial state, accepting states), `lengths` maps it to the word length.
    Returns the line and position sets, the binary variable one[l, t] (letter t of line l is 1) and the equations.
    """
    states = max(q for arcs, _, _ in automata.values() for s, _, e in arcs for q in (s, e))
    size = max(lengths.values())
    l = gp.Set(m, "l", records=list(automata), description="lines")  # noqa: E741
    t = gp.Set(m, "t", records=[f"t{k}" for k in range(1, size + 1)], description="positions")
    s = gp.Set(m, "s", records=[f"s{k}" for k in range(1, states + 1)], description="states")
    q = gp.Alias(m, "q", s)
    v = gp.Set(m, "v", records=["0", "1"], description="letters")
    step = gp.Set(m, "step", domain=[l, t], records=[(k, f"t{p}") for k in automata for p in range(1, lengths[k] + 1)])
    end = gp.Set(m, "end", domain=[l, t], records=[(k, f"t{lengths[k]}") for k in automata])
    records = [(k, f"s{a}", x, f"s{b}") for k, (arcs, _, _) in automata.items() for a, x, b in arcs]
    arc = gp.Set(m, "arc", domain=[l, s, v, s], records=records, description="transition s to q with letter v")
    start = gp.Parameter(m, "start", domain=[l, s], records=[(k, f"s{a[1]}", 1) for k, a in automata.items()])
    accepting = gp.Set(m, "accepting", domain=[l, s], records=[(k, f"s{f}") for k, a in automata.items() for f in a[2]])

    move = gp.Variable(m, "move", type="binary", domain=[l, t, s, v, s], description="transition used at position t")
    one = gp.Variable(m, "one", type="binary", domain=[l, t], description="letter t is 1")
    balance = gp.Equation(m, "balance", domain=[l, t, s])
    balance[l, t, s].where[step[l, t]] = gp.Sum(arc[l, s, v, q], move[l, t, s, v, q]) == start[l, s].where[
        gp.Ord(t) == 1
    ] + gp.Sum(arc[l, q, v, s], move[l, t.lag(1), q, v, s])
    accept = gp.Equation(m, "accept", domain=l)
    accept[l] = gp.Sum((end[l, t], arc[l, s, v, q]), move[l, t, s, v, q].where[accepting[l, q]]) == 1
    read = gp.Equation(m, "read", domain=[l, t])
    read[step[l, t]] = one[l, t] == gp.Sum(arc[l, s, "1", q], move[l, t, s, "1", q])
    return l, t, one, [balance, accept, read]
