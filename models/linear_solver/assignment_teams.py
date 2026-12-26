"""Assignment with at most two tasks per team of workers (assignment_teams_mip.py, assignment_teams_sat.py)."""

import _assignment
import gamspy as gp

COSTS = [
    [90, 76, 75, 70],
    [35, 85, 55, 65],
    [125, 95, 90, 105],
    [45, 110, 95, 115],
    [60, 105, 80, 75],
    [45, 65, 110, 95],
]
TEAMS = {"team1": [0, 2, 4], "team2": [1, 3, 5]}
TEAM_MAX = 2


def solve():
    m, w, t, x, one_worker, cost = _assignment.build(COSTS)
    one_task = _assignment.at_most_one_task(m, w, t, x)
    k = gp.Set(m, "k", records=list(TEAMS), description="teams")
    team = gp.Set(m, "team", domain=[k, w], records=[(name, i) for name, members in TEAMS.items() for i in members])
    team_limit = gp.Equation(m, "team_limit", domain=k)
    team_limit[k] = gp.Sum([team[k, w], t], x[w, t]) <= TEAM_MAX
    objective = _assignment.solve(m, [one_worker, one_task, team_limit], cost)
    return {"objective": objective, "assignment": _assignment.pairs(x)}


if __name__ == "__main__":
    print(solve())
