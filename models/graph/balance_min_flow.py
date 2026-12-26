"""Assignment with two tasks per team as a minimum cost flow (balance_min_flow.py)."""

import _flow

COSTS = [
    [90, 76, 75, 70],
    [35, 85, 55, 65],
    [125, 95, 90, 105],
    [45, 110, 95, 115],
    [60, 105, 80, 75],
    [45, 65, 110, 95],
]
TEAMS = {11: [1, 3, 5], 12: [2, 4, 6]}  # node of the team: nodes of its workers
WORKERS, TASKS = [1, 2, 3, 4, 5, 6], [7, 8, 9, 10]
SOURCE, SINK = 0, 13


def solve():
    arcs = [(SOURCE, team, 2, 0) for team in TEAMS]
    arcs += [(team, w, 1, 0) for team, members in TEAMS.items() for w in members]
    arcs += [(w, t, 1, c) for w, row in zip(WORKERS, COSTS) for t, c in zip(TASKS, row)]
    arcs += [(t, SINK, 1, 0) for t in TASKS]
    supplies = {node: 0 for node in range(14)} | {SOURCE: len(TASKS), SINK: -len(TASKS)}
    objective, flow = _flow.min_cost_flow(arcs, supplies)
    return {"objective": objective, "assignment": sorted((int(t), int(h)) for t, h in flow if int(t) in WORKERS)}


if __name__ == "__main__":
    print(solve())
