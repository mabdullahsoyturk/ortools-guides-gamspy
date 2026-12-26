"""Choose three of four cards so that as many combinations as possible are complete (maximize_combinations_sat.py)."""

import gamspy as gp

CARDS = ["card1", "card2", "card3", "card4"]
COMBINATIONS = {"a": [1, 2], "b": [1, 3], "c": [2, 4], "d": [1, 3, 4]}
DECK_SIZE = 3


def solve():
    m = gp.Container()
    c = gp.Set(m, "c", records=CARDS, description="cards")
    k = gp.Set(m, "k", records=list(COMBINATIONS), description="combinations")
    needs = gp.Set(m, "needs", domain=[k, c], records=[(n, f"card{i}") for n, ids in COMBINATIONS.items() for i in ids])
    chosen = gp.Variable(m, "chosen", type="binary", domain=c)
    complete = gp.Variable(m, "complete", type="binary", domain=k)
    deck = gp.Equation(m, "deck")
    deck[...] = gp.Sum(c, chosen[c]) == DECK_SIZE
    all_chosen = gp.Equation(m, "all_chosen", domain=[k, c])
    all_chosen[needs[k, c]] = complete[k] <= chosen[c]
    model = gp.Model(
        m,
        "cards",
        equations=[deck, all_chosen],
        problem="MIP",
        sense="max",
        objective=gp.Sum(k, complete[k]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
