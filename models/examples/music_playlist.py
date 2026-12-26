"""Playlist of about one hour with cheap genre changes (music_playlist_sat.py).

Consecutive tunes have different genres and each change of genre has a cost. Upstream uses a circuit over all tunes. The
cost only depends on the genres, so here the playlist is a walk through the four genres: `change[g, h]` counts the
changes from g to h. A walk with these counts exists exactly if arrivals and departures balance and the genres are
connected; it visits genre g as often as tunes of g are selected.
"""

from itertools import combinations

import gamspy as gp

TARGET = 60 * 60
DURATIONS = {
    "Pop": [202, 244, 100, 273, 159, 245, 120, 158, 110, 108, 255, 242, 212],
    "Techno": [233, 129, 122, 178, 213, 103, 126, 181, 142, 281, 106],
    "Disco": [108, 281, 120, 249, 294, 179, 146, 122, 190, 121, 148, 163, 117, 156, 290],
    "Rock": [124, 196, 234, 169, 151, 154, 235, 144, 204, 165, 272],
}
COSTS = {
    ("Rock", "Pop"): 3,
    ("Rock", "Disco"): 5,
    ("Rock", "Techno"): 7,
    ("Pop", "Disco"): 6,
    ("Pop", "Techno"): 8,
    ("Disco", "Techno"): 9,
}


def solve():
    tunes = [(f"{genre}{k}", genre, d) for genre, ds in DURATIONS.items() for k, d in enumerate(ds)]
    m = gp.Container()
    t = gp.Set(m, "t", records=[name for name, _, _ in tunes], description="tunes")
    g = gp.Set(m, "g", records=list(DURATIONS), description="genres")
    h = gp.Alias(m, "h", g)
    of = gp.Set(m, "of", domain=[t, g], records=[(name, genre) for name, genre, _ in tunes])
    duration = gp.Parameter(m, "duration", domain=t, records=[(name, d) for name, _, d in tunes])
    both_ways = [(a, b, c) for (a, b), c in COSTS.items()] + [(b, a, c) for (a, b), c in COSTS.items()]
    cost = gp.Parameter(m, "cost", domain=[g, g], records=both_ways)
    chosen = gp.Variable(m, "chosen", type="binary", domain=t)
    change = gp.Variable(m, "change", type="integer", domain=[g, g])
    change.fx[g, g] = 0
    first = gp.Variable(m, "first", type="binary", domain=g, description="genre of the first tune")
    last = gp.Variable(m, "last", type="binary", domain=g, description="genre of the last tune")
    deviation = gp.Variable(m, "deviation", type="positive")

    amount = gp.Sum(of[t, g], chosen[t])
    arrive = gp.Equation(m, "arrive", domain=g)
    arrive[g] = first[g] + gp.Sum(h, change[h, g]) == amount
    depart = gp.Equation(m, "depart", domain=g)
    depart[g] = last[g] + gp.Sum(h, change[g, h]) == amount
    one_first = gp.Equation(m, "one_first")
    one_first[...] = gp.Sum(g, first[g]) == 1
    one_last = gp.Equation(m, "one_last")
    one_last[...] = gp.Sum(g, last[g]) == 1
    every_genre = gp.Equation(m, "every_genre", domain=g)
    every_genre[g] = amount >= 1
    genres = list(DURATIONS)
    parts = [part for size in (1, 2) for part in combinations(genres, size)]
    p = gp.Set(m, "p", records=range(len(parts)), description="subsets of the genres")
    member = gp.Set(m, "member", domain=[p, g], records=[(k, name) for k, part in enumerate(parts) for name in part])
    connected = gp.Equation(m, "connected", domain=p)
    connected[p] = gp.Sum([g, h], (change[g, h] + change[h, g]).where[member[p, g] & ~member[p, h]]) >= 1
    total = gp.Sum(t, duration[t] * chosen[t])
    above = gp.Equation(m, "above")
    above[...] = deviation >= total - TARGET
    below = gp.Equation(m, "below")
    below[...] = deviation >= TARGET - total

    model = gp.Model(
        m,
        "playlist",
        equations=[arrive, depart, one_first, one_last, every_genre, connected, above, below],
        problem="MIP",
        sense="min",
        objective=gp.Sum([g, h], cost[g, h] * change[g, h]) + deviation,
    )
    options = gp.Options(relative_optimality_gap=0, absolute_optimality_gap=0.99, threads=4)
    model.solve(solver="cplex", options=options)
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"objective": round(model.objective_value, 6), "n_tunes": round(sum(chosen.toDense()))}


if __name__ == "__main__":
    print(solve())
