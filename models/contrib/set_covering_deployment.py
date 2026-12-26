"""Station as few armies as possible to secure the regions of the Roman Empire (set_covering_deployment.py).

A region is secure if it has an army, or if a neighbour has a second (reserve) army.
"""

import gamspy as gp

NEIGHBOURS = {
    "Alexandria": ["Asia Minor", "Byzantium", "Rome", "Tunis"],
    "Asia Minor": ["Alexandria", "Byzantium"],
    "Britain": ["Gaul", "Iberia"],
    "Byzantium": ["Alexandria", "Asia Minor", "Rome"],
    "Gaul": ["Britain", "Iberia", "Rome"],
    "Iberia": ["Britain", "Gaul", "Rome", "Tunis"],
    "Rome": ["Alexandria", "Byzantium", "Gaul", "Iberia", "Tunis"],
    "Tunis": ["Alexandria", "Iberia", "Rome"],
}


def solve():
    m = gp.Container()
    r = gp.Set(m, "r", records=list(NEIGHBOURS), description="regions")
    s = gp.Alias(m, "s", r)
    near = gp.Set(m, "near", domain=[r, r], records=[(a, b) for a, names in NEIGHBOURS.items() for b in names])
    army = gp.Variable(m, "army", type="binary", domain=r)
    reserve = gp.Variable(m, "reserve", type="binary", domain=r)
    second = gp.Equation(m, "second", domain=r, description="a reserve army only where there is an army")
    second[r] = reserve[r] <= army[r]
    secure = gp.Equation(m, "secure", domain=r)
    secure[r] = army[r] + gp.Sum(near[r, s], reserve[s]) >= 1
    model = gp.Model(
        m,
        "deployment",
        equations=[second, secure],
        problem="MIP",
        sense="min",
        objective=gp.Sum(r, army[r] + reserve[r]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    armies, reserves = ({k for k, level in v.toDict().items() if level > 0.5} for v in (army, reserve))
    assert reserves <= armies and all(a in armies or reserves & set(names) for a, names in NEIGHBOURS.items())
    return {"objective": model.objective_value, "armies": sorted(armies), "reserves": sorted(reserves)}


if __name__ == "__main__":
    print(solve())
