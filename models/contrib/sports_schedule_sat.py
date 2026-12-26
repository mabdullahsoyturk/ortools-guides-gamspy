"""Home and away schedule of a league with the fewest breaks (sports_schedule_sat.py).

A break is two home or two away matches in a row; three in a row are forbidden. Every pair of teams meets once per round
and equally often at each place. The default arguments of the sample (10 teams, 18 days, 9 matches per day) are
infeasible, because ten teams play only five matches a day; this model proves that too. The optimum is computed for a
double round robin of `teams` teams, the setting the sample was written for.
"""

from math import ceil

import gamspy as gp


def schedule(teams, days, matches_per_day, max_home_stand=2):
    pairs = teams * (teams - 1) // 2
    total_games = days * matches_per_day
    exact = total_games % pairs == 0
    rounds = total_games // pairs + (0 if exact else 1)
    round_days = pairs // matches_per_day

    m = gp.Container()
    d = gp.Set(m, "d", records=range(1, days + 1), description="match days")
    e = gp.Alias(m, "e", d)
    t = gp.Set(m, "t", records=[f"team{k}" for k in range(1, teams + 1)], description="teams")
    o = gp.Alias(m, "o", t)
    r = gp.Set(m, "r", records=[f"round{k}" for k in range(1, rounds + 1)], description="rounds")
    of_round = [
        (f"round{k // round_days + 1}", k + 1) for k in range(days) if k // round_days < rounds
    ]  # the last round may be shorter
    in_round = gp.Set(m, "in_round", domain=[r, d], records=of_round)
    match = gp.Variable(m, "match", type="binary", domain=[d, t, o], description="t plays at home against o")
    match.fx[d, t, t] = 0
    home = gp.Variable(m, "home", type="binary", domain=[d, t], description="team t is at home")
    pause = gp.Variable(m, "pause", type="binary", domain=[d, t], description="days d and d+1 are a break of team t")

    one_match = gp.Equation(m, "one_match", domain=[d, t])
    one_match[d, t] = gp.Sum(o, match[d, t, o] + match[d, o, t]) == 1
    different = ~gp.math.same_as(t, o)
    repeats = gp.Equation(m, "repeats", domain=[t, o])
    times = gp.Sum(d, match[d, t, o])
    repeats[t, o].where[different] = times == rounds // 2 if rounds % 2 == 0 and exact else times <= ceil(rounds / 2)
    meet = gp.Equation(m, "meet", domain=[r, t, o])
    games = gp.Sum(in_round[r, d], match[d, t, o] + match[d, o, t])
    meet[r, t, o].where[(gp.Ord(t) < gp.Ord(o)) & (gp.Ord(r) < rounds + exact)] = games == 1
    equations = [one_match, repeats, meet]
    if not exact:
        last_round = gp.Equation(m, "last_round", domain=[t, o])
        last_games = gp.Sum(in_round[f"round{rounds}", d], match[d, t, o] + match[d, o, t])
        last_round[t, o].where[gp.Ord(t) < gp.Ord(o)] = last_games <= 1
        equations.append(last_round)
    at_home = gp.Equation(m, "at_home", domain=[d, t, o])
    at_home[d, t, o].where[different] = match[d, t, o] <= home[d, t]
    away = gp.Equation(m, "away", domain=[d, t, o])
    away[d, t, o].where[different] = match[d, t, o] <= 1 - home[d, o]

    window = (e.val >= d.val) & (e.val <= d.val + max_home_stand)
    full = d.val + max_home_stand <= days
    some_home = gp.Equation(m, "some_home", domain=[d, t])
    some_home[d, t].where[full] = gp.Sum(e.where[window], home[e, t]) >= 1
    some_away = gp.Equation(m, "some_away", domain=[d, t])
    some_away[d, t].where[full] = gp.Sum(e.where[window], home[e, t]) <= max_home_stand

    before_last = gp.Ord(d) < days
    rules = {
        "two_away": home[d, t] + home[d.lead(1), t] + pause[d, t] >= 1,
        "two_home": home[d, t] + home[d.lead(1), t] - pause[d, t] <= 1,
        "then_away": pause[d, t] <= 1 - home[d, t] + home[d.lead(1), t],
        "then_home": pause[d, t] <= 1 + home[d, t] - home[d.lead(1), t],
    }
    for name, rule in rules.items():
        equation = gp.Equation(m, name, domain=[d, t])
        equation[d, t].where[before_last] = rule
        equations.append(equation)
    breaks = gp.Sum([d, t], pause[d, t].where[before_last])
    bound = rounds * (teams - 2)
    if not exact:
        bound = min(days + days % 2, bound)
    fewest = gp.Equation(m, "fewest", description="known lower bound")
    fewest[...] = breaks >= bound
    model = gp.Model(
        m,
        "league",
        equations=[*equations, at_home, away, some_home, some_away, fewest],
        problem="MIP",
        sense="min",
        objective=breaks,
    )
    model.solve(solver="cplex", options=gp.Options(relative_optimality_gap=0, absolute_optimality_gap=0.99, threads=4))
    return model


def solve(teams=6):
    default = schedule(teams=10, days=18, matches_per_day=9)
    infeasible = (
        gp.ModelStatus.InfeasibleGlobal,
        gp.ModelStatus.IntegerInfeasible,
        gp.ModelStatus.InfeasibleNoSolution,
    )
    model = schedule(teams=teams, days=2 * (teams - 1), matches_per_day=teams // 2)
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"default_infeasible": default.status in infeasible, "objective": round(model.objective_value)}


if __name__ == "__main__":
    print(solve())
