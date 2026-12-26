"""Magic square of nine playing cards with the largest sum, at most four cards per rank (magic_square_and_cards.py)."""

import gamspy as gp

N, RANKS, SUITS = 3, 13, 4


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=[f"i{k}" for k in range(N)], description="rows and columns")
    j = gp.Alias(m, "j", i)
    v = gp.Set(m, "v", records=range(1, RANKS + 1), description="ranks")
    x = gp.Variable(m, "x", type="binary", domain=[i, j, v], description="a card of rank v is on field (i, j)")
    s = gp.Variable(m, "s", description="sum of every line")

    one_card = gp.Equation(m, "one_card", domain=[i, j])
    one_card[i, j] = gp.Sum(v, x[i, j, v]) == 1
    available = gp.Equation(m, "available", domain=v)
    available[v] = gp.Sum([i, j], x[i, j, v]) <= SUITS
    rows = gp.Equation(m, "rows", domain=i)
    rows[i] = gp.Sum([j, v], v.val * x[i, j, v]) == s
    columns = gp.Equation(m, "columns", domain=j)
    columns[j] = gp.Sum([i, v], v.val * x[i, j, v]) == s
    diagonal = gp.Equation(m, "diagonal")
    diagonal[...] = gp.Sum([i, v], v.val * x[i, i, v]) == s
    other_diagonal = gp.Equation(m, "other_diagonal")
    other_diagonal[...] = gp.Sum(gp.Domain(i, j, v).where[gp.Ord(i) + gp.Ord(j) == N + 1], v.val * x[i, j, v]) == s
    model = gp.Model(m, "cards", equations=m.getEquations(), problem="MIP", sense="max", objective=s)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "square": (x.toDense().argmax(axis=2) + 1).tolist()}


if __name__ == "__main__":
    print(solve())
