"""Two-week roster of seven nurses whose shift sequences are words of an automaton (nurse_rostering.py).

The automaton allows at most three working days and at most two nights in a row. A sequence is a path through the
states over the days, so the regular constraint becomes one unit of flow per nurse in the layered graph of states.
There is no objective; `solve` replays the automaton on the solution.
"""

import gamspy as gp

NURSES, DAYS, SHIFTS = 7, 14, ["d", "n", "o"]  # day, night, off
NEXT_STATE = {1: [2, 3, 1], 2: [4, 4, 1], 3: [4, 5, 1], 4: [6, 6, 1], 5: [6, 0, 1], 6: [0, 0, 1]}  # 0 is not allowed
WEEKDAY, WEEKEND = [3, 2, 2], [2, 1, 4]  # nurses per shift
MIN_WORK, MAX_WORK = 7, 10


def solve():
    m = gp.Container()
    d = gp.Set(m, "d", records=[f"day{k}" for k in range(DAYS)], description="days")
    i = gp.Set(m, "i", records=[f"nurse{k}" for k in range(NURSES)], description="nurses")
    s = gp.Set(m, "s", records=SHIFTS, description="shifts")
    q = gp.Set(m, "q", records=[f"q{k}" for k in NEXT_STATE], description="states")
    r = gp.Alias(m, "r", q)
    moves = [(f"q{a}", SHIFTS[k], f"q{b}") for a, row in NEXT_STATE.items() for k, b in enumerate(row) if b]
    move = gp.Set(m, "move", domain=[q, s, r], records=moves, description="shift s leads from state q to r")
    demand_records = [
        (f"day{k}", shift, v) for k in range(DAYS) for shift, v in zip(SHIFTS, WEEKEND if k % 7 >= 5 else WEEKDAY)
    ]
    demand = gp.Parameter(m, "demand", domain=[d, s], records=demand_records)
    x = gp.Variable(m, "x", type="binary", domain=[i, d, s], description="nurse i has shift s on day d")
    flow = gp.Variable(m, "flow", type="positive", domain=[i, d, q, s], description="and is in state q before it")
    flow.fx[i, d, q, s].where[~gp.Sum(move[q, s, r], 1)] = 0

    first = gp.Equation(m, "first", domain=[i, q], description="start in state 1")
    first[i, q] = gp.Sum(s, flow[i, "day0", q, s]) == gp.Number(1).where[gp.Ord(q) == 1]
    conserve = gp.Equation(m, "conserve", domain=[i, d, r])
    conserve[i, d, r].where[gp.Ord(d) > 1] = gp.Sum(move[q, s, r], flow[i, d.lag(1), q, s]) == gp.Sum(
        s, flow[i, d, r, s]
    )
    shift = gp.Equation(m, "shift", domain=[i, d, s])
    shift[i, d, s] = x[i, d, s] == gp.Sum(q, flow[i, d, q, s])
    cover = gp.Equation(m, "cover", domain=[d, s])
    cover[d, s] = gp.Sum(i, x[i, d, s]) == demand[d, s]
    work = gp.Sum([d, s], x[i, d, s].where[~gp.math.same_as(s, "o")])
    least = gp.Equation(m, "least", domain=i)
    least[i] = work >= MIN_WORK
    most = gp.Equation(m, "most", domain=i)
    most[i] = work <= MAX_WORK
    model = gp.Model(m, "rostering", equations=m.getEquations(), problem="MIP", sense="feasibility")
    model.solve()
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)

    roster = ["".join(SHIFTS[int(day.argmax())] for day in nurse) for nurse in x.toDense()]
    for word in roster:
        state = 1
        for letter in word:
            state = NEXT_STATE[state][SHIFTS.index(letter)]
            assert state
        assert MIN_WORK <= DAYS - word.count("o") <= MAX_WORK
    per_day = [[sum(word[k] == shift for word in roster) for shift in SHIFTS] for k in range(DAYS)]
    return {"nurses_per_shift": per_day, "workdays": sum(DAYS - w.count("o") for w in roster), "roster": roster}


if __name__ == "__main__":
    print(solve())
